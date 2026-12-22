"""
Bluetooth transport abstraction and backends.

A :py:class:`Transport` is one byte-stream connection to a pair of headphones. Its I/O is
asynchronous. The protocol and feature layers depend only on this interface. A new Bluetooth stack
becomes available by subclassing :py:class:`Transport` and registering it with
:py:func:`register_backend`. The default backend, :py:class:`RFCOMMTransport`, uses the standard
library ``socket`` module compiled with ``AF_BLUETOOTH`` support, available on Linux only.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, ClassVar
import asyncio
import logging
import socket

from jeepney import DBusAddress, new_method_call  # type: ignore[import-untyped]
from jeepney.io.blocking import open_dbus_connection  # type: ignore[import-untyped]
from typing_extensions import override

from .constants import SERVICE_UUIDS
from .sdp import rfcomm_channel, service_search_attribute_request

if TYPE_CHECKING:
    from typing import Self

__all__ = ('RFCOMMTransport', 'Transport', 'UnknownBackendError', 'UnsupportedPlatform',
           'available_backends', 'default_backend', 'get_backend', 'register_backend')

log = logging.getLogger(__name__)
_SDP_PSM = 1
_SDP_RESPONSE_MAX = 4096
_BLUEZ_OBJECT_MANAGER = DBusAddress('/',
                                    bus_name='org.bluez',
                                    interface='org.freedesktop.DBus.ObjectManager')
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
    @abstractmethod
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        """
        Find the MDR service channel and protocol generation for a device.

        Parameters
        ----------
        address : str
            Device Bluetooth address in ``AA:BB:CC:DD:EE:FF`` form.

        Returns
        -------
        tuple[int, int] | None
            The RFCOMM channel and protocol version, or ``None`` when no MDR service responds.
        """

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
    def connected_addresses(cls) -> tuple[str, ...]:
        """
        List the addresses of connected devices this backend can drive.

        Returns
        -------
        tuple[str, ...]
            Bluetooth addresses, empty when the backend cannot enumerate devices.
        """
        return ()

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
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        for uuid, version in SERVICE_UUIDS:
            channel = await cls.discover_service_channel(address, uuid)
            if channel is not None:
                return channel, version
        return None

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
        return hasattr(socket, 'AF_BLUETOOTH') and hasattr(socket, 'BTPROTO_RFCOMM')

    @classmethod
    @override
    def connected_addresses(cls) -> tuple[str, ...]:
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
        When no registered backend is available, for example off Linux where the standard library
        has no ``AF_BLUETOOTH`` support.
    """
    for name in available_backends():
        return _BACKENDS[name]
    msg = ('No Bluetooth backend is available on this platform. The default RFCOMM backend needs a '
           'Python built with AF_BLUETOOTH support, which exists on Linux only.')
    raise UnsupportedPlatform(msg)


register_backend(RFCOMMTransport)
