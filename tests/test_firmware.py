from __future__ import annotations

from typing import TYPE_CHECKING
import hashlib

from Crypto.Cipher import AES, DES3
import niquests_mock
import pytest

from mdrtool.constants import ACK, DATA_TYPE, LARGE_DATA_MDR
from mdrtool.firmware import (
    Distribution,
    FirmwareContainer,
    FirmwareRecord,
    InfoFile,
    InfoXMLDecryptionError,
    InformationFile,
    MalformedContainerError,
    TandemFotaError,
    decrypt_info_xml,
    fetch_firmware_binary,
    fetch_info_file,
    firmware_distribution,
    format_container,
    info_xml_url,
    localized_description,
    parse_container,
    parse_info_xml,
    parse_update_params,
    read_update_params,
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


_INFO_XML = (
    b'<?xml version="1.0" encoding="UTF-8"?>'
    b'<InformationFile LastUpdate="2025-12-05T07:56:49Z" Version="1.0">'
    b'<ApplyConditions><ApplyCondition><Distributions>'
    b'<Distribution ID="FW" InstallType="binary" MAC="aa" Size="5684240" '
    b'URI="https://info.update.sony.net/HP002/MDRID295400/contents/0008/fw.bin" '
    b'Version="2.5.1"/>'
    b'<Distribution ID="Disclaimer" InstallType="notice" MAC="bb" Size="100" '
    b'URI="https://info.update.sony.net/x/notice.xml" Version="1"/>'
    b'</Distributions><Descriptions DefaultLang="English">'
    b'<Description Lang="English" Title="GB"><![CDATA[Do not insert cables.]]></Description>'
    b'<Description Lang="French" Title="FR"><![CDATA[Ne pas inserer.]]></Description>'
    b'<Description Lang="Brazilian"><![CDATA[Brazilian notice.]]></Description>'
    b'<Description Lang="Chinese(Traditional)" Title="CT"><![CDATA[trad]]></Description>'
    b'</Descriptions></ApplyCondition></ApplyConditions></InformationFile>')


def _encrypt_info(xml: bytes, key: bytes, daid: str = 'HAS0003') -> InfoFile:
    padded = xml + b'\x00' * (-len(xml) % AES.block_size)
    factory = {'HAS0002': hashlib.md5, 'HAS0003': hashlib.sha1}[daid]
    inner = factory(xml, usedforsecurity=False).hexdigest().encode('ascii')
    digest = factory(inner + b'MDRID295400' + b'HP002', usedforsecurity=False).hexdigest()
    header = {'eaid': 'ENC0003', 'daid': daid, 'digest': digest}
    return InfoFile(header, AES.new(key, AES.MODE_ECB).encrypt(padded))


def test_parse_info_xml() -> None:
    info = parse_info_xml(_INFO_XML)
    assert info.version == '1.0'
    assert info.default_language == 'English'
    assert len(info.distributions) == 2
    assert info.descriptions['French'] == 'Ne pas inserer.'


def test_parse_info_xml_rejects_malformed() -> None:
    with pytest.raises(MalformedContainerError):
        parse_info_xml(b'<InformationFile>')


def test_firmware_distribution() -> None:
    distribution = firmware_distribution(parse_info_xml(_INFO_XML))
    assert distribution.id_ == 'FW'
    assert distribution.size == 5684240
    assert distribution.uri.endswith('fw.bin')


def test_firmware_distribution_missing() -> None:
    info = InformationFile('1.0', '', (Distribution('X', 'notice', 'u', 'm', 1, '1'),), {},
                           'English')
    with pytest.raises(MalformedContainerError):
        firmware_distribution(info)


@pytest.mark.parametrize(('locale', 'expected'), [
    ('en_US.UTF-8', 'Do not insert cables.'),
    ('fr_FR.UTF-8', 'Ne pas inserer.'),
    ('zh_TW', 'trad'),
    ('zh_Hant', 'trad'),
    ('zh_CN', 'Do not insert cables.'),
    ('pt_BR.UTF-8', 'Brazilian notice.'),
    ('xx_YY', 'Do not insert cables.'),
])
def test_localized_description(locale: str, expected: str) -> None:
    assert localized_description(parse_info_xml(_INFO_XML), locale) == expected


def test_decrypt_info_xml_roundtrip() -> None:
    key = bytes(range(16))
    info = _encrypt_info(_INFO_XML, key)
    assert decrypt_info_xml(info, {'ENC0003': key}, {
        'category_id': 'HP002',
        'service_id': 'MDRID295400'
    }) == _INFO_XML


def test_decrypt_info_xml_wrong_key_fails_digest() -> None:
    info = _encrypt_info(_INFO_XML, bytes(range(16)))
    with pytest.raises(InfoXMLDecryptionError):
        decrypt_info_xml(info, {'ENC0003': bytes(16)}, {
            'category_id': 'HP002',
            'service_id': 'MDRID295400'
        })


def test_decrypt_info_xml_requires_key() -> None:
    info = _encrypt_info(_INFO_XML, bytes(range(16)))
    with pytest.raises(InfoXMLDecryptionError):
        decrypt_info_xml(info, {}, {'category_id': 'HP002', 'service_id': 'MDRID295400'})


def test_decrypt_info_xml_plaintext() -> None:
    info = InfoFile({'eaid': 'ENC0001'}, b'<xml/>')
    assert decrypt_info_xml(info, {}, {'category_id': 'c', 'service_id': 's'}) == b'<xml/>'


def test_decrypt_info_xml_3des_roundtrip() -> None:
    key = bytes(range(24))
    padded = _INFO_XML + b'\x00' * (-len(_INFO_XML) % DES3.block_size)
    inner = hashlib.sha1(_INFO_XML, usedforsecurity=False).hexdigest().encode('ascii')
    digest = hashlib.sha1(inner + b'MDRID295400' + b'HP002', usedforsecurity=False).hexdigest()
    info = InfoFile({
        'eaid': 'ENC0002',
        'daid': 'HAS0003',
        'digest': digest
    },
                    DES3.new(key, DES3.MODE_ECB).encrypt(padded))
    assert decrypt_info_xml(info, {'ENC0002': key}, {
        'category_id': 'HP002',
        'service_id': 'MDRID295400'
    }) == _INFO_XML


def test_decrypt_info_xml_unsupported_encryption() -> None:
    info = InfoFile({'eaid': 'ENC9999'}, b'body')
    with pytest.raises(InfoXMLDecryptionError, match='Unsupported'):
        decrypt_info_xml(info, {}, {'category_id': 'c', 'service_id': 's'})


@pytest.mark.asyncio
async def test_fetch_firmware_binary() -> None:
    url = 'https://info.update.sony.net/HP002/MDRID295400/contents/fw.bin'
    with niquests_mock.mock() as mock:
        mock.get(url).respond(content=b'\x00\x01firmware')
        assert await fetch_firmware_binary(url) == b'\x00\x01firmware'


def test_parse_container_skips_trailing_padding() -> None:
    data = (bytes(range(32)) + b'\xff' * (0x100 - 32) + bytes(
        (0x13, 0x00, 0x02, 0x00)) + b'hi' + b'\xff' * 4)
    container = parse_container(data)
    assert len(container.records) == 1
    assert container.records[0].value == b'hi'
    assert container.payload_offset == len(data)
    assert container.payload_size == 0


def test_format_container_describes_all_record_types() -> None:
    segments = (2).to_bytes(4, 'little') + b''.join(
        w.to_bytes(4, 'little') for w in (0x10, 0x20, 0x30, 0x40, 0x50, 0x60))
    digests = (2).to_bytes(4, 'little') + b'\xaa\xbb'
    records = (
        FirmwareRecord(0x100, 0x13, b'label\x00'),
        FirmwareRecord(0x110, 0x12, segments),
        FirmwareRecord(0x120, 0x14, digests),
        FirmwareRecord(0x130, 0x99, b'\x01\x02\x03'),
        FirmwareRecord(0x140, 0x12, b'\x00'),
        FirmwareRecord(0x150, 0x99, bytes(range(20))),
    )
    out = format_container(FirmwareContainer(bytes(range(32)), records, 0x170, 0x180))
    assert "label 'label'" in out
    assert 'segment table: 2 rows' in out
    assert 'per-segment digests: 2 x 1 bytes' in out
    assert 'value 01 02 03' in out
    assert ' ...' in out


@pytest.mark.asyncio
async def test_read_update_params(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    reply = b'\x37\x10' + bytes((3,)) + b'cat' + bytes((3,)) + b'svc'
    link, _ = make_link([_ack(), _data_frame(reply, 0)])
    assert await read_update_params(link) == {'category_id': 'cat', 'service_id': 'svc'}


@pytest.mark.asyncio
async def test_tandem_fota_no_start_reply(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    link, _ = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        _ack(),
        _data_frame(b'\x39\x11\x01\x00', 1),
        _ack(),
        _data_frame(b'\x39\x12\x99\x00', 0),
    ])
    with pytest.raises(TandemFotaError, match='No START_TRANSFER'):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='2.5.1',
                                 file_name='fw.bin',
                                 mac_type='none')


