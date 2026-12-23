"""
Bluetooth transport abstraction and backends.

A :py:class:`Transport` is one byte-stream connection to a pair of headphones. Its I/O is
asynchronous. The protocol and feature layers depend only on this interface. A new Bluetooth stack
becomes available by subclassing :py:class:`Transport` and registering it with
:py:func:`register_backend`, and declares the link protocols it supports in
:py:attr:`Transport.protocols`. :py:class:`RFCOMMTransport` uses the standard library ``socket``
module compiled with ``AF_BLUETOOTH`` support, available on Linux only.
:py:class:`IOBluetoothTransport` (macOS) and :py:class:`WinRTTransport` (Windows) provide RFCOMM
through the native stack of each platform. :py:class:`BleakTransport` sends MDR frames over GATT
with :py:mod:`bleak` on Linux, macOS, and Windows.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, ClassVar
import asyncio
import contextlib
import functools
import importlib
import importlib.util
import logging
import socket
import sys
import uuid as uuid_module

from bleak import BleakClient, BleakScanner
from bleak.exc import BleakError
from jeepney import DBusAddress, new_method_call  # type: ignore[import-untyped]
from jeepney.io.blocking import open_dbus_connection  # type: ignore[import-untyped]
from typing_extensions import override

from .constants import SERVICE_UUIDS
from .sdp import protocol_descriptor_channel, rfcomm_channel, service_search_attribute_request

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Self

    from .typing import LinkProtocol

__all__ = ('BleakTransport', 'IOBluetoothTransport', 'RFCOMMTransport', 'Transport',
           'UnknownBackendError', 'UnsupportedPlatform', 'WinRTTransport', 'available_backends',
           'default_backend', 'get_backend', 'register_backend')

log = logging.getLogger(__name__)
_IO_RETURN_SUCCESS = 0
_PROTOCOL_DESCRIPTOR_LIST = 0x0004
_READ_SIZE = 4096
_RUN_LOOP_SLICE = 0.01
_SCAN_SECONDS = 5.0
_SDP_PSM = 1
_SONY_AUDIO_PREFIX = b'\x04\x00'
_SONY_COMPANY_ID = 0x012D
_SDP_RESPONSE_MAX = 4096
_BLUEZ_OBJECT_MANAGER = DBusAddress('/',
                                    bus_name='org.bluez',
                                    interface='org.freedesktop.DBus.ObjectManager')
_GATT_SERVICE = '5b833e20-6bc7-4802-8e9a-723ceca4bd8f'
_GATT_TO_ACC = '5b833c60-6bc7-4802-8e9a-723ceca4bd8f'
_GATT_FROM_ACC = '5b833c61-6bc7-4802-8e9a-723ceca4bd8f'
_GATT_WRITABLE_VALUE_LENGTH = '5b833c91-6bc7-4802-8e9a-723ceca4bd8f'
_GATT_DEFAULT_WRITE_LENGTH = 17
_BACKENDS: dict[str, type[Transport]] = {}


def _compatible_addresses(objects: dict[str, Any]) -> tuple[str, ...]:
    mdr = {uuid.lower() for uuid, _ in SERVICE_UUIDS}
    addresses = []
    for interfaces in objects.values():
        device = interfaces.get('org.bluez.Device1')
        if device is None:
            continue
        connected = device.get('Connected', (None, False))[1]
        uuids = device.get('UUIDs', (None, ()))[1]
        address = device.get('Address', (None, ''))[1]
        if connected and address and mdr.intersection(entry.lower() for entry in uuids):
            addresses.append(address)
    return tuple(addresses)


class UnknownBackendError(KeyError):
    """Raised when a backend name has not been registered."""


class UnsupportedPlatform(NotImplementedError):
    """Raised when no Bluetooth backend is available for the current platform."""


class Transport(ABC):
    """
    One asynchronous Bluetooth connection to a device.

    A backend subclass connects through its own stack and moves bytes across the link. The protocol
    layer frames and acknowledges those bytes and never touches the stack directly.
    """
    name: ClassVar[str]
    """Short backend identifier used with :py:func:`get_backend`."""
    protocols: ClassVar[frozenset[LinkProtocol]]
    """Link protocols the backend supports. Only ``rfcomm`` opens the GAIA and RACE services."""
    @classmethod
    @abstractmethod
    async def connect(cls, address: str, channel: int) -> Self:
        """
        Open a connection to a device.

        Parameters
        ----------
        address : str
            Device Bluetooth address in ``AA:BB:CC:DD:EE:FF`` form.
        channel : int
            RFCOMM channel number.

        Returns
        -------
        Self
            A connected transport.
        """

    @classmethod
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        """
        Find the MDR service channel and protocol generation for a device.

        The default tries each MDR service UUID with :py:meth:`discover_service_channel`.

        Parameters
        ----------
        address : str
            Device Bluetooth address in ``AA:BB:CC:DD:EE:FF`` form.

        Returns
        -------
        tuple[int, int] | None
            The RFCOMM channel and protocol version, or ``None`` when no MDR service responds.
        """
        for uuid, version in SERVICE_UUIDS:
            channel = await cls.discover_service_channel(address, uuid)
            if channel is not None:
                return channel, version
        return None

    @classmethod
    async def discover_service_channel(cls, address: str, uuid: str) -> int | None:
        """
        Find the RFCOMM channel of an arbitrary service UUID.

        Backends that cannot discover services leave this unimplemented, and the caller then
        requires an explicit channel.

        Parameters
        ----------
        address : str
            Device Bluetooth address in ``AA:BB:CC:DD:EE:FF`` form.
        uuid : str
            Service UUID to search for.

        Returns
        -------
        int | None
            The RFCOMM channel, or ``None`` when the service is absent.

        Raises
        ------
        NotImplementedError
            When the backend does not support service discovery.
        """
        raise NotImplementedError

    @classmethod
    async def connected_addresses(cls) -> tuple[str, ...]:
        """
        List the addresses of compatible devices this backend can drive.

        The default scans with :py:mod:`bleak` for Sony audio LE advertisements. A connected device
        that has stopped advertising is not found. Backends whose stack lists connected devices
        override this method.

        Returns
        -------
        tuple[str, ...]
            Device addresses (device UUIDs on macOS), empty when no device is found.
        """
        found = await BleakScanner.discover(return_adv=True, timeout=_SCAN_SECONDS)
        return tuple(
            sorted(address for address, (_, advertisement) in found.items()
                   if advertisement.manufacturer_data.get(_SONY_COMPANY_ID, b'').startswith(
                       _SONY_AUDIO_PREFIX)))

    @classmethod
    @abstractmethod
    def is_available(cls) -> bool:
        """
        Report whether this backend can be used in the current environment.

        Returns
        -------
        bool
            ``True`` when the backend's dependencies are present.
        """

    @abstractmethod
    async def close(self) -> None:
        """Close the connection."""

    @abstractmethod
    async def recv(self, size: int, wait: float | None = None) -> bytes:
        """
        Read up to ``size`` bytes, waiting at most ``wait`` seconds.

        Parameters
        ----------
        size : int
            Maximum number of bytes to read.
        wait : float | None
            Seconds to wait for data. ``None`` blocks until data arrives.

        Returns
        -------
        bytes
            The bytes read, or an empty value when no data arrives in time.
        """

    @abstractmethod
    async def send(self, data: bytes) -> None:
        """
        Write all of ``data`` to the connection.

        Parameters
        ----------
        data : bytes
            Bytes to write.
        """


class RFCOMMTransport(Transport):
    """
    Asynchronous RFCOMM transport over the standard library ``socket`` module.

    This backend needs a Python built with ``AF_BLUETOOTH`` support, available on Linux only.
    Channel discovery queries the device's SDP server over an L2CAP socket, so it needs no external
    tools.
    """
    name: ClassVar[str] = 'rfcomm'
    protocols: ClassVar[frozenset[LinkProtocol]] = frozenset({'rfcomm'})

    def __init__(self, sock: socket.socket) -> None:
        self._sock = sock

    @classmethod
    @override
    async def connect(cls, address: str, channel: int) -> Self:
        sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        sock.setblocking(False)  # ruff: ignore[boolean-positional-value-in-call]
        await asyncio.get_running_loop().sock_connect(sock, (address, channel))
        return cls(sock)

    @classmethod
    @override
    async def discover_service_channel(cls, address: str, uuid: str) -> int | None:
        sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_SEQPACKET, socket.BTPROTO_L2CAP)
        sock.setblocking(False)  # ruff: ignore[boolean-positional-value-in-call]
        loop = asyncio.get_running_loop()
        try:
            await loop.sock_connect(sock, (address, _SDP_PSM))
            await loop.sock_sendall(sock, service_search_attribute_request(uuid))
            response = await loop.sock_recv(sock, _SDP_RESPONSE_MAX)
        except OSError:
            return None
        finally:
            sock.close()
        return rfcomm_channel(response)

    @classmethod
    @override
    def is_available(cls) -> bool:
        # Windows also defines AF_BLUETOOTH, but SDP over L2CAP and BlueZ exist on Linux only.
        return (sys.platform == 'linux' and hasattr(socket, 'AF_BLUETOOTH')
                and hasattr(socket, 'BTPROTO_RFCOMM'))

    @classmethod
    @override
    async def connected_addresses(cls) -> tuple[str, ...]:
        try:
            connection = open_dbus_connection(bus='SYSTEM')
        except OSError:
            return ()
        try:
            reply = connection.send_and_get_reply(
                new_method_call(_BLUEZ_OBJECT_MANAGER, 'GetManagedObjects'))
        finally:
            connection.close()
        return _compatible_addresses(reply.body[0])

    @override
    async def close(self) -> None:
        self._sock.close()

    @override
    async def recv(self, size: int, wait: float | None = None) -> bytes:
        loop = asyncio.get_running_loop()
        try:
            return await asyncio.wait_for(loop.sock_recv(self._sock, size), wait)
        except TimeoutError:
            return b''

    @override
    async def send(self, data: bytes) -> None:
        await asyncio.get_running_loop().sock_sendall(self._sock, data)


class IOBluetoothTransport(Transport):
    """
    Asynchronous RFCOMM transport over the macOS IOBluetooth framework.

    This backend needs ``pyobjc-framework-IOBluetooth``. IOBluetooth delivers channel events through
    the run loop of the thread that opened the channel. :py:meth:`connect` and :py:meth:`recv` run
    the current run loop while they wait. Channel discovery reads the SDP records macOS cached when
    the device was paired.
    """
    name: ClassVar[str] = 'iobluetooth'
    open_attempts: ClassVar[int] = 5
    """Number of times :py:meth:`connect` tries to open the channel (at least one)."""
    open_retry_delay: ClassVar[float] = 1.0
    """Seconds between attempts to open the channel."""
    protocols: ClassVar[frozenset[LinkProtocol]] = frozenset({'rfcomm'})

    def __init__(self, channel: Any, delegate: Any) -> None:
        self._channel = channel
        self._delegate = delegate

    @classmethod
    @override
    async def connect(cls, address: str, channel: int) -> Self:
        io_bluetooth = importlib.import_module('IOBluetooth')
        delegate = _rfcomm_delegate_class().alloc().init()
        delegate.buffer = bytearray()
        delegate.closed = False
        device = _macos_device(io_bluetooth, address)
        attempts = max(cls.open_attempts, 1)
        clock = asyncio.get_running_loop().time
        start = clock()
        for attempt in range(1, attempts + 1):
            status, rfcomm = device.openRFCOMMChannelSync_withChannelID_delegate_(
                None, channel, delegate)
            if status == _IO_RETURN_SUCCESS:
                return cls(rfcomm, delegate)
            # Opening fails while the previous process using the channel is still closing it.
            log.debug('Opening RFCOMM channel %d failed (attempt %d, IOReturn %s).', channel,
                      attempt, _io_return(status))
            if rfcomm is not None:
                rfcomm.closeChannel()
            if attempt < attempts:
                # Running this thread's run loop lets IOBluetooth process the failed open.
                await _run_loop_until(lambda: False, cls.open_retry_delay)
        msg = (f'Opening RFCOMM channel {channel} on {address} failed after {attempts} '
               f'attempts in {clock() - start:.1f} s (IOReturn {_io_return(status)}). Check '
               'that no other program (a browser with Sound Affix open, for example) is using '
               'the headphones.')
        raise ConnectionError(msg)

    @classmethod
    @override
    async def discover_service_channel(cls, address: str, uuid: str) -> int | None:
        io_bluetooth = importlib.import_module('IOBluetooth')
        record = _macos_device(io_bluetooth, address).getServiceRecordForUUID_(
            _sdp_uuid(io_bluetooth, uuid))
        if record is None:
            return None
        status, channel = record.getRFCOMMChannelID_(None)
        return int(channel) if status == _IO_RETURN_SUCCESS else None

    @classmethod
    @override
    async def connected_addresses(cls) -> tuple[str, ...]:
        io_bluetooth = importlib.import_module('IOBluetooth')
        mdr = tuple(_sdp_uuid(io_bluetooth, uuid) for uuid, _ in SERVICE_UUIDS)
        return tuple(
            str(device.addressString()).upper().replace('-', ':')
            for device in io_bluetooth.IOBluetoothDevice.pairedDevices() or ()
            if device.isConnected() and any(
                device.getServiceRecordForUUID_(service) is not None for service in mdr))

    @classmethod
    @override
    def is_available(cls) -> bool:
        return sys.platform == 'darwin' and importlib.util.find_spec('IOBluetooth') is not None

    @override
    async def close(self) -> None:
        self._channel.closeChannel()

    @override
    async def recv(self, size: int, wait: float | None = None) -> bytes:
        if not await _run_loop_until(lambda: bool(self._delegate.buffer) or self._delegate.closed,
                                     wait):
            return b''
        return _take(self._delegate.buffer, size)

    @override
    async def send(self, data: bytes) -> None:
        mtu = max(int(self._channel.getMTU()), 1)
        for start in range(0, len(data), mtu):
            chunk = data[start:start + mtu]
            if (status := self._channel.writeSync_length_(chunk, len(chunk))) != _IO_RETURN_SUCCESS:
                msg = f'RFCOMM write failed (IOReturn {_io_return(status)}).'
                raise ConnectionError(msg)


class WinRTTransport(Transport):
    """
    Asynchronous RFCOMM transport over the Windows Runtime Bluetooth API.

    This backend needs the ``winrt-Windows.*`` projection packages. WinRT connects to a service
    rather than a channel number. :py:meth:`connect` reads the RFCOMM channel from the SDP record of
    each service on the device and opens the service with the matching channel.
    """
    name: ClassVar[str] = 'winrt'
    protocols: ClassVar[frozenset[LinkProtocol]] = frozenset({'rfcomm'})

    def __init__(self, sock: Any) -> None:
        self._buffer = bytearray()
        self._pending: asyncio.Future[bytes] | None = None
        self._sock = sock
        self._writer = _winrt('storage.streams').DataWriter(sock.output_stream)

    @classmethod
    @override
    async def connect(cls, address: str, channel: int) -> Self:
        sockets = _winrt('networking.sockets')
        for service in await _winrt_services(address):
            if await _winrt_channel(service) == channel:
                sock = sockets.StreamSocket()
                await sock.connect_async(
                    service.connection_host_name, service.connection_service_name,
                    sockets.SocketProtectionLevel.BLUETOOTH_ENCRYPTION_ALLOW_NULL_AUTHENTICATION)
                return cls(sock)
        msg = f'{address} has no RFCOMM service on channel {channel}.'
        raise ConnectionError(msg)

    @classmethod
    @override
    async def discover_service_channel(cls, address: str, uuid: str) -> int | None:
        wanted = uuid_module.UUID(uuid)
        for service in await _winrt_services(address):
            if uuid_module.UUID(str(service.service_id.uuid)) == wanted:
                return await _winrt_channel(service)
        return None

    @classmethod
    @override
    def is_available(cls) -> bool:
        return (sys.platform == 'win32'
                and importlib.util.find_spec('winrt.windows.devices.bluetooth.rfcomm') is not None)

    @override
    async def close(self) -> None:
        if self._pending is not None:
            self._pending.cancel()
        self._sock.close()

    @override
    async def recv(self, size: int, wait: float | None = None) -> bytes:
        # Cancelling a WinRT read can discard its data. A timed-out read stays pending for the next
        # call.
        if not self._buffer:
            if self._pending is None:
                self._pending = asyncio.create_task(self._read())
            done, _ = await asyncio.wait((self._pending,), timeout=wait)
            if not done:
                return b''
            self._buffer += self._pending.result()
            self._pending = None
        return _take(self._buffer, size)

    @override
    async def send(self, data: bytes) -> None:
        self._writer.write_bytes(data)
        await self._writer.store_async()

    async def _read(self) -> bytes:
        streams = _winrt('storage.streams')
        return bytes(await self._sock.input_stream.read_async(
            streams.Buffer(_READ_SIZE), _READ_SIZE, streams.InputStreamOptions.PARTIAL))


def _take(buffer: bytearray, size: int) -> bytes:
    data = bytes(buffer[:size])
    del buffer[:size]
    return data


def _io_return(status: int) -> str:
    # PyObjC returns IOReturn as a signed 32-bit value; IOKit headers define it as unsigned.
    return f'{status & 0xFFFFFFFF:#010x}'


async def _run_loop_until(done: Callable[[], bool], wait: float | None) -> bool:
    foundation = importlib.import_module('Foundation')
    loop = asyncio.get_running_loop()
    deadline = None if wait is None else loop.time() + wait
    # ponytail: pumps the run loop in 10 ms slices on the event loop thread; move IOBluetooth to a
    # dedicated run loop thread if latency matters.
    while not done():
        if deadline is not None and loop.time() >= deadline:
            return False
        foundation.NSRunLoop.currentRunLoop().runUntilDate_(
            foundation.NSDate.dateWithTimeIntervalSinceNow_(_RUN_LOOP_SLICE))
        await asyncio.sleep(0)
    return True


def _sdp_uuid(io_bluetooth: Any, uuid: str) -> Any:
    return io_bluetooth.IOBluetoothSDPUUID.uuidWithBytes_length_(uuid_module.UUID(uuid).bytes, 16)


def _macos_device(io_bluetooth: Any, address: str) -> Any:
    device = io_bluetooth.IOBluetoothDevice.deviceWithAddressString_(address.replace(':', '-'))
    if device is None:
        msg = f'{address} is not a known Bluetooth device.'
        raise ConnectionError(msg)
    return device


@functools.cache
def _rfcomm_delegate_class() -> type[Any]:
    ns_object: Any = importlib.import_module('Foundation').NSObject

    class RFCOMMDelegate(ns_object):  # type: ignore[misc]
        buffer: bytearray
        closed: bool

        def rfcommChannelData_data_length_(  # ruff: ignore[non-lowercase-function-name]
                self, _channel: Any, data: bytes, length: int) -> None:
            self.buffer.extend(bytes(data[:length]))

        def rfcommChannelClosed_(  # ruff: ignore[non-lowercase-function-name]
                self, _channel: Any) -> None:
            self.closed = True

    return RFCOMMDelegate


def _winrt(name: str) -> Any:
    return importlib.import_module(f'winrt.windows.{name}')


async def _winrt_services(address: str) -> tuple[Any, ...]:
    bluetooth = _winrt('devices.bluetooth')
    device = await bluetooth.BluetoothDevice.from_bluetooth_address_async(
        int(address.replace(':', ''), 16))
    if device is None:
        msg = f'{address} is not a known Bluetooth device.'
        raise ConnectionError(msg)
    result = await device.get_rfcomm_services_async(bluetooth.BluetoothCacheMode.UNCACHED)
    return tuple(result.services)


async def _winrt_channel(service: Any) -> int | None:
    bluetooth = _winrt('devices.bluetooth')
    attributes = await service.get_sdp_raw_attributes_async(bluetooth.BluetoothCacheMode.CACHED)
    if not attributes.has_key(_PROTOCOL_DESCRIPTOR_LIST):
        return None
    return protocol_descriptor_channel(bytes(attributes.lookup(_PROTOCOL_DESCRIPTOR_LIST)))


class BleakTransport(Transport):
    """
    Asynchronous MDR over GATT transport using :py:mod:`bleak`.

    The headphones must expose the ``TANDEM_V2_HPC_SERVICE`` GATT service, as devices paired as LE
    Audio do. GATT supports protocol v2 only and has no channel. :py:meth:`connect` ignores its
    ``channel`` argument. On macOS the address is the CoreBluetooth device UUID instead of a
    Bluetooth address.
    """
    name: ClassVar[str] = 'bleak'
    protocols: ClassVar[frozenset[LinkProtocol]] = frozenset({'gatt'})

    def __init__(self, address: str) -> None:
        self._buffer = bytearray()
        self._queue: asyncio.Queue[bytes] = asyncio.Queue()
        self._write_length = _GATT_DEFAULT_WRITE_LENGTH
        # An empty chunk makes recv report the dropped link as end of stream.
        self._client = BleakClient(address,
                                   lambda _: self._queue.put_nowait(b''),
                                   services=(_GATT_SERVICE,))

    @classmethod
    @override
    async def connect(cls, address: str, channel: int) -> Self:
        """
        Open a GATT connection to a device.

        A device without the MDR over GATT service causes a :py:class:`ConnectionError`.

        Parameters
        ----------
        address : str
            Device Bluetooth address, or the device UUID on macOS.
        channel : int
            Ignored.

        Returns
        -------
        Self
            A connected transport.
        """
        transport = cls(address)
        await transport._client.connect()
        try:
            await transport._open(address)
        except BaseException:
            await transport._client.disconnect()
            raise
        return transport

    @classmethod
    @override
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        # The service check happens in connect.
        return 0, 2

    @classmethod
    @override
    def is_available(cls) -> bool:
        return True

    @override
    async def close(self) -> None:
        await self._client.disconnect()

    @override
    async def recv(self, size: int, wait: float | None = None) -> bytes:
        if not self._buffer:
            try:
                self._buffer += await asyncio.wait_for(self._queue.get(), wait)
            except TimeoutError:
                return b''
        return _take(self._buffer, size)

    @override
    async def send(self, data: bytes) -> None:
        for start in range(0, len(data), self._write_length):
            await self._client.write_gatt_char(_GATT_TO_ACC,
                                               data[start:start + self._write_length],
                                               response=False)

    async def _open(self, address: str) -> None:
        if self._client.services.get_service(_GATT_SERVICE) is None:
            msg = (f'{address} does not expose the MDR over GATT service. Use the rfcomm backend '
                   'for classic devices.')
            raise ConnectionError(msg)
        with contextlib.suppress(BleakError):
            value = await self._client.read_gatt_char(_GATT_WRITABLE_VALUE_LENGTH)
            self._write_length = int.from_bytes(value[:2], 'big') or _GATT_DEFAULT_WRITE_LENGTH
        await self._client.start_notify(_GATT_FROM_ACC,
                                        lambda _, data: self._queue.put_nowait(bytes(data)))


def register_backend(backend: type[Transport]) -> None:
    """
    Register a transport backend under its :py:attr:`Transport.name`.

    Parameters
    ----------
    backend : type[Transport]
        Backend class to register.
    """
    _BACKENDS[backend.name] = backend


def get_backend(name: str) -> type[Transport]:
    """
    Look up a registered backend by name.

    Parameters
    ----------
    name : str
        Backend name, such as ``'rfcomm'``.

    Returns
    -------
    type[Transport]
        The backend class.

    Raises
    ------
    UnknownBackendError
        When no backend is registered under ``name``.
    """
    try:
        return _BACKENDS[name]
    except KeyError as e:
        msg = f'No Bluetooth backend named {name!r}. Available: {", ".join(available_backends())}.'
        raise UnknownBackendError(msg) from e


def available_backends() -> tuple[str, ...]:
    """
    List the names of backends that can be used in the current environment.

    Returns
    -------
    tuple[str, ...]
        Names of registered backends whose :py:meth:`Transport.is_available` returns ``True``.
    """
    return tuple(sorted(name for name, b in _BACKENDS.items() if b.is_available()))


def default_backend() -> type[Transport]:
    """
    Auto-detect the backend for the current platform.

    Returns
    -------
    type[Transport]
        The first registered backend whose dependencies are present.

    Raises
    ------
    UnsupportedPlatform
        When no registered backend is available.
    """
    for backend in _BACKENDS.values():
        if backend.is_available():
            return backend
    msg = 'No Bluetooth backend is available on this platform.'
    raise UnsupportedPlatform(msg)


register_backend(RFCOMMTransport)
register_backend(IOBluetoothTransport)
register_backend(WinRTTransport)
register_backend(BleakTransport)
