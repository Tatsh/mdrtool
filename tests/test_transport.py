from __future__ import annotations

from typing import TYPE_CHECKING
import socket

import pytest

from mdrtool.transport import (
    RFCOMMTransport,
    Transport,
    UnknownBackendError,
    UnsupportedPlatform,
    default_backend,
    get_backend,
)

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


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


def _sdptool_process(mocker: MockerFixture, stdout: bytes) -> object:
    process = mocker.Mock()
    process.communicate = mocker.AsyncMock(return_value=(stdout, b''))
    return process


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
async def test_discover_channel_requires_sdptool(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value=None)
    with pytest.raises(FileNotFoundError):
        await RFCOMMTransport.discover_channel('AA:BB:CC:DD:EE:FF')


@pytest.mark.asyncio
async def test_discover_channel_parses_output(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value='/usr/bin/sdptool')
    mocker.patch('mdrtool.transport.asyncio.create_subprocess_exec',
                 mocker.AsyncMock(return_value=_sdptool_process(mocker, b'Channel: 9\n')))
    assert await RFCOMMTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (9, 2)


@pytest.mark.asyncio
async def test_discover_channel_absent(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value='/usr/bin/sdptool')
    mocker.patch('mdrtool.transport.asyncio.create_subprocess_exec',
                 mocker.AsyncMock(return_value=_sdptool_process(mocker, b'no service')))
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
