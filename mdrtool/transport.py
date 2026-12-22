"""
Bluetooth transport abstraction and backends.

A :py:class:`Transport` is one byte-stream connection to a pair of headphones. The protocol and
feature layers depend only on this interface. A new Bluetooth stack becomes available by subclassing
:py:class:`Transport` and registering it with :py:func:`register_backend`. The default backend,
:py:class:`RfcommTransport`, uses the standard library ``socket`` module compiled with
``AF_BLUETOOTH`` support, available on Linux only.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, ClassVar
import logging
import re
import shutil
import socket
import subprocess as sp

from typing_extensions import override

from .constants import SERVICE_UUIDS

if TYPE_CHECKING:
    from typing import Self

__all__ = ('RfcommTransport', 'Transport', 'UnknownBackendError', 'UnsupportedPlatform',
           'available_backends', 'default_backend', 'get_backend', 'register_backend')

log = logging.getLogger(__name__)
_CHANNEL_RE = re.compile(r'Channel:\s*(\d+)')
_BACKENDS: dict[str, type[Transport]] = {}


class UnknownBackendError(KeyError):
    """Raised when a backend name has not been registered."""


class UnsupportedPlatform(NotImplementedError):
    """Raised when no Bluetooth backend is available for the current platform."""


class Transport(ABC):
    """
    One Bluetooth connection to a device.

    A backend subclass connects through its own stack and moves bytes across the link. The protocol
    layer frames and acknowledges those bytes and never touches the stack directly.
    """
    name: ClassVar[str]
    """Short backend identifier used with :py:func:`get_backend`."""
    @classmethod
    @abstractmethod
    def connect(cls, address: str, channel: int) -> Self:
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
    def discover_channel(cls, address: str) -> tuple[int, int] | None:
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
    def discover_service_channel(cls, address: str, uuid: str) -> int | None:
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
    def close(self) -> None:
        """Close the connection."""

    @abstractmethod
    def recv(self, size: int, timeout: float | None = None) -> bytes:
        """
        Read up to ``size`` bytes, waiting at most ``timeout`` seconds.

        Parameters
        ----------
        size : int
            Maximum number of bytes to read.
        timeout : float | None
            Seconds to wait for data. ``None`` blocks until data arrives.

        Returns
        -------
        bytes
            The bytes read, or an empty value when the timeout elapses first.
        """

    @abstractmethod
    def send(self, data: bytes) -> None:
        """
        Write all of ``data`` to the connection.

        Parameters
        ----------
        data : bytes
            Bytes to write.
        """


class RfcommTransport(Transport):
    """
    RFCOMM transport over the standard library ``socket`` module.

    This backend needs a Python built with ``AF_BLUETOOTH`` support, available on Linux only.
    Channel discovery shells out to ``sdptool`` from BlueZ.
    """
    name: ClassVar[str] = 'rfcomm'

    def __init__(self, sock: socket.socket) -> None:
        self._sock = sock

    @classmethod
    @override
    def connect(cls, address: str, channel: int) -> Self:
        """
        Open an RFCOMM connection.

        Parameters
        ----------
        address : str
            Device Bluetooth address.
        channel : int
            RFCOMM channel number.

        Returns
        -------
        Self
            A connected transport.
        """
        sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        sock.connect((address, channel))
        return cls(sock)

    @classmethod
    @override
    def discover_channel(cls, address: str) -> tuple[int, int] | None:
        """
        Find the MDR service channel using ``sdptool``.

        Parameters
        ----------
        address : str
            Device Bluetooth address.

        Returns
        -------
        tuple[int, int] | None
            The RFCOMM channel and protocol version, or ``None`` when no MDR service responds.
        """
        for uuid, version in SERVICE_UUIDS:
            channel = cls.discover_service_channel(address, uuid)
            if channel is not None:
                return channel, version
        return None

    @classmethod
    @override
    def discover_service_channel(cls, address: str, uuid: str) -> int | None:
        """
        Find the RFCOMM channel of an arbitrary service UUID using ``sdptool``.

        Parameters
        ----------
        address : str
            Device Bluetooth address.
        uuid : str
            Service UUID to search for.

        Returns
        -------
        int | None
            The RFCOMM channel, or ``None`` when the service is absent.

        Raises
        ------
        FileNotFoundError
            When ``sdptool`` is not on the path.
        """
        if not shutil.which('sdptool'):
            msg = 'sdptool was not found. Install BlueZ, or pass the channel explicitly.'
            raise FileNotFoundError(msg)
        out = sp.run(('sdptool', 'search', '--bdaddr', address, uuid),
                     capture_output=True,
                     check=False,
                     text=True).stdout
        match = _CHANNEL_RE.search(out)
        return int(match.group(1)) if match else None

    @classmethod
    @override
    def is_available(cls) -> bool:
        """
        Report whether the standard library has ``AF_BLUETOOTH`` support.

        Returns
        -------
        bool
            ``True`` on a Linux build with Bluetooth sockets.
        """
        return hasattr(socket, 'AF_BLUETOOTH') and hasattr(socket, 'BTPROTO_RFCOMM')

    @override
    def close(self) -> None:
        """Close the socket."""
        self._sock.close()

    @override
    def recv(self, size: int, timeout: float | None = None) -> bytes:
        """
        Read up to ``size`` bytes from the socket.

        Parameters
        ----------
        size : int
            Maximum number of bytes to read.
        timeout : float | None
            Seconds to wait for data.

        Returns
        -------
        bytes
            The bytes read, or an empty value on timeout.
        """
        self._sock.settimeout(timeout)
        try:
            return self._sock.recv(size)
        except TimeoutError:
            return b''

    @override
    def send(self, data: bytes) -> None:
        """
        Write all of ``data`` to the socket.

        Parameters
        ----------
        data : bytes
            Bytes to write.
        """
        self._sock.sendall(data)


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


register_backend(RfcommTransport)
