from __future__ import annotations

from typing import TYPE_CHECKING
import hashlib
import json
import logging

from Crypto.Cipher import AES
from bleak.exc import BleakError
import niquests_mock
import pytest

from mdrtool.constants import ACK, DATA_TYPE
from mdrtool.main import main
from mdrtool.protocol import encode

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from click.testing import CliRunner
    from pytest_mock import MockerFixture

    from .conftest import ScriptedTransport


def _mock_backend(mocker: MockerFixture, transport: ScriptedTransport) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 2))
    backend.discover_service_channel = mocker.AsyncMock(return_value=3)
    backend.connect = mocker.AsyncMock(return_value=transport)
    backend.protocols = frozenset({'rfcomm'})
    mocker.patch('mdrtool.main.default_backend', return_value=backend)


def test_help(runner: CliRunner) -> None:
    result = runner.invoke(main, ['--help'])
    assert result.exit_code == 0
    assert 'Sony MDR' in result.output


def test_backends(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.main.available_backends', return_value=('rfcomm',))
    result = runner.invoke(main, ['backends'])
    assert result.exit_code == 0
    assert 'rfcomm (rfcomm)' in result.output


def test_connect_service_requires_rfcomm(runner: CliRunner, mocker: MockerFixture,
                                         tmp_path: Path) -> None:
    backend = mocker.Mock()
    backend.name = 'bleak'
    backend.protocols = frozenset({'gatt'})
    backend.connected_addresses = mocker.AsyncMock(return_value=('AA:BB:CC:DD:EE:FF',))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    path = tmp_path / 'fw.bin'
    path.write_bytes(_container())
    result = runner.invoke(main, ['firmware', 'update', str(path), '--force', '--method', 'mtk'])
    assert result.exit_code == 1
    assert 'cannot open RFCOMM services' in result.stderr
    backend.connected_addresses.assert_not_awaited()


def test_connect_service_autodetects_address(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    backend = mocker.Mock()
    backend.connected_addresses = mocker.AsyncMock(return_value=('AA:BB:CC:DD:EE:FF',))
    backend.discover_service_channel = mocker.AsyncMock(return_value=3)
    backend.connect = mocker.AsyncMock(return_value=make_transport([]))
    backend.protocols = frozenset({'rfcomm'})
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    mocker.patch('mdrtool.main.race_fota_update', new=mocker.AsyncMock())
    path = tmp_path / 'fw.bin'
    path.write_bytes(_container())
    result = runner.invoke(main, ['firmware', 'update', str(path), '--force', '--method', 'mtk'])
    assert result.exit_code == 0
    assert backend.discover_service_channel.await_args.args[0] == 'AA:BB:CC:DD:EE:FF'
    backend.connect.assert_awaited_once_with('AA:BB:CC:DD:EE:FF', 3)


def test_bleak_error_is_click_error(runner: CliRunner, mocker: MockerFixture) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(0, 2))
    backend.connect = mocker.AsyncMock(side_effect=BleakError('gone'))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['battery', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 1
    assert 'gone' in result.stderr


def test_dry_run_does_not_autodetect(runner: CliRunner, mocker: MockerFixture) -> None:
    backend = mocker.Mock()
    backend.connected_addresses = mocker.AsyncMock()
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    assert runner.invoke(main, ['battery', '-n']).exit_code == 0
    backend.connected_addresses.assert_not_awaited()


def test_backends_lists_sorted_protocols(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.main.available_backends', return_value=('dual',))
    mocker.patch('mdrtool.main.get_backend',
                 return_value=mocker.Mock(protocols=frozenset({'rfcomm', 'gatt'})))
    result = runner.invoke(main, ['backends'])
    assert result.exit_code == 0
    assert 'dual (gatt, rfcomm)' in result.output


@pytest.mark.parametrize(('address', 'exit_code'), [('5F0A3C1E-2B4D-4E6F-8A9B-0C1D2E3F4A5B', 0),
                                                    ('not-an-address', 2)])
def test_address_accepts_device_uuid(runner: CliRunner, address: str, exit_code: int) -> None:
    result = runner.invoke(main, ['battery', '-a', address, '-n'])
    assert result.exit_code == exit_code


def test_backends_none_available(runner: CliRunner, mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.main.available_backends', return_value=())
    result = runner.invoke(main, ['backends'])
    assert result.exit_code == 0
    assert 'No Bluetooth backend is available.' in result.output


def test_autodetect_single_device(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport(
        [encode(ACK, 1, b''),
         encode(DATA_TYPE[1], 0, b'\x01\x00\x03\x00\x20\x02\x00\x00'), b''])
    backend = mocker.Mock()
    backend.connected_addresses = mocker.AsyncMock(return_value=('AA:BB:CC:DD:EE:FF',))
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 2))
    backend.connect = mocker.AsyncMock(return_value=transport)
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['info'])
    assert result.exit_code == 0
    backend.connected_addresses.assert_awaited_once_with()
    backend.connect.assert_awaited_once_with('AA:BB:CC:DD:EE:FF', 3)


def test_autodetect_no_device(runner: CliRunner, mocker: MockerFixture) -> None:
    backend = mocker.Mock()
    backend.connected_addresses = mocker.AsyncMock(return_value=())
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['info'])
    assert result.exit_code == 2
    assert 'No compatible device' in result.output


def test_autodetect_multiple_devices(runner: CliRunner, mocker: MockerFixture) -> None:
    backend = mocker.Mock()
    backend.connected_addresses = mocker.AsyncMock(return_value=('AA:BB:CC:DD:EE:FF',
                                                                 '11:22:33:44:55:66'))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['info'])
    assert result.exit_code == 2
    assert 'Multiple compatible devices' in result.output