@pytest.mark.asyncio
async def test_tandem_fota_start_error_result(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    link, _ = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        _ack(),
        _data_frame(b'\x39\x11\x01\x00', 1),
        _ack(),
        _data_frame(b'\x39\x12\x03\x02', 0),
    ])
    with pytest.raises(TandemFotaError):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='2.5.1',
                                 file_name='fw.bin',
                                 mac_type='sha1')


@pytest.mark.asyncio
async def test_tandem_fota_file_present_execute_rejected(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    link, transport = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        _ack(),
        _data_frame(b'\x39\x11\x01\x00', 1),
        _ack(),
        _data_frame(b'\x39\x12\x03\x04', 0),
        _ack(),
        _data_frame(b'\x39\x11\x04\x00', 1),
        _ack(),
        _data_frame(b'\x39\x13\x06\x01', 0),
    ])
    with pytest.raises(TandemFotaError, match='EXECUTE'):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='2.5.1',
                                 file_name='fw.bin',
                                 mac_type='md5')
    assert not any(decode(f)[0] == LARGE_DATA_MDR for f in transport.sent)


@pytest.mark.asyncio
async def test_tandem_fota_rejects_empty_string(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    link, _ = make_link([])
    with pytest.raises(TandemFotaError, match='1 to 128'):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='',
                                 file_name='fw.bin',
                                 mac_type='none')


