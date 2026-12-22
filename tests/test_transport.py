from __future__ import annotations

from typing import TYPE_CHECKING
import socket

import pytest

from mdrtool.transport import (
    RfcommTransport,
    UnknownBackendError,
    UnsupportedPlatform,
    available_backends,
    default_backend,
    get_backend,
)

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def test_get_backend_returns_registered() -> None:
    assert get_backend('rfcomm') is RfcommTransport


def test_get_backend_unknown() -> None:
    with pytest.raises(UnknownBackendError):
        get_backend('does-not-exist')


def test_rfcomm_is_available_returns_bool() -> None:
    assert isinstance(RfcommTransport.is_available(), bool)


def test_default_backend_is_registered() -> None:
    assert default_backend() in {get_backend(name) for name in available_backends()}


def test_default_backend_unsupported_platform(mocker: MockerFixture) -> None:
    mocker.patch.object(RfcommTransport, 'is_available', return_value=False)
    with pytest.raises(UnsupportedPlatform):
        default_backend()


def _sdptool_process(mocker: MockerFixture, stdout: bytes) -> object:
    process = mocker.Mock()
    process.communicate = mocker.AsyncMock(return_value=(stdout, b''))
    return process


@pytest.mark.asyncio
async def test_discover_channel_requires_sdptool(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value=None)
    with pytest.raises(FileNotFoundError):
        await RfcommTransport.discover_channel('AA:BB:CC:DD:EE:FF')


@pytest.mark.asyncio
async def test_discover_channel_parses_output(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value='/usr/bin/sdptool')
    mocker.patch('mdrtool.transport.asyncio.create_subprocess_exec',
                 mocker.AsyncMock(return_value=_sdptool_process(mocker, b'Channel: 9\n')))
    assert await RfcommTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (9, 2)


@pytest.mark.asyncio
async def test_discover_channel_absent(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value='/usr/bin/sdptool')
    mocker.patch('mdrtool.transport.asyncio.create_subprocess_exec',
                 mocker.AsyncMock(return_value=_sdptool_process(mocker, b'no service')))
    assert await RfcommTransport.discover_channel('AA:BB:CC:DD:EE:FF') is None


@pytest.mark.asyncio
async def test_rfcomm_socket_io() -> None:
    local, remote = socket.socketpair()
    local.setblocking(False)
    transport = RfcommTransport(local)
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
    transport = RfcommTransport(local)
    try:
        assert await transport.recv(16, 0.05) == b''
    finally:
        await transport.close()
        remote.close()