@pytest.mark.parametrize('args', [
    ['-d', 'codec', '-n'],
    ['codec', '-n', '-d'],
    ['eq', 'preset', 'rock', '-d', '-n'],
    ['eq', '-d', 'preset', 'rock', '-n'],
    ['backends', '-d'],
])
def test_debug_flag_accepted_anywhere(runner: CliRunner, args: list[str]) -> None:
    assert runner.invoke(main, args).exit_code == 0


def test_debug_flag_sets_debug_level(runner: CliRunner) -> None:
    runner.invoke(main, ['codec', '-n'])
    assert logging.getLogger('mdrtool').getEffectiveLevel() == logging.INFO
    runner.invoke(main, ['codec', '-n', '-d'])
    assert logging.getLogger('mdrtool').getEffectiveLevel() == logging.DEBUG


@pytest.mark.parametrize(('args', 'fragment'), [
    (['info', '-n'], '00 00'),
    (['eq', 'preset', 'rock', '-n'], '58 00 01 00'),
    (['eq', 'clear-bass', '3', '--bands', '0 0 0', '--index', '1', '-n'], '58 00 a0 03 05 08 05'),
    (['eq', 'bands', '1', '0', '-1', '-n'], '58 00 a0 03 06 05 04'),
    (['eq', 'ebb', '-5', '-n'], '58 01 fb'),
    (['eq', 'get', '-n'], '50 00 01'),
    (['ncasm', 'nc', '-n'], '68 17 01 01 00 00 00'),
    (['ncasm', 'ambient', '--level', '10', '-n'], '68 17 01 01 01 00 0a'),
    (['ncasm', 'get', '-n'], '66 17'),
    (['ncasm', 'caps', '-n'], '60 17'),
    (['codec', '-n'], '12 02'),
    (['codec', '--v1', '-n'], '18 00'),
    (['battery', 'lr', '-n'], '22 01'),
    (['battery', 'case', '--threshold', '-n'], '22 0a'),
    (['dsee-indicator', '-n'], '12 03'),
    (['power-off', '-n'], '24 03 01'),
    (['device-info', 'model', '-n'], '04 01'),
    (['device-info', 'functions', '-n'], '06 00'),
    (['asc', 'start', '-n'], '74 00 00'),
    (['reset', '--factory', '-n'], 'f8 09 01'),
    (['speak-to-chat', 'off', '-n'], 'f8 0c 01 01'),
    (['speak-to-chat', 'detail', '-n'], 'fc 0c 00 00'),
    (['auto-power-off', '30min', '-n'], '28 04 01 01'),
    (['auto-power-off', 'get', '-n'], '26 04'),
    (['voice-guidance', 'set', 'on', '-n'], '48 02 00'),
    (['voice-guidance', 'volume', '1', '-n'], '48 20 01 00'),
    (['voice-guidance', 'language', 'japanese', '-n'], '48 02 00 0b'),
    (['nc-amb-button', 'set', 'ambient_sound_control', '-n'], 'f8 03 01 00'),
    (['nc-amb-button', 'get', '-n'], 'f6 03'),
    (['nc-amb-button', 'functions', '-n'], 'fa 03'),
    (['nc-amb-button', 'cycle', 'nc', 'ambient', 'off', '-n'], 'fc 03 01 00 01 00 01'),
    (['multipoint', 'pairing', 'on', '-n'], '34 00 01 00'),
    (['multipoint', 'handover', 'on', '-n'], '38 03 00'),
    (['multipoint', 'switch', 'AA:BB:CC:DD:EE:FF', '-n'], '3c 01'),
    (['multipoint', 'connect', 'AA:BB:CC:DD:EE:FF', '-n'], '3c 00 01'),
    (['multipoint', 'list', '-n'], '36 00'),
    (['multipoint', 'caps', '-n'], '30 00'),
    (['dsee', 'auto', '-n'], 'e8 01 01'),
    (['dsee', 'get', '-n'], 'e6 01'),
    (['safe-listening', 'on', '-n'], '58 00 00 01'),
    (['raw', '1', 'f6', '0c', '-n'], 'f6 0c'),
])
def test_dry_run(runner: CliRunner, args: list[str], fragment: str) -> None:
    result = runner.invoke(main, args)
    assert result.exit_code == 0
    assert fragment in result.output


