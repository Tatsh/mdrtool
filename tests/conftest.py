"""Configuration for Pytest."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, NoReturn, Self
import asyncio
import os

from click.testing import CliRunner
from typing_extensions import override
import pytest

from mdrtool.protocol import Link
from mdrtool.transport import Transport

if TYPE_CHECKING:
    from collections.abc import Callable
    import socket

if os.getenv('_PYTEST_RAISE', '0') != '0':  # pragma no cover

    @pytest.hookimpl(tryfirst=True)
    def pytest_exception_interact(call: pytest.CallInfo[None]) -> NoReturn:
        assert call.excinfo is not None
        raise call.excinfo.value

    @pytest.hookimpl(tryfirst=True)
    def pytest_internalerror(excinfo: pytest.ExceptionInfo[BaseException]) -> NoReturn:
        raise excinfo.value


@pytest.fixture(autouse=True)
def recover_stale_process_cwd(request: pytest.FixtureRequest) -> None:
    """
    Recover when the process cwd was removed mid-session.

    Gentoo Portage test phases often run pytest with aggressive temporary-directory retention.
    The process working directory can then point at a path that no longer exists, so
    ``Path.cwd()`` raises ``FileNotFoundError`` before ``monkeypatch.chdir`` can save the
    prior cwd.
    """
    try:
        Path.cwd()
    except FileNotFoundError:
        os.chdir(Path(request.config.rootpath))


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


class ScriptedTransport(Transport):
    """A transport that replays scripted receive chunks and records what is sent."""
    name = 'scripted'

    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = list(chunks)
        self.sent: list[bytes] = []
        """Every frame written to the transport."""

    @classmethod
    @override
    async def connect(cls, address: str, channel: int) -> Self:
        raise NotImplementedError

    @classmethod
    @override
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        raise NotImplementedError

    @classmethod
    @override
    def is_available(cls) -> bool:
        return True

    @override
    async def close(self) -> None:
        return

    @override
    async def recv(self, size: int, timeout: float | None = None) -> bytes:
        return self._chunks.pop(0) if self._chunks else b''

    @override
    async def send(self, data: bytes) -> None:
        self.sent.append(data)


@pytest.fixture
def make_link() -> Callable[[list[bytes]], tuple[Link, ScriptedTransport]]:
    def factory(chunks: list[bytes]) -> tuple[Link, ScriptedTransport]:
        transport = ScriptedTransport(chunks)
        return Link(transport), transport

    return factory


@pytest.fixture
def make_transport() -> Callable[[list[bytes]], ScriptedTransport]:
    def factory(chunks: list[bytes]) -> ScriptedTransport:
        return ScriptedTransport(chunks)

    return factory


class LoopbackTransport(Transport):
    """A transport over one end of a real socket pair, for end-to-end tests."""
    name = 'loopback'

    def __init__(self, sock: socket.socket) -> None:
        self._sock = sock
        self._sock.setblocking(False)

    @classmethod
    @override
    async def connect(cls, address: str, channel: int) -> Self:
        raise NotImplementedError

    @classmethod
    @override
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        raise NotImplementedError

    @classmethod
    @override
    def is_available(cls) -> bool:
        return True

    @override
    async def close(self) -> None:
        self._sock.close()

    @override
    async def recv(self, size: int, timeout: float | None = None) -> bytes:
        loop = asyncio.get_running_loop()
        try:
            return await asyncio.wait_for(loop.sock_recv(self._sock, size), timeout)
        except TimeoutError:
            return b''

    @override
    async def send(self, data: bytes) -> None:
        await asyncio.get_running_loop().sock_sendall(self._sock, data)


@pytest.fixture
def loopback_transport() -> type[LoopbackTransport]:
    return LoopbackTransport
