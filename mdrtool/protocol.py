"""
Frame codec and the stop-and-wait link layer.

The wire format, escaping, and acknowledgement handshake follow the transport documentation of the
``sony-headphones-protocol`` project. :py:class:`Link` drives one
:py:class:`~mdrtool.transport.Transport` connection: it sends a payload, waits for the
acknowledgement, and acknowledges every data frame it receives.
"""
from __future__ import annotations

from typing import TYPE_CHECKING
import logging

from .constants import ACK, DATA_TYPE, END, ESC, START, TABLE_OF

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .transport import Transport

__all__ = ('FrameError', 'Link', 'ProtocolError', 'decode', 'encode')

log = logging.getLogger(__name__)
_ESCAPED = (START, END, ESC)
_HEADER_LEN = 7


class ProtocolError(Exception):
    """Base class for protocol errors."""


class FrameError(ProtocolError):
    """Raised when a received frame cannot be decoded."""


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
    if len(frame) < 9 or frame[0] != START or frame[-1] != END:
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


class Link:
    """
    One connection that sends payloads with stop-and-wait acknowledgements.

    Parameters
    ----------
    transport : Transport
        Connected transport to drive.
    """
    def __init__(self, transport: Transport) -> None:
        self._transport = transport
        self._buf = bytearray()
        self._seq = 0
        self._last_rx: int | None = None

    def close(self) -> None:
        """Close the underlying transport."""
        self._transport.close()

    def receive(self, timeout: float = 2.0) -> Iterator[tuple[int, bytes]]:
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
        for data_type, seq, payload in self._frames(timeout):
            if data_type == ACK:
                continue
            self._transport.send(encode(ACK, 1 - seq, b''))
            if seq == self._last_rx:
                continue
            self._last_rx = seq
            yield TABLE_OF.get(data_type, data_type), payload

    def request(self, table: int, payload: bytes, timeout: float = 2.0) -> bytes:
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

        for table_rx, rx in self.send(table, payload):
            if matches(table_rx, rx):
                return rx
        for table_rx, rx in self.receive(timeout):
            if matches(table_rx, rx):
                return rx
        msg = f'No reply to {payload.hex(" ")}.'
        raise TimeoutError(msg)

    def send(self,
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
        frame = encode(data_type if data_type is not None else DATA_TYPE[table], self._seq, payload)
        received: list[tuple[int, bytes]] = []
        for _ in range(retries):
            self._transport.send(frame)
            for data_type_rx, seq, rx in self._frames(ack_timeout):
                if data_type_rx == ACK:
                    self._seq = seq
                    return received
                self._transport.send(encode(ACK, 1 - seq, b''))
                if seq != self._last_rx:
                    self._last_rx = seq
                    received.append((TABLE_OF.get(data_type_rx, data_type_rx), rx))
        msg = 'No acknowledgement from the headphones.'
        raise TimeoutError(msg)

    def _frames(self, timeout: float) -> Iterator[tuple[int, int, bytes]]:
        while True:
            while (s := self._buf.find(START)) >= 0 and (e := self._buf.find(END, s)) >= 0:
                raw = bytes(self._buf[s:e + 1])
                del self._buf[:e + 1]
                try:
                    yield decode(raw)
                except FrameError as exc:
                    log.warning('Dropped a frame (%s): %s', exc, raw.hex(' '))
            chunk = self._transport.recv(4096, timeout)
            if not chunk:
                return
            self._buf += chunk