def test_firmware_header(runner: CliRunner, tmp_path: Path) -> None:
    path = tmp_path / 'fw.bin'
    path.write_bytes(
        bytes(range(32)) + b'\xff' * (0x100 - 32) + bytes((0x13, 0, 3, 0)) + b'hi\x00' +
        b'\x00\x01\x00\x00body')
    result = runner.invoke(main, ['firmware', 'header', str(path)])
    assert result.exit_code == 0
    assert "label 'hi'" in result.output


def test_firmware_update_requires_force(runner: CliRunner, tmp_path: Path) -> None:
    path = tmp_path / 'fw.bin'
    path.write_bytes(bytes(range(32)) + b'\xff' * (0x100 - 32) + b'\x00\x01\x00\x00body')
    result = runner.invoke(main, ['firmware', 'update', str(path), '--fw-version', '2.5.1'])
    assert result.exit_code == 2


def test_firmware_update_dry_run(runner: CliRunner, tmp_path: Path) -> None:
    path = tmp_path / 'fw.bin'
    path.write_bytes(bytes(range(32)) + b'\xff' * (0x100 - 32) + b'\x00\x01\x00\x00body')
    result = runner.invoke(
        main, ['firmware', 'update',
               str(path), '--force', '--fw-version', '2.5.1', '-n'])
    assert result.exit_code == 0
    assert 'Would resolve firmware' in result.output


def test_firmware_fetch_info_with_ids(runner: CliRunner) -> None:
    with niquests_mock.mock() as mock:
        mock.get('https://info.update.sony.net/cat/svc/info/info.xml').respond(
            content=b'eaid:ENC0003' + b'\r\n\r\n' + b'cipherbytes')
        result = runner.invoke(
            main, ['firmware', 'fetch-info', '--category-id', 'cat', '--service-id', 'svc'])
    assert result.exit_code == 0
    assert 'encryption: AES' in result.output


_FW_INFO_XML = (b'<?xml version="1.0"?><InformationFile Version="1.0"><ApplyConditions>'
                b'<ApplyCondition><Distributions>'
                b'<Distribution ID="FW" InstallType="binary" MAC="aa" Size="42" '
                b'URI="https://info.update.sony.net/HP002/MDRID295400/contents/fw.bin" '
                b'Version="2.5.1"/>'
                b'</Distributions></ApplyCondition></ApplyConditions></InformationFile>')
_INFO_URL = 'https://info.update.sony.net/HP002/MDRID295400/info/info.xml'


def _encrypted_info_body(xml: bytes, key: bytes) -> bytes:
    inner = hashlib.sha1(xml, usedforsecurity=False).hexdigest().encode('ascii')
    digest = hashlib.sha1(inner + b'MDRID295400' + b'HP002', usedforsecurity=False).hexdigest()
    padded = xml + b'\x00' * (-len(xml) % AES.block_size)
    return (f'eaid:ENC0003\r\ndaid:HAS0003\r\ndigest:{digest}'.encode() + b'\r\n\r\n' +
            AES.new(key, AES.MODE_ECB).encrypt(padded))


