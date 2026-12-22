"""
Minimal sans-I/O Service Discovery Protocol (SDP) client.

Just enough of SDP to ask a device's SDP server for the RFCOMM channel of a service UUID, without
the deprecated BlueZ ``sdptool`` binary. :py:func:`service_search_attribute_request` builds a
``ServiceSearchAttributeRequest`` for one UUID, and :py:func:`rfcomm_channel` reads the RFCOMM
channel out of the ``ServiceSearchAttributeResponse``. The caller moves the bytes over an L2CAP
socket to PSM 1.
"""
from __future__ import annotations

import uuid as uuid_module

__all__ = ('protocol_descriptor_channel', 'rfcomm_channel', 'service_search_attribute_request')

_SSA_REQUEST = 0x06
_SSA_RESPONSE = 0x07
_RFCOMM_UUID = 0x0003
_PROTOCOL_DESCRIPTOR_LIST = 0x0004
_MAX_ATTRIBUTE_BYTES = 0xFFFF
_UUID16_MAX = 0xFFFF
_BASE_UUID_BITS = 96
_RESPONSE_HEADER = 7
_TYPE_NIL = 0
_TYPE_UINT = 1
_TYPE_UUID = 3
_TYPE_SEQUENCE = 6
_TYPE_ALTERNATIVE = 7
_SIZE_1BYTE_LEN = 5
_SIZE_2BYTE_LEN = 6
_MIN_DESCRIPTOR_ELEMENTS = 2
_FIXED_SIZES = {0: 1, 1: 2, 2: 4, 3: 8, 4: 16}


def service_search_attribute_request(service_uuid: str) -> bytes:
    """
    Build an SDP ``ServiceSearchAttributeRequest`` for one service UUID.

    The request searches for ``service_uuid`` and asks only for the ``ProtocolDescriptorList``
    attribute, which is where the RFCOMM channel is recorded.

    Parameters
    ----------
    service_uuid : str
        The service UUID to search for, in the usual ``8-4-4-4-12`` hex form.

    Returns
    -------
    bytes
        The complete SDP PDU to send to the device's SDP server.
    """
    uuid_bytes = uuid_module.UUID(service_uuid).bytes
    pattern = bytes((0x35, len(uuid_bytes) + 1, 0x1C)) + uuid_bytes
    attributes = bytes((0x35, 0x03, 0x09)) + _PROTOCOL_DESCRIPTOR_LIST.to_bytes(2, 'big')
    body = pattern + _MAX_ATTRIBUTE_BYTES.to_bytes(2, 'big') + attributes + b'\x00'
    return bytes((_SSA_REQUEST, 0x00, 0x00)) + len(body).to_bytes(2, 'big') + body


def rfcomm_channel(response: bytes) -> int | None:
    """
    Read the RFCOMM channel from an SDP ``ServiceSearchAttributeResponse``.

    Parameters
    ----------
    response : bytes
        The SDP response from the device's SDP server.

    Returns
    -------
    int | None
        The RFCOMM channel, or ``None`` when the response is malformed or advertises no RFCOMM
        protocol descriptor.
    """
    if len(response) <= _RESPONSE_HEADER or response[0] != _SSA_RESPONSE:
        return None
    return protocol_descriptor_channel(response[_RESPONSE_HEADER:])


def protocol_descriptor_channel(element: bytes) -> int | None:
    """
    Read the RFCOMM channel from one SDP data element.

    Parameters
    ----------
    element : bytes
        An encoded SDP data element, such as the raw ``ProtocolDescriptorList`` attribute value.

    Returns
    -------
    int | None
        The RFCOMM channel, or ``None`` when the element is malformed or has no RFCOMM protocol
        descriptor.
    """
    try:
        node, _ = _parse_element(element, 0)
    except (IndexError, ValueError):
        return None
    return _find_channel(node)


def _parse_element(data: bytes, index: int) -> tuple[object, int]:
    descriptor = data[index]
    index += 1
    kind = descriptor >> 3
    size_index = descriptor & 0x07
    if size_index in _FIXED_SIZES:
        size = 0 if kind == _TYPE_NIL else _FIXED_SIZES[size_index]
    elif size_index == _SIZE_1BYTE_LEN:
        size = data[index]
        index += 1
    elif size_index == _SIZE_2BYTE_LEN:
        size = int.from_bytes(data[index:index + 2], 'big')
        index += 2
    else:
        size = int.from_bytes(data[index:index + 4], 'big')
        index += 4
    if kind in {_TYPE_SEQUENCE, _TYPE_ALTERNATIVE}:
        end = index + size
        elements: list[object] = []
        while index < end:
            element, index = _parse_element(data, index)
            elements.append(element)
        return ('seq', elements), index
    chunk = data[index:index + size]
    index += size
    if kind == _TYPE_UINT:
        return ('uint', int.from_bytes(chunk, 'big')), index
    if kind == _TYPE_UUID:
        return ('uuid', int.from_bytes(chunk, 'big')), index
    return ('other', chunk), index


def _is_rfcomm(value: int) -> bool:
    short = value if value <= _UUID16_MAX else (value >> _BASE_UUID_BITS) & 0xFFFFFFFF
    return short == _RFCOMM_UUID


def _find_channel(node: object) -> int | None:
    if not (isinstance(node, tuple) and node[0] == 'seq'):
        return None
    elements = node[1]
    if (len(elements) >= _MIN_DESCRIPTOR_ELEMENTS and elements[0][0] == 'uuid'
            and _is_rfcomm(elements[0][1]) and elements[1][0] == 'uint'):
        return int(elements[1][1])
    for element in elements:
        channel = _find_channel(element)
        if channel is not None:
            return channel
    return None
