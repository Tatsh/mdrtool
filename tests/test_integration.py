from __future__ import annotations

from typing import TYPE_CHECKING
import socket
import threading

import pytest

from mdrtool.constants import ACK, DATA_TYPE, END, START
from mdrtool.firmware import tandem_fota_update
from mdrtool.protocol import FrameError, Link, decode, encode

if TYPE_CHECKING:
    from .conftest import LoopbackTransport

_MAX_PACKET = 256
_REQUIRED_TIME = 5


def _mdr_device(sock: socket.socket, received: bytearray) -> None:
    buf = bytearray()
    device_seq = 0
    sock.settimeout(5.0)
    while True:
        try:
            chunk = sock.recv(4096)
        except TimeoutError:
            return
        if not chunk:
            return
        buf += chunk
        while (start := buf.find(START)) >= 0 and (end := buf.find(END, start)) >= 0:
            raw = bytes(buf[start:end + 1])
            del buf[:end + 1]
            try:
                data_type, seq, payload = decode(raw)
            except FrameError:
                continue
            if data_type == ACK:
                continue
            sock.sendall(encode(ACK, 1 - seq, b''))
            reply = _device_reply(payload, received)
            if reply is not None:
                sock.sendall(encode(DATA_TYPE[1], device_seq, reply))
                device_seq ^= 1


def _device_reply(payload: bytes, received: bytearray) -> bytes | None:
    head = payload[:2]
    if head == b'\x32\x10':
        return b'\x33\x10\x01'
    if head == b'\x38\x11' and payload[2] == 0x01:
        return b'\x39\x11\x01\x00'
    if head == b'\x38\x12':
        return b'\x39\x12\x03\x00' + _MAX_PACKET.to_bytes(4, 'big') + (0).to_bytes(4, 'big')
    if head == b'\x3e\x12':
        length = int.from_bytes(payload[6:10], 'big')
        received += payload[10:10 + length]
        return None
    if head == b'\x38\x11' and payload[2] == 0x04:
        return b'\x39\x11\x04\x00'
    if head == b'\x38\x13':
        return b'\x39\x13\x06\x00' + _REQUIRED_TIME.to_bytes(2, 'big')
    return None


@pytest.mark.asyncio
async def test_tandem_fota_end_to_end_over_a_real_socket(
        loopback_transport: type[LoopbackTransport]) -> None:
    driver_sock, device_sock = socket.socketpair()
    received = bytearray()
    thread = threading.Thread(target=_mdr_device, args=(device_sock, received))
    thread.start()
    image = bytes(range(256)) + bytes(range(9))
    try:
        required = await tandem_fota_update(Link(loopback_transport(driver_sock)),
                                            image,
                                            fw_version='2.5.1',
                                            file_name='fw.bin',
                                            mac_type='none')
    finally:
        driver_sock.close()
        thread.join(timeout=10.0)
    assert required == _REQUIRED_TIME
    assert bytes(received) == image
