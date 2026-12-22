from __future__ import annotations

from typing import TYPE_CHECKING

import niquests_mock
import pytest

from mdrtool.constants import ACK, DATA_TYPE, LARGE_DATA_MDR
from mdrtool.firmware import (
    InfoXMLDecryptionError,
    MalformedContainerError,
    TandemFotaError,
    decrypt_info_xml,
    fetch_info_file,
    info_xml_url,
    parse_container,
    parse_update_params,
    tandem_fota_update,
)
from mdrtool.protocol import decode, encode

if TYPE_CHECKING:
    from collections.abc import Callable

    from mdrtool.protocol import Link

    from .conftest import ScriptedTransport


def _data_frame(payload: bytes, seq: int) -> bytes:
    return encode(DATA_TYPE[1], seq, payload)


def _ack() -> bytes:
    return encode(ACK, 0, b'')


def _container() -> bytes:
    signature = bytes(range(32))
    padding = b'\xff' * (0x100 - 32)
    label_record = bytes((0x13, 0x00, 0x03, 0x00)) + b'hi\x00'
    payload = b'\x00\x01\x00\x00' + b'encryptedbody'
    return signature + padding + label_record + payload


def test_parse_container_locates_payload() -> None:
    container = parse_container(_container())
    assert container.signature == bytes(range(32))
    assert len(container.records) == 1
    assert container.records[0].tag == 0x13
    assert container.payload_offset == 0x100 + 7
    assert container.payload_size == len(b'\x00\x01\x00\x00' + b'encryptedbody')


def test_parse_container_rejects_short_file() -> None:
    with pytest.raises(MalformedContainerError):
        parse_container(b'\x00' * 16)


def test_parse_update_params() -> None:
    reply = b'\x37\x10' + bytes((3,)) + b'cat' + bytes((3,)) + b'svc' + b'\x00'
    assert parse_update_params(reply) == {'category_id': 'cat', 'service_id': 'svc'}


def test_parse_update_params_too_short() -> None:
    with pytest.raises(MalformedContainerError):
        parse_update_params(b'\x37\x10')


def test_info_xml_url() -> None:
    assert info_xml_url({
        'category_id': 'cat',
        'service_id': 'svc'
    }) == ('https://info.update.sony.net/cat/svc/info/info.xml')


def _info_content(header_lines: tuple[bytes, ...], body: bytes) -> bytes:
    return b'\r\n'.join(header_lines) + b'\r\n\r\n' + body


@pytest.mark.asyncio
async def test_fetch_info_file_splits_header_and_body() -> None:
    url = info_xml_url({'category_id': 'cat', 'service_id': 'svc'})
    with niquests_mock.mock() as mock:
        mock.get(url).respond(
            content=_info_content((b'eaid:ENC0003', b'daid:HAS0002'), b'cipherbytes'))
        info = await fetch_info_file(url)
    assert info.encryption == 'AES'
    assert info.digest_algorithm == 'MD5'
    assert info.body == b'cipherbytes'


@pytest.mark.asyncio
async def test_decrypt_info_xml_not_implemented() -> None:
    url = info_xml_url({'category_id': 'cat', 'service_id': 'svc'})
    with niquests_mock.mock() as mock:
        mock.get(url).respond(content=_info_content((b'eaid:ENC0003',), b'cipherbytes'))
        info = await fetch_info_file(url)
    with pytest.raises(InfoXMLDecryptionError):
        decrypt_info_xml(info)


@pytest.mark.asyncio
async def test_tandem_fota_update_transfers(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    start = b'\x39\x12\x03\x00' + (4).to_bytes(4, 'big') + (0).to_bytes(4, 'big')
    execute = b'\x39\x13\x06\x00' + (30).to_bytes(2, 'big')
    link, transport = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        _ack(),
        _data_frame(b'\x39\x11\x01\x00', 1),
        _ack(),
        _data_frame(start, 0),
        _ack(),
        _ack(),
        _ack(),
        _data_frame(b'\x39\x11\x04\x00', 1),
        _ack(),
        _data_frame(execute, 0),
    ])
    required = await tandem_fota_update(link,
                                        b'ABCDEFG',
                                        fw_version='2.5.1',
                                        file_name='fw.bin',
                                        mac_type='none')
    assert required == 30
    transfers = [p for dt, _seq, p in (decode(f) for f in transport.sent) if dt == LARGE_DATA_MDR]
    assert len(transfers) == 2
    assert transfers[0][:10] == b'\x3e\x12' + (0).to_bytes(4, 'big') + (4).to_bytes(4, 'big')
    assert transfers[1][:10] == b'\x3e\x12' + (4).to_bytes(4, 'big') + (3).to_bytes(4, 'big')


@pytest.mark.asyncio
async def test_tandem_fota_update_enter_error(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    link, _ = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        b'',
        _ack(),
        _data_frame(b'\x39\x11\x01\x02', 1),
        b'',
    ])
    with pytest.raises(TandemFotaError):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='2.5.1',
                                 file_name='fw.bin',
                                 mac_type='none')