@pytest.mark.asyncio
async def test_tandem_fota_require_result_wrong_command(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    link, _ = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        _ack(),
        _data_frame(b'\x39\x11\x99\x00', 1),
    ])
    with pytest.raises(TandemFotaError, match='Unexpected reply'):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='2.5.1',
                                 file_name='fw.bin',
                                 mac_type='none')


@pytest.mark.asyncio
async def test_tandem_fota_zero_max_packet(
        make_link: Callable[[list[bytes]], tuple[Link, ScriptedTransport]]) -> None:
    start = b'\x39\x12\x03\x00' + (0).to_bytes(4, 'big') + (0).to_bytes(4, 'big')
    link, _ = make_link([
        _ack(),
        _data_frame(b'\x33\x10\x01', 0),
        _ack(),
        _data_frame(b'\x39\x11\x01\x00', 1),
        _ack(),
        _data_frame(start, 0),
    ])
    with pytest.raises(TandemFotaError, match='zero maximum packet'):
        await tandem_fota_update(link,
                                 b'ABCDEFG',
                                 fw_version='2.5.1',
                                 file_name='fw.bin',
                                 mac_type='none')


@pytest.mark.asyncio
async def test_fetch_info_file_ignores_lines_without_colon() -> None:
    url = info_xml_url({'category_id': 'cat', 'service_id': 'svc'})
    with niquests_mock.mock() as mock:
        mock.get(url).respond(content=b'eaid:ENC0003\r\nnocolon\r\n\r\nbody')
        info = await fetch_info_file(url)
    assert info.encryption == 'AES'
    assert info.body == b'body'
