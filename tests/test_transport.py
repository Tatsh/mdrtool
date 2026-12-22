from __future__ import annotations

from typing import TYPE_CHECKING
import socket

import pytest

from mdrtool.constants import SERVICE_UUIDS
from mdrtool.transport import (
    RFCOMMTransport,
    Transport,
    UnknownBackendError,
    UnsupportedPlatform,
    default_backend,
    get_backend,
)

if TYPE_CHECKING:
    from unittest.mock import Mock

    from pytest_mock import MockerFixture

_SDP_RESPONSE = bytes(
    (0x07, 0x00, 0x00, 0x00, 0x18, 0x00, 0x15, 0x35, 0x13, 0x35, 0x11, 0x09, 0x00, 0x04, 0x35, 0x0c,
     0x35, 0x03, 0x19, 0x01, 0x00, 0x35, 0x05, 0x19, 0x00, 0x03, 0x08, 0x09, 0x00))
_MDR_UUID = SERVICE_UUIDS[0][0]


def test_get_backend_returns_registered() -> None:
    assert get_backend('rfcomm') is RFCOMMTransport


def test_get_backend_unknown() -> None:
    with pytest.raises(UnknownBackendError):
        get_backend('does-not-exist')


def test_rfcomm_is_available_returns_bool() -> None:
    assert isinstance(RFCOMMTransport.is_available(), bool)


def test_default_backend_is_registered(mocker: MockerFixture) -> None:
    mocker.patch.object(RFCOMMTransport, 'is_available', return_value=True)
    assert default_backend() is RFCOMMTransport


def test_default_backend_unsupported_platform(mocker: MockerFixture) -> None:
    mocker.patch.object(RFCOMMTransport, 'is_available', return_value=False)
    with pytest.raises(UnsupportedPlatform):
        default_backend()


def _mock_l2cap(mocker: MockerFixture,
                response: bytes = _SDP_RESPONSE,
                *,
                connect_error: bool = False) -> Mock:
    mocker.patch('mdrtool.transport.socket.AF_BLUETOOTH', 31, create=True)
    mocker.patch('mdrtool.transport.socket.BTPROTO_L2CAP', 0, create=True)
    sock: Mock = mocker.Mock()
    mocker.patch('mdrtool.transport.socket.socket', return_value=sock)
    loop = mocker.Mock()
    loop.sock_connect = mocker.AsyncMock(side_effect=OSError if connect_error else None)
    loop.sock_sendall = mocker.AsyncMock()
    loop.sock_recv = mocker.AsyncMock(return_value=response)
    mocker.patch('mdrtool.transport.asyncio.get_running_loop', return_value=loop)
    return sock


@pytest.mark.asyncio
async def test_discover_service_channel_base_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        await Transport.discover_service_channel('AA:BB:CC:DD:EE:FF', 'uuid')


@pytest.mark.asyncio
async def test_rfcomm_connect(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.socket.AF_BLUETOOTH', 31, create=True)
    mocker.patch('mdrtool.transport.socket.BTPROTO_RFCOMM', 3, create=True)
    sock = mocker.Mock()
    mocker.patch('mdrtool.transport.socket.socket', return_value=sock)
    loop = mocker.Mock()
    loop.sock_connect = mocker.AsyncMock()
    mocker.patch('mdrtool.transport.asyncio.get_running_loop', return_value=loop)
    transport = await RFCOMMTransport.connect('AA:BB:CC:DD:EE:FF', 5)
    assert isinstance(transport, RFCOMMTransport)
    sock.setblocking.assert_called_once_with(False)
    loop.sock_connect.assert_awaited_once_with(sock, ('AA:BB:CC:DD:EE:FF', 5))


@pytest.mark.asyncio
async def test_discover_service_channel(mocker: MockerFixture) -> None:
    _mock_l2cap(mocker)
    channel = await RFCOMMTransport.discover_service_channel('AA:BB:CC:DD:EE:FF', _MDR_UUID)
    assert channel == 9


@pytest.mark.asyncio
async def test_discover_service_channel_connect_error(mocker: MockerFixture) -> None:
    sock = _mock_l2cap(mocker, connect_error=True)
    assert await RFCOMMTransport.discover_service_channel('AA:BB:CC:DD:EE:FF', _MDR_UUID) is None
    sock.close.assert_called_once_with()


@pytest.mark.asyncio
async def test_discover_channel_returns_first_match(mocker: MockerFixture) -> None:
    _mock_l2cap(mocker)
    assert await RFCOMMTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (9, SERVICE_UUIDS[0][1])


@pytest.mark.asyncio
async def test_discover_channel_absent(mocker: MockerFixture) -> None:
    _mock_l2cap(mocker, bytes((0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)))
    assert await RFCOMMTransport.discover_channel('AA:BB:CC:DD:EE:FF') is None


@pytest.mark.asyncio
async def test_rfcomm_socket_io() -> None:
    local, remote = socket.socketpair()
    local.setblocking(False)
    transport = RFCOMMTransport(local)
    try:
        remote.sendall(b'data')
        assert await transport.recv(16, 2.0) == b'data'
        await transport.send(b'xy')
        assert remote.recv(16) == b'xy'
    finally:
        await transport.close()
        remote.close()


@pytest.mark.asyncio
async def test_rfcomm_recv_timeout() -> None:
    local, remote = socket.socketpair()
    local.setblocking(False)
    transport = RFCOMMTransport(local)
    try:
        assert await transport.recv(16, 0.05) == b''
    finally:
        await transport.close()
        remote.close()


_MANAGED_OBJECTS = {
    '/org/bluez/hci0': {
        'org.bluez.Adapter1': {}
    },
    '/org/bluez/hci0/dev_ult': {
        'org.bluez.Device1': {
            'Connected': ('b', True),
            'Address': ('s', 'A8:E6:E8:67:72:56'),
            'UUIDs': ('as', [_MDR_UUID]),
        },
    },
    '/org/bluez/hci0/dev_mouse': {
        'org.bluez.Device1': {
            'Connected': ('b', True),
            'Address': ('s', 'D5:26:FC:FB:5A:C7'),
            'UUIDs': ('as', ['00001812-0000-1000-8000-00805f9b34fb']),
        },
    },
    '/org/bluez/hci0/dev_off': {
        'org.bluez.Device1': {
            'Connected': ('b', False),
            'Address': ('s', 'AC:80:0A:1B:5A:09'),
            'UUIDs': ('as', [_MDR_UUID]),
        },
    },
}


def test_connected_addresses(mocker: MockerFixture) -> None:
    connection = mocker.Mock()
    connection.send_and_get_reply.return_value = mocker.Mock(body=[_MANAGED_OBJECTS])
    mocker.patch('mdrtool.transport.open_dbus_connection', return_value=connection)
    assert RFCOMMTransport.connected_addresses() == ('A8:E6:E8:67:72:56',)
    connection.close.assert_called_once_with()


def test_connected_addresses_dbus_unavailable(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.open_dbus_connection', side_effect=OSError)
    assert RFCOMMTransport.connected_addresses() == ()


def test_connected_addresses_base() -> None:
    assert Transport.connected_addresses() == ()
