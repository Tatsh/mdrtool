from __future__ import annotations

from typing import TYPE_CHECKING

from typing_extensions import override
import pytest

from mdrtool.constants import ACK, DATA_TYPE
from mdrtool.protocol import FrameError, Link, decode, encode
from mdrtool.transport import Transport

if TYPE_CHECKING:
    from typing import Self


class _FakeTransport(Transport):
    name = 'fake-test'

    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = list(chunks)
        self.sent: list[bytes] = []

    @classmethod
    @override
    def connect(cls, address: str, channel: int) -> Self:
        return cls([])

    @classmethod
    @override
    def discover_channel(cls, address: str) -> tuple[int, int] | None:
        return 1, 2

    @classmethod
    @override
    def is_available(cls) -> bool:
        return True

    @override
    def close(self) -> None:
        return

    @override
    def recv(self, size: int, timeout: float | None = None) -> bytes:
        return self._chunks.pop(0) if self._chunks else b''

    @override
    def send(self, data: bytes) -> None:
        self.sent.append(data)


@pytest.mark.parametrize('payload', [b'', b'\x12\x02', b'\x3e\x3d\x3c', bytes(range(256))])
def test_encode_decode_round_trip(payload: bytes) -> None:
    data_type, seq, out = decode(encode(0x0C, 1, payload))
    assert (data_type, seq, out) == (0x0C, 1, payload)


def test_decode_missing_markers() -> None:
    with pytest.raises(FrameError):
        decode(b'\x00' * 9)


def test_decode_bad_checksum() -> None:
    frame = bytearray(encode(0x0C, 0, b'\x01\x02'))
    frame[-2] ^= 0xFF
    with pytest.raises(FrameError):
        decode(bytes(frame))


def test_link_send_returns_on_ack() -> None:
    transport = _FakeTransport([encode(ACK, 1, b'')])
    received = Link(transport).send(1, b'\x12\x02')
    assert received == []
    assert transport.sent[0] == encode(DATA_TYPE[1], 0, b'\x12\x02')


def test_link_request_matches_reply() -> None:
    transport = _FakeTransport([encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, b'\x13\x02\x02')])
    assert Link(transport).request(1, b'\x12\x02') == b'\x13\x02\x02'


def test_link_request_times_out() -> None:
    transport = _FakeTransport([encode(ACK, 1, b'')])
    with pytest.raises(TimeoutError):
        Link(transport).request(1, b'\x12\x02')
