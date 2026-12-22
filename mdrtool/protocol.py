"""
Frame codec, the sans-I/O protocol state machine, and the stop-and-wait link.

The layering follows the sans-I/O pattern. :py:func:`encode`, :py:func:`decode`,
:py:class:`FrameBuffer`, and :py:class:`Connection` are pure: they move bytes in and bytes out and
perform no I/O, so they can be driven over any transport or tested on their own. :py:class:`Link` is
the with-I/O bridge: it owns a :py:class:`~mdrtool.transport.Transport`, feeds its bytes to a
:py:class:`Connection`, and implements the stop-and-wait acknowledgement handshake asynchronously.
"""
from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, NamedTuple
import logging

from .constants import ACK, DATA_TYPE, END, ESC, START, TABLE_OF

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from .transport import Transport

__all__ = ('AckReceived', 'Connection', 'DataReceived', 'FrameBuffer', 'FrameError', 'Link',
           'ProtocolError', 'decode', 'encode')

log = logging.getLogger(__name__)
_ESCAPED = (START, END, ESC)
_HEADER_LEN = 7
_MIN_FRAME_LEN = 9


class ProtocolError(Exception):
    """Base class for protocol errors."""


class FrameError(ProtocolError):
    """Raised when a received frame cannot be decoded."""


class AckReceived(NamedTuple):
    """An acknowledgement frame was received."""

    seq: int
    """Sequence number the acknowledgement carried."""


class DataReceived(NamedTuple):
    """A data frame was received."""

    table: int
    """Command table the frame arrived on."""
    payload: bytes
    """Frame payload."""
    ack: bytes
    """Acknowledgement frame to transmit in reply."""
    duplicate: bool
    """Whether this repeats the previous frame's sequence number."""


def encode(data_type: int, seq: int, payload: bytes) -> bytes:
    """
    Build a complete frame from a data type, sequence number, and payload.

    Parameters
    ----------
    data_type : int
        Data type byte, such as ``DATA_MDR``.
    seq : int
        Sequence number, ``0`` or ``1``.
    payload : bytes
        Message payload.

    Returns
    -------
    bytes
        The framed, escaped bytes ready to send.
    """
    body = bytes((data_type, seq)) + len(payload).to_bytes(4, 'big') + payload
    body += bytes((sum(body) & 0xFF,))
    out = bytearray((START,))
    for b in body:
        out += bytes((ESC, b & ~0x10)) if b in _ESCAPED else bytes((b,))
    out.append(END)
    return bytes(out)


def decode(frame: bytes) -> tuple[int, int, bytes]:
    """
    Decode one frame into its data type, sequence number, and payload.

    Parameters
    ----------
    frame : bytes
        A complete frame including its start and end markers.

    Returns
    -------
    tuple[int, int, bytes]
        The data type, sequence number, and payload.

    Raises
    ------
    FrameError
        When the markers are absent, the checksum is wrong, or the length field disagrees with the
        payload length.
    """
    if len(frame) < _MIN_FRAME_LEN or frame[0] != START or frame[-1] != END:
        msg = 'Frame markers are missing.'
        raise FrameError(msg)
    body, it = bytearray(), iter(frame[1:-1])
    for b in it:
        body.append(next(it) | 0x10 if b == ESC else b)
    if sum(body[:-1]) & 0xFF != body[-1]:
        msg = 'Frame checksum is wrong.'
        raise FrameError(msg)
    if int.from_bytes(body[2:6], 'big') != len(body) - _HEADER_LEN:
        msg = 'Frame length field disagrees with the payload length.'
        raise FrameError(msg)
    return body[0], body[1], bytes(body[6:-1])


class FrameBuffer:
    """
    Reassembles frames from a byte stream.

    This is sans-I/O: feed it the bytes read from somewhere and it returns the frames that have
    arrived so far, buffering any partial frame for the next call.
    """
    def __init__(self) -> None:
        self._buf = bytearray()

    def feed(self, data: bytes) -> list[tuple[int, int, bytes]]:
        """
        Add received bytes and return every complete frame now available.

        Parameters
        ----------
        data : bytes
            Bytes read from the transport.

        Returns
        -------
        list[tuple[int, int, bytes]]
            The data type, sequence number, and payload of each complete frame. Frames that fail to
            decode are dropped with a warning.
        """
        self._buf += data
        frames: list[tuple[int, int, bytes]] = []
        while (start := self._buf.find(START)) >= 0 and (end := self._buf.find(END, start)) >= 0:
            raw = bytes(self._buf[start:end + 1])
            del self._buf[:end + 1]
            try:
                frames.append(decode(raw))
            except FrameError as exc:
                log.warning('Dropped a frame (%s): %s', exc, raw.hex(' '))
        return frames