def test_firmware_fetch_info_decrypt(runner: CliRunner) -> None:
    key = bytes(range(16))
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=_encrypted_info_body(_FW_INFO_XML, key))
        result = runner.invoke(main, [
            'firmware', 'fetch-info', '--category-id', 'HP002', '--service-id', 'MDRID295400',
            '--decrypt', '--aes-key',
            key.hex()
        ])
    assert result.exit_code == 0
    assert 'firmware 2.5.1' in result.output
    assert 'contents/fw.bin' in result.output


def test_firmware_fetch_info_show_xml(runner: CliRunner) -> None:
    key = bytes(range(16))
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=_encrypted_info_body(_FW_INFO_XML, key))
        result = runner.invoke(main, [
            'firmware', 'fetch-info', '--category-id', 'HP002', '--service-id', 'MDRID295400',
            '--show-xml', '--aes-key',
            key.hex()
        ])
    assert result.exit_code == 0
    assert _FW_INFO_XML.decode() in result.output
    assert 'firmware 2.5.1:' not in result.output


def test_firmware_fetch_info_decrypt_ids_and_key_from_config(
        runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    key = bytes(range(16))
    config = tmp_path / 'config.toml'
    config.write_text(
        f'aes-key = "{key.hex()}"\ncategory-id = "HP002"\nservice-id = "MDRID295400"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=_encrypted_info_body(_FW_INFO_XML, key))
        result = runner.invoke(main, ['firmware', 'fetch-info', '--decrypt'])
    assert result.exit_code == 0
    assert 'contents/fw.bin' in result.output


def test_firmware_fetch_info_decrypt_without_key(runner: CliRunner, tmp_path: Path,
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    with niquests_mock.mock() as mock:
        mock.get('https://info.update.sony.net/HP002/MDRID295400/info/info.xml').respond(
            content=b'eaid:ENC0003\r\n\r\ncipher')
        result = runner.invoke(main, [
            'firmware', 'fetch-info', '--category-id', 'HP002', '--service-id', 'MDRID295400',
            '--decrypt'
        ])
    assert result.exit_code != 0
    assert 'key is required' in result.output


def test_firmware_fetch_info_decrypt_without_des3_key(runner: CliRunner, tmp_path: Path,
                                                      monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    with niquests_mock.mock() as mock:
        mock.get('https://info.update.sony.net/HP002/MDRID295400/info/info.xml').respond(
            content=b'eaid:ENC0002\r\n\r\ncipher')
        result = runner.invoke(main, [
            'firmware', 'fetch-info', '--category-id', 'HP002', '--service-id', 'MDRID295400',
            '--decrypt'
        ])
    assert result.exit_code != 0
    assert '--des3-key' in result.output


def test_firmware_fetch_info_dry_run_with_ids(runner: CliRunner) -> None:
    result = runner.invoke(
        main,
        ['firmware', 'fetch-info', '--category-id', 'HP002', '--service-id', 'MDRID295400', '-n'])
    assert result.exit_code == 0
    assert 'info.xml URL' in result.output


def test_firmware_fetch_info_dry_run_reads_frame(runner: CliRunner, tmp_path: Path,
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    result = runner.invoke(main, ['firmware', 'fetch-info', '-a', 'AA:BB:CC:DD:EE:FF', '-n'])
    assert result.exit_code == 0
    assert 'table 1: 36 10' in result.output


def test_codec_connected(runner: CliRunner, mocker: MockerFixture,
                         make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, b'\x13\x02\x02'), b''])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['codec', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'codec AAC' in result.output


def test_setting_connected(runner: CliRunner, mocker: MockerFixture,
                           make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b''), b''])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['ncasm', 'nc', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0


def test_firmware_tandem_connected(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    start = b'\x39\x12\x03\x00' + (4096).to_bytes(4, 'big') + (0).to_bytes(4, 'big')
    execute = b'\x39\x13\x06\x00' + (30).to_bytes(2, 'big')
    transport = make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x33\x10\x01'),
        encode(ACK, 0, b''),
        encode(DATA_TYPE[1], 1, b'\x39\x11\x01\x00'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, start),
        encode(ACK, 0, b''),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x39\x11\x04\x00'),
        encode(ACK, 0, b''),
        encode(DATA_TYPE[1], 0, execute),
    ])
    _mock_backend(mocker, transport)
    path = tmp_path / 'fw.bin'
    path.write_bytes(bytes(range(32)) + b'\xff' * (0x100 - 32) + b'\x00\x01\x00\x00ABCDEFG')
    result = runner.invoke(main, [
        'firmware', 'update',
        str(path), '-a', 'AA:BB:CC:DD:EE:FF', '--force', '--fw-version', '2.5.1', '--mac-type',
        'none'
    ])
    assert result.exit_code == 0
    assert 'Transfer complete' in result.output


def test_firmware_update_tandem_requires_version(runner: CliRunner, tmp_path: Path) -> None:
    path = tmp_path / 'fw.bin'
    path.write_bytes(bytes(range(32)) + b'\xff' * (0x100 - 32) + b'\x00\x01\x00\x00body')
    result = runner.invoke(main,
                           ['firmware', 'update',
                            str(path), '-a', 'AA:BB:CC:DD:EE:FF', '--force'])
    assert result.exit_code == 2


def _tandem_script() -> list[bytes]:
    start = b'\x39\x12\x03\x00' + (4096).to_bytes(4, 'big') + (0).to_bytes(4, 'big')
    execute = b'\x39\x13\x06\x00' + (30).to_bytes(2, 'big')
    return [
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x33\x10\x01'),
        encode(ACK, 0, b''),
        encode(DATA_TYPE[1], 1, b'\x39\x11\x01\x00'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, start),
        encode(ACK, 0, b''),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x39\x11\x04\x00'),
        encode(ACK, 0, b''),
        encode(DATA_TYPE[1], 0, execute),
    ]


def test_firmware_update_auto_fetch(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    key = bytes(range(16))
    container = bytes(range(32)) + b'\xff' * (0x100 - 32) + b'\x00\x01\x00\x00ABCDEFG'
    fw_url = 'https://info.update.sony.net/HP002/MDRID295400/contents/fw.bin'
    xml = ('<?xml version="1.0"?><InformationFile Version="1.0"><ApplyConditions><ApplyCondition>'
           '<Distributions><Distribution ID="FW" InstallType="binary" MAC="aa" Size="'
           f'{len(container)}" URI="{fw_url}" Version="2.5.1"/></Distributions>'
           '</ApplyCondition></ApplyConditions></InformationFile>').encode()
    config = tmp_path / 'config.toml'
    config.write_text(
        f'aes-key = "{key.hex()}"\ncategory-id = "HP002"\nservice-id = "MDRID295400"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    _mock_backend(mocker, make_transport(_tandem_script()))
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=_encrypted_info_body(xml, key))
        mock.get(fw_url).respond(content=container)
        result = runner.invoke(
            main,
            ['firmware', 'update', '-a', 'AA:BB:CC:DD:EE:FF', '--force', '--mac-type', 'none'])
    assert result.exit_code == 0
    assert 'Transfer complete' in result.output


def _params_reply() -> bytes:
    return bytes((0x37, 0x10, 5)) + b'HP002' + bytes((11,)) + b'MDRID295400'


def _params_script() -> list[bytes]:
    return [encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, _params_reply()), b'']


def _container() -> bytes:
    return bytes(range(32)) + b'\xff' * (0x100 - 32) + b'\x00\x01\x00\x00ABCDEFG'


def test_int_type_invalid(runner: CliRunner) -> None:
    result = runner.invoke(main, ['asc', 'start', '-n', '--inquired-type', 'oops'])
    assert result.exit_code == 2
    assert 'not a valid integer' in result.output


def test_address_invalid(runner: CliRunner) -> None:
    result = runner.invoke(main, ['codec', '-a', 'nothex', '-n'])
    assert result.exit_code == 2
    assert 'Not a Bluetooth address' in result.output


def test_int_list_invalid(runner: CliRunner) -> None:
    result = runner.invoke(main, ['eq', 'clear-bass', '3', '--bands', 'a,b,c', '-n'])
    assert result.exit_code == 2
    assert 'Expected a list of integers' in result.output


@pytest.mark.parametrize(('value', 'exit_code', 'fragment'), [
    ('0x10', 0, '68 17 01 01'),
    ('bogus', 2, 'Expected one of'),
])
def test_byte_or_name_numeric_and_invalid(runner: CliRunner, value: str, exit_code: int,
                                          fragment: str) -> None:
    result = runner.invoke(main, ['ncasm', 'nc', '--nc-value', value, '-n'])
    assert result.exit_code == exit_code
    assert fragment in result.output


def test_select_backend_unknown(runner: CliRunner) -> None:
    result = runner.invoke(main, ['codec', '-a', 'AA:BB:CC:DD:EE:FF', '--backend', 'bogus'])
    assert result.exit_code == 1
    assert 'bogus' in result.stderr


def test_connect_discover_no_channel(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=None)
    backend.connect = mocker.AsyncMock(return_value=make_transport([]))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['codec', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 1
    assert 'No MDR service' in result.stderr


def test_connect_channel_skips_discovery(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, b'\x13\x02\x02'), b''])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['codec', '-a', 'AA:BB:CC:DD:EE:FF', '--channel', '3'])
    assert result.exit_code == 0
    assert 'codec AAC' in result.output


