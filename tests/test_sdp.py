from __future__ import annotations

import uuid as uuid_module

import pytest

from mdrtool.sdp import (
    protocol_descriptor_channel,
    rfcomm_channel,
    service_search_attribute_request,
)

_SPP = '00001101-0000-1000-8000-00805f9b34fb'
_RFCOMM_128 = 0x0000000300001000800000805F9B34FB


def _seq(*parts: bytes, size_index: int = 5) -> bytes:
    content = b''.join(parts)
    descriptor = (6 << 3) | size_index
    if size_index == 5:
        length = bytes((len(content),))
    elif size_index == 6:
        length = len(content).to_bytes(2, 'big')
    else:
        length = len(content).to_bytes(4, 'big')
    return bytes((descriptor,)) + length + content


def _alt(*parts: bytes) -> bytes:
    content = b''.join(parts)
    return bytes(((7 << 3) | 5, len(content))) + content


def _uuid16(value: int) -> bytes:
    return bytes((0x19,)) + value.to_bytes(2, 'big')


def _uuid128(value: int) -> bytes:
    return bytes((0x1C,)) + value.to_bytes(16, 'big')


def _uint8(value: int) -> bytes:
    return bytes((0x08, value))


def _uint16(value: int) -> bytes:
    return bytes((0x09,)) + value.to_bytes(2, 'big')


def _response(attribute_lists: bytes) -> bytes:
    body = len(attribute_lists).to_bytes(2, 'big') + attribute_lists + b'\x00'
    return bytes((0x07, 0x00, 0x00)) + len(body).to_bytes(2, 'big') + body


def test_request_encodes_uuid_and_attribute() -> None:
    request = service_search_attribute_request(_SPP)
    uuid_bytes = uuid_module.UUID(_SPP).bytes
    assert request == (bytes((0x06, 0x00, 0x00, 0x00, 0x1b, 0x35, 0x11, 0x1c)) + uuid_bytes + bytes(
        (0xff, 0xff, 0x35, 0x03, 0x09, 0x00, 0x04, 0x00)))


def test_channel_found_across_element_forms() -> None:
    rfcomm = _seq(_uuid16(0x0003), _uint8(9))
    l2cap = _seq(_uuid16(0x0100), _uint16(1))
    protocols = _seq(l2cap, rfcomm, size_index=6)
    extras = _seq(b'\x00', bytes((0x28, 0x01)), _alt(_uuid16(0x1234)), size_index=7)
    record = _seq(_uint16(0x0004), protocols)
    assert rfcomm_channel(_response(_seq(extras, record))) == 9


def test_channel_from_128bit_uuid() -> None:
    record = _seq(_uint16(0x0004), _seq(_seq(_uuid128(_RFCOMM_128), _uint8(5))))
    assert rfcomm_channel(_response(_seq(record))) == 5


def test_channel_missing_returns_none() -> None:
    record = _seq(_uint16(0x0004), _seq(_seq(_uuid16(0x0100), _uint16(1))))
    assert rfcomm_channel(_response(_seq(record))) is None


@pytest.mark.parametrize('response', [
    b'',
    bytes((0x06, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)),
    bytes((0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x35, 0x05)),
])
def test_channel_rejects_bad_response(response: bytes) -> None:
    assert rfcomm_channel(response) is None


@pytest.mark.parametrize(('element', 'expected'),
                         [(_seq(_seq(_uuid16(0x0100)), _seq(_uuid16(0x0003), _uint8(7))), 7),
                          (_seq(_seq(_uuid16(0x0100), _uint16(1))), None), (b'', None),
                          (b'\x35\x05', None)])
def test_protocol_descriptor_channel(element: bytes, expected: int | None) -> None:
    assert protocol_descriptor_channel(element) == expected
