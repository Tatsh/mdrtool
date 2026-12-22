from __future__ import annotations

from typing import TYPE_CHECKING
import logging

from typing_extensions import override
import pytest

from mdrtool.constants import ACK, DATA_TYPE, END, ESC, START
from mdrtool.protocol import (
    AckReceived,
    Connection,
    DataReceived,
    FrameBuffer,
    FrameError,
    Link,
    decode,
    encode,
)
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
    async def connect(cls, address: str, channel: int) -> Self:
        return cls([])

    @classmethod
    @override
    async def discover_channel(cls, address: str) -> tuple[int, int] | None:
        return 1, 2

    @classmethod
    @override
    def is_available(cls) -> bool:
        return True

    @override
    async def close(self) -> None:
        return

    @override
    async def recv(self, size: int, wait: float | None = None) -> bytes:
        return self._chunks.pop(0) if self._chunks else b''

    @override
    async def send(self, data: bytes) -> None:
        self.sent.append(data)


def _frame_with_body(body: bytes) -> bytes:
    out = bytearray((START,))
    for b in body:
        out += bytes((ESC, b & ~0x10)) if b in {START, END, ESC} else bytes((b,))
    out.append(END)
    return bytes(out)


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


def test_decode_length_field_mismatch() -> None:
    body = bytearray((DATA_TYPE[1], 0)) + (99).to_bytes(4, 'big') + b'\x13\x02\x02'
    body.append(sum(body) & 0xFF)
    with pytest.raises(FrameError, match='length'):
        decode(_frame_with_body(bytes(body)))


def test_frame_buffer_drops_undecodable_frame() -> None:
    body = bytearray((DATA_TYPE[1], 0)) + (3).to_bytes(4, 'big') + b'\x13\x02\x02'
    body.append((sum(body) + 1) & 0xFF)
    buffer = FrameBuffer()
    assert buffer.feed(_frame_with_body(bytes(body))) == []


@pytest.mark.asyncio
async def test_link_send_returns_on_ack() -> None:
    transport = _FakeTransport([encode(ACK, 1, b'')])
    received = await Link(transport).send(1, b'\x12\x02')
    assert received == []
    assert transport.sent[0] == encode(DATA_TYPE[1], 0, b'\x12\x02')


@pytest.mark.asyncio
async def test_link_request_matches_reply() -> None:
    transport = _FakeTransport([encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, b'\x13\x02\x02')])
    assert await Link(transport).request(1, b'\x12\x02') == b'\x13\x02\x02'


@pytest.mark.asyncio
async def test_link_logs_frames_at_debug(caplog: pytest.LogCaptureFixture) -> None:
    transport = _FakeTransport([encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, b'\x13\x02\x02')])
    with caplog.at_level(logging.DEBUG, logger='mdrtool.protocol'):
        await Link(transport).request(1, b'\x12\x02')
    messages = [record.getMessage() for record in caplog.records]
    assert any(message.startswith('TX ') for message in messages)
    assert any(message.startswith('RX ') for message in messages)
    assert any('RX data table 1' in message for message in messages)
    assert any('RX ack seq' in message for message in messages)


@pytest.mark.asyncio
async def test_link_request_times_out() -> None:
    transport = _FakeTransport([encode(ACK, 1, b'')])
    with pytest.raises(TimeoutError):
        await Link(transport).request(1, b'\x12\x02')


@pytest.mark.asyncio
async def test_link_request_matches_reply_before_ack() -> None:
    transport = _FakeTransport([encode(DATA_TYPE[1], 0, b'\x13\x02\x02') + encode(ACK, 1, b'')])
    assert await Link(transport).request(1, b'\x12\x02') == b'\x13\x02\x02'


@pytest.mark.asyncio
async def test_link_request_skips_non_matching_reply() -> None:
    transport = _FakeTransport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\xff\x02') + encode(DATA_TYPE[1], 0, b'\x13\x02\x02'),
    ])
    assert await Link(transport).request(1, b'\x12\x02') == b'\x13\x02\x02'


@pytest.mark.asyncio
async def test_link_request_skips_non_matching_and_duplicate_before_ack() -> None:
    transport = _FakeTransport([
        encode(DATA_TYPE[1], 0, b'\xff\x02') + encode(DATA_TYPE[1], 0, b'\xff\x02') +
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x13\x02\x02'),
    ])
    assert await Link(transport).request(1, b'\x12\x02') == b'\x13\x02\x02'


@pytest.mark.asyncio
async def test_link_send_times_out_without_ack() -> None:
    transport = _FakeTransport([])
    with pytest.raises(TimeoutError):
        await Link(transport).send(1, b'\x12\x02', retries=2)


@pytest.mark.asyncio
async def test_link_receive_handles_ack_and_duplicate() -> None:
    transport = _FakeTransport([
        encode(ACK, 1, b'') + encode(DATA_TYPE[1], 0, b'\x13\x02\x02') +
        encode(DATA_TYPE[1], 0, b'\x13\x02\x02'),
    ])
    seen = [item async for item in Link(transport).receive(0.1)]
    assert seen == [(1, b'\x13\x02\x02')]


def test_frame_buffer_reassembles_split_frame() -> None:
    frame = encode(DATA_TYPE[1], 0, b'\x13\x02\x02')
    buffer = FrameBuffer()
    assert buffer.feed(frame[:3]) == []
    assert buffer.feed(frame[3:]) == [(DATA_TYPE[1], 0, b'\x13\x02\x02')]


def test_connection_sans_io_round_trip() -> None:
    connection = Connection()
    assert decode(connection.frame(1, b'\x12\x02')) == (DATA_TYPE[1], 0, b'\x12\x02')
    connection.receive_data(encode(ACK, 1, b''))
    ack_event = connection.next_event()
    assert isinstance(ack_event, AckReceived)
    assert ack_event.seq == 1
    assert connection.sequence == 1
    assert connection.next_event() is None
    connection.receive_data(encode(DATA_TYPE[1], 0, b'\x13\x02\x02'))
    data_event = connection.next_event()
    assert isinstance(data_event, DataReceived)
    assert (data_event.table, data_event.payload) == (1, b'\x13\x02\x02')
    assert decode(data_event.ack)[0] == ACK
    assert not data_event.duplicate


def test_connection_marks_duplicate_sequence() -> None:
    connection = Connection()
    connection.receive_data(encode(DATA_TYPE[1], 0, b'\x13\x02\x02'))
    connection.receive_data(encode(DATA_TYPE[1], 0, b'\x13\x02\x02'))
    first, second = connection.next_event(), connection.next_event()
    assert isinstance(first, DataReceived)
    assert isinstance(second, DataReceived)
    assert not first.duplicate
    assert second.duplicate


def test_connection_queues_both_events_from_one_chunk() -> None:
    connection = Connection()
    connection.receive_data(encode(ACK, 1, b'') + encode(DATA_TYPE[1], 0, b'\x13\x02\x02'))
    assert isinstance(connection.next_event(), AckReceived)
    assert isinstance(connection.next_event(), DataReceived)
    assert connection.next_event() is None