def test_v1_downgrade_and_query_timeout(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 1))
    backend.connect = mocker.AsyncMock(return_value=make_transport([encode(ACK, 1, b''), b'']))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['codec', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 1
    assert 'v1 service' in result.stderr


def test_build_echo_received_frames(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport(
        [encode(ACK, 1, b''),
         encode(DATA_TYPE[1], 0, b'\x69\x17\x01\x01\x00\x00\x00'), b''])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['ncasm', 'nc', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'table 1:' in result.output


def test_run_async_wraps_error(runner: CliRunner, mocker: MockerFixture) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 2))
    backend.connect = mocker.AsyncMock(side_effect=TimeoutError('boom'))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['codec', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 1
    assert 'boom' in result.stderr


def test_resolve_key_invalid(runner: CliRunner) -> None:
    result = runner.invoke(main, [
        'firmware', 'fetch-info', '--category-id', 'x', '--service-id', 'y', '--decrypt',
        '--aes-key', 'zz'
    ])
    assert result.exit_code == 1


def test_info_connected(runner: CliRunner, mocker: MockerFixture,
                        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport(
        [encode(ACK, 1, b''),
         encode(DATA_TYPE[1], 0, b'\x01\x00\x01\x02\x03\x04\x01\x00'), b''])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['info', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'v2 protocol' in result.output


def test_reset_requires_yes(runner: CliRunner) -> None:
    result = runner.invoke(main, ['reset', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 2
    assert 'reset needs --yes' in result.stderr


def test_clear_bass_dry_run_needs_bands(runner: CliRunner) -> None:
    result = runner.invoke(main, ['eq', 'clear-bass', '3', '-n'])
    assert result.exit_code == 2
    assert 'needs both --bands and --index' in result.stderr


def test_clear_bass_connected(runner: CliRunner, mocker: MockerFixture,
                              make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x51\x00\x00\x0b'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x57\x00\x00\x05\x05\x05\x05\x05\x05'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x5b\x00\x01\x10\x00\x01'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x59\x00\x01'),
        b'',
    ])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['eq', 'clear-bass', '3', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'table 1:' in result.output


def test_clear_bass_connected_v1(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 1))
    backend.connect = mocker.AsyncMock(return_value=make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x51\x01\x00\x0b'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x57\x01\x00\x05\x05\x05\x05\x05\x05'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x5b\x01\x01\x10\x00\x01'),
        encode(ACK, 1, b''),
        b'',
    ]))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['eq', 'clear-bass', '3', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0


def test_eq_preset_ult_connected(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x57\x00\x00\x02\x06\x0a\x0a\x0a\x0a\x0a\x0a'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x59\x03\x01\x00\x06\x0a\x0a\x0a\x0a\x0a\x0a'),
        b'',
    ])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['eq', 'preset', 'rock', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert any(b'\x58\x03\x01\x00\x00' in frame for frame in transport.sent)


def test_eq_preset_plain_connected(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x57\x00\x00\x06\x05\x05\x05\x05\x05\x05'),
        encode(ACK, 1, b''),
        b'',
    ])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['eq', 'preset', 'rock', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert any(b'\x58\x00\x01\x00' in frame for frame in transport.sent)


def test_eq_preset_inquired_type_connected(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b''), b''])
    _mock_backend(mocker, transport)
    result = runner.invoke(
        main, ['eq', 'preset', 'rock', '--inquired-type', '3', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert any(b'\x58\x03\x01\x00\x00' in frame for frame in transport.sent)


def test_eq_bands_connected(runner: CliRunner, mocker: MockerFixture,
                            make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x57\x00\x00\x06\x05\x05\x05\x05\x05\x05'),
        encode(ACK, 1, b''),
        b'',
    ])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['eq', 'bands', '1', '0', '-1', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0


def test_clear_bass_ult_connected(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x51\x00\x00\x0b'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x57\x00\xa0\x02\x06\x05\x05\x05\x05\x05\x05'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 0, b'\x5b\x00\x01\x10\x00\x01'),
        encode(ACK, 1, b''),
        encode(DATA_TYPE[1], 1, b'\x59\x03\xa0\x02\x06\x08\x05\x05\x05\x05\x05'),
        b'',
    ])
    _mock_backend(mocker, transport)
    result = runner.invoke(main, ['eq', 'clear-bass', '3', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert any(b'\x58\x03' in frame for frame in transport.sent)


def test_firmware_params_dry_run(runner: CliRunner) -> None:
    result = runner.invoke(main, ['firmware', 'params', '-n'])
    assert result.exit_code == 0
    assert 'table 1: 36 10' in result.output


def test_backup_connected(runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
                          make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b''), encode(DATA_TYPE[1], 0, b'\xf7\x0c\x00')])
    _mock_backend(mocker, transport)
    out = tmp_path / 'backup.json'
    result = runner.invoke(main, ['backup', str(out), '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'Saved speak-to-chat' in result.output
    assert 'skipped' in result.stderr
    assert json.loads(out.read_text())['speak-to-chat']['ret'] == 'f70c00'


def test_restore_connected(runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
                           make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b'')])
    _mock_backend(mocker, transport)
    saved = tmp_path / 'backup.json'
    saved.write_text(json.dumps({'nc-amb-button': {'table': 1, 'ret': 'f70300'}}))
    result = runner.invoke(main, ['restore', str(saved), '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'nc-amb-button: restored.' in result.output


def test_restore_toggle(runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
                        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([encode(ACK, 1, b'')])
    _mock_backend(mocker, transport)
    saved = tmp_path / 'backup.json'
    saved.write_text(json.dumps({'dsee': {'table': 1, 'ret': 'e70100'}}))
    result = runner.invoke(main, ['restore', str(saved), '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'dsee: restored.' in result.output
    assert any(b'\xe8\x01\x00' in frame for frame in transport.sent)


def test_connect_oserror_reports_cleanly(runner: CliRunner, mocker: MockerFixture) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 2))
    backend.connect = mocker.AsyncMock(side_effect=OSError(16, 'Device or resource busy'))
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    result = runner.invoke(main, ['info', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 1
    assert 'busy' in result.stderr


def test_firmware_header_malformed(runner: CliRunner, tmp_path: Path) -> None:
    path = tmp_path / 'bad.bin'
    path.write_bytes(b'short')
    result = runner.invoke(main, ['firmware', 'header', str(path)])
    assert result.exit_code == 1


def test_firmware_params_connected(
        runner: CliRunner, mocker: MockerFixture,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    _mock_backend(mocker, make_transport(_params_script()))
    result = runner.invoke(main, ['firmware', 'params', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'category_id (seg1): HP002' in result.output
    assert 'info.xml URL' in result.output


def test_firmware_fetch_info_auto_connect(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    _mock_backend(mocker, make_transport(_params_script()))
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=b'eaid:ENC0003\r\n\r\ncipher')
        result = runner.invoke(main, ['firmware', 'fetch-info', '-a', 'AA:BB:CC:DD:EE:FF'])
    assert result.exit_code == 0
    assert 'info.xml URL' in result.output
    assert 'encryption: AES' in result.output


def test_firmware_fetch_info_decrypt_notice(runner: CliRunner,
                                            monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ('LC_ALL', 'LC_MESSAGES', 'LANG'):
        monkeypatch.delenv(name, raising=False)
    key = bytes(range(16))
    xml = (b'<?xml version="1.0"?><InformationFile Version="1.0"><ApplyConditions><ApplyCondition>'
           b'<Distributions><Distribution ID="FW" InstallType="binary" MAC="aa" Size="42" '
           b'URI="https://info.update.sony.net/HP002/MDRID295400/contents/fw.bin" Version="2.5.1"/>'
           b'</Distributions><Descriptions DefaultLang="English">'
           b'<Description Lang="English">Update notice here.</Description></Descriptions>'
           b'</ApplyCondition></ApplyConditions></InformationFile>')
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=_encrypted_info_body(xml, key))
        result = runner.invoke(main, [
            'firmware', 'fetch-info', '--category-id', 'HP002', '--service-id', 'MDRID295400',
            '--decrypt', '--aes-key',
            key.hex()
        ])
    assert result.exit_code == 0
    assert 'Update notice here.' in result.output


def test_firmware_update_auto_requires_key(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    _mock_backend(mocker, make_transport(_params_script()))
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=b'eaid:ENC0003\r\n\r\ncipher')
        result = runner.invoke(main, ['firmware', 'update', '-a', 'AA:BB:CC:DD:EE:FF', '--force'])
    assert result.exit_code == 1
    assert 'key is required to decrypt this AES info.xml body' in result.stderr
    assert '--aes-key' in result.stderr


def test_firmware_update_csr_auto_fetch(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    for name in ('LC_ALL', 'LC_MESSAGES', 'LANG'):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    key = bytes(range(16))
    container = _container()
    fw_url = 'https://info.update.sony.net/HP002/MDRID295400/contents/fw.bin'
    xml = ('<?xml version="1.0"?><InformationFile Version="1.0"><ApplyConditions><ApplyCondition>'
           '<Distributions><Distribution ID="FW" InstallType="binary" MAC="aa" Size="'
           f'{len(container)}" URI="{fw_url}" Version="2.5.1"/></Distributions>'
           '<Descriptions DefaultLang="English"><Description Lang="English">Notice.</Description>'
           '</Descriptions></ApplyCondition></ApplyConditions></InformationFile>').encode()
    _mock_backend(mocker, make_transport(_params_script()))
    gaia = mocker.patch('mdrtool.main.gaia_vm_upgrade', new=mocker.AsyncMock())
    with niquests_mock.mock() as mock:
        mock.get(_INFO_URL).respond(content=_encrypted_info_body(xml, key))
        mock.get(fw_url).respond(content=container)
        result = runner.invoke(main, [
            'firmware', 'update', '-a', 'AA:BB:CC:DD:EE:FF', '--force', '--method', 'csr',
            '--aes-key',
            key.hex()
        ])
    assert result.exit_code == 0
    assert 'Notice.' in result.output
    assert 'Transfer complete.' in result.output
    gaia.assert_awaited_once()


def test_firmware_update_mtk_local(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    _mock_backend(mocker, make_transport([]))
    race = mocker.patch('mdrtool.main.race_fota_update', new=mocker.AsyncMock())
    path = tmp_path / 'fw.bin'
    path.write_bytes(_container())
    result = runner.invoke(main, [
        'firmware', 'update',
        str(path), '-a', 'AA:BB:CC:DD:EE:FF', '--force', '--method', 'mtk', '--channel', '3'
    ])
    assert result.exit_code == 0
    assert 'Transfer complete.' in result.output
    race.assert_awaited_once()


def test_connect_service_discovery_unsupported(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 2))
    backend.discover_service_channel = mocker.AsyncMock(side_effect=NotImplementedError)
    backend.connect = mocker.AsyncMock(return_value=make_transport([]))
    backend.name = 'scripted'
    backend.protocols = frozenset({'rfcomm'})
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    mocker.patch('mdrtool.main.race_fota_update', new=mocker.AsyncMock())
    path = tmp_path / 'fw.bin'
    path.write_bytes(_container())
    result = runner.invoke(
        main,
        ['firmware', 'update',
         str(path), '-a', 'AA:BB:CC:DD:EE:FF', '--force', '--method', 'mtk'])
    assert result.exit_code == 1
    assert 'cannot discover services' in result.stderr


def test_connect_service_not_found(
        runner: CliRunner, mocker: MockerFixture, tmp_path: Path,
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    backend = mocker.Mock()
    backend.discover_channel = mocker.AsyncMock(return_value=(3, 2))
    backend.discover_service_channel = mocker.AsyncMock(return_value=None)
    backend.connect = mocker.AsyncMock(return_value=make_transport([]))
    backend.name = 'scripted'
    backend.protocols = frozenset({'rfcomm'})
    mocker.patch('mdrtool.main.default_backend', return_value=backend)
    mocker.patch('mdrtool.main.gaia_vm_upgrade', new=mocker.AsyncMock())
    path = tmp_path / 'fw.bin'
    path.write_bytes(_container())
    result = runner.invoke(
        main,
        ['firmware', 'update',
         str(path), '-a', 'AA:BB:CC:DD:EE:FF', '--force', '--method', 'csr'])
    assert result.exit_code == 1
    assert 'was not found' in result.stderr