class Connection:
    """
    Sans-I/O MDR protocol state machine.

    It performs no I/O. Build command frames with :py:meth:`frame`, feed received bytes to
    :py:meth:`receive_data`, then pull events with :py:meth:`next_event` and transmit the frame
    bytes and the acknowledgement carried on each event. The caller owns the transport, so the same
    state machine drives RFCOMM, a test double, or any other byte stream.
    """
    def __init__(self) -> None:
        self._frames = FrameBuffer()
        self._pending: deque[AckReceived | DataReceived] = deque()
        self._tx_seq = 0
        self._last_rx_seq: int | None = None

    @property
    def sequence(self) -> int:
        """Sequence number the next frame from :py:meth:`frame` will carry."""
        return self._tx_seq

    def frame(self, table: int, payload: bytes, *, data_type: int | None = None) -> bytes:
        """
        Build the frame bytes for a command.

        Parameters
        ----------
        table : int
            Command table number.
        payload : bytes
            Message payload.
        data_type : int | None
            Data type byte to use. Defaults to the table's normal data type. Pass
            :py:data:`~mdrtool.constants.LARGE_DATA_MDR` for a large-data frame.

        Returns
        -------
        bytes
            The frame to transmit.
        """
        chosen = data_type if data_type is not None else DATA_TYPE[table]
        return encode(chosen, self._tx_seq, payload)

    def receive_data(self, data: bytes) -> None:
        """
        Feed received bytes, queueing an event per complete frame.

        Parameters
        ----------
        data : bytes
            Bytes read from the transport.
        """
        for frame_type, seq, payload in self._frames.feed(data):
            if frame_type == ACK:
                self._tx_seq = seq
                self._pending.append(AckReceived(seq))
            else:
                duplicate = seq == self._last_rx_seq
                self._last_rx_seq = seq
                self._pending.append(
                    DataReceived(TABLE_OF.get(frame_type, frame_type),
                                 payload,
                                 encode(ACK, 1 - seq, b''),
                                 duplicate=duplicate))

    def next_event(self) -> AckReceived | DataReceived | None:
        """
        Pull the next queued event, or ``None`` when none remain.

        Returns
        -------
        AckReceived | DataReceived | None
            The next event in arrival order, or ``None`` when the queue is empty.
        """
        return self._pending.popleft() if self._pending else None


def _log_event(event: AckReceived | DataReceived) -> None:
    if not log.isEnabledFor(logging.DEBUG):
        return
    if isinstance(event, DataReceived):
        log.debug('RX data table %d: %s', event.table, event.payload.hex(' '))
    else:
        log.debug('RX ack seq %d', event.seq)


class Link:
    """
    The with-I/O bridge: stop-and-wait acknowledgements over a transport.

    Parameters
    ----------
    transport : Transport
        Connected transport to drive.
    """
    def __init__(self, transport: Transport) -> None:
        self._transport = transport
        self._connection = Connection()

    async def close(self) -> None:
        """Close the underlying transport."""
        await self._transport.close()

    async def _send(self, frame: bytes) -> None:
        if log.isEnabledFor(logging.DEBUG):
            log.debug('TX %s', frame.hex(' '))
        await self._transport.send(frame)

    async def receive(self, timeout: float = 2.0) -> AsyncIterator[tuple[int, bytes]]:
        """
        Yield each data frame received within ``timeout`` of the previous one.

        Parameters
        ----------
        timeout : float
            Seconds to wait for each frame.

        Yields
        ------
        tuple[int, bytes]
            The command table number and payload of each data frame.
        """
        async for event in self._events(timeout):
            if isinstance(event, DataReceived):
                await self._send(event.ack)
                if not event.duplicate:
                    yield event.table, event.payload

    async def request(self, table: int, payload: bytes, timeout: float = 2.0) -> bytes:
        """
        Send a GET and return the matching reply.

        A reply matches when it arrives on the same table, its opcode is the GET opcode plus one,
        and its inquired type byte matches.

        Parameters
        ----------
        table : int
            Command table number.
        payload : bytes
            GET payload.
        timeout : float
            Seconds to wait for the reply.

        Returns
        -------
        bytes
            The matching reply payload.

        Raises
        ------
        TimeoutError
            When no matching reply arrives.
        """
        want = bytes((payload[0] + 1,))
        want_type = payload[1:2]

        def matches(table_rx: int, rx: bytes) -> bool:
            return table_rx == table and rx[:1] == want and rx[1:2] == want_type

        for table_rx, rx in await self.send(table, payload):
            if matches(table_rx, rx):
                return rx
        async for table_rx, rx in self.receive(timeout):
            if matches(table_rx, rx):
                return rx
        msg = f'No reply to {payload.hex(" ")}.'
        raise TimeoutError(msg)

    async def send(self,
                   table: int,
                   payload: bytes,
                   retries: int = 3,
                   *,
                   ack_timeout: float = 1.0,
                   data_type: int | None = None) -> list[tuple[int, bytes]]:
        """
        Send one payload, wait for its acknowledgement, and return frames seen meanwhile.

        Parameters
        ----------
        table : int
            Command table number.
        payload : bytes
            Message payload.
        retries : int
            Number of send attempts before giving up.
        ack_timeout : float
            Seconds to wait for the acknowledgement on each attempt.
        data_type : int | None
            Data type byte to send. Defaults to the table's normal data type. Pass
            :py:data:`~mdrtool.constants.LARGE_DATA_MDR` for a large-data frame.

        Returns
        -------
        list[tuple[int, bytes]]
            Data frames that arrived while waiting for the acknowledgement.

        Raises
        ------
        TimeoutError
            When no acknowledgement arrives after ``retries`` attempts.
        """
        frame = self._connection.frame(table, payload, data_type=data_type)
        received: list[tuple[int, bytes]] = []
        for _ in range(retries):
            await self._send(frame)
            async for event in self._events(ack_timeout):
                if isinstance(event, AckReceived):
                    return received
                await self._send(event.ack)
                if not event.duplicate:
                    received.append((event.table, event.payload))
        msg = 'No acknowledgement from the headphones.'
        raise TimeoutError(msg)

    async def _events(self, timeout: float) -> AsyncIterator[AckReceived | DataReceived]:
        while True:
            while (event := self._connection.next_event()) is not None:
                _log_event(event)
                yield event
            chunk = await self._transport.recv(4096, timeout)
            if not chunk:
                return
            if log.isEnabledFor(logging.DEBUG):
                log.debug('RX %s', chunk.hex(' '))
            self._connection.receive_data(chunk)
