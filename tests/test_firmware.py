from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.firmware import (
    InfoXMLDecryptionError,
    MalformedContainerError,
    decrypt_info_xml,
    fetch_info_file,
    info_xml_url,
    parse_container,
    parse_update_params,
)

if TYPE_CHECKING:
    from requests_mock import Mocker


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


def test_fetch_info_file_splits_header_and_body(requests_mock: Mocker) -> None:
    url = info_xml_url({'category_id': 'cat', 'service_id': 'svc'})
    requests_mock.get(url,
                      content=_info_content((b'eaid:ENC0003', b'daid:HAS0002'), b'cipherbytes'))
    info = fetch_info_file(url)
    assert info.encryption == 'AES'
    assert info.digest_algorithm == 'MD5'
    assert info.body == b'cipherbytes'


def test_decrypt_info_xml_not_implemented(requests_mock: Mocker) -> None:
    url = info_xml_url({'category_id': 'cat', 'service_id': 'svc'})
    requests_mock.get(url, content=_info_content((b'eaid:ENC0003',), b'cipherbytes'))
    with pytest.raises(InfoXMLDecryptionError):
        decrypt_info_xml(fetch_info_file(url))
