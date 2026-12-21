from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.main import main

if TYPE_CHECKING:
    from pathlib import Path

    from click.testing import CliRunner
    from requests_mock import Mocker


def test_help(runner: CliRunner) -> None:
    result = runner.invoke(main, ['--help'])
    assert result.exit_code == 0
    assert 'Sony MDR' in result.output


def test_backends(runner: CliRunner) -> None:
    result = runner.invoke(main, ['backends'])
    assert result.exit_code == 0
    assert 'rfcomm' in result.output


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


def test_device_command_without_address(runner: CliRunner) -> None:
    result = runner.invoke(main, ['codec'])
    assert result.exit_code != 0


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
    assert 'Would transfer' in result.output


def test_firmware_fetch_info_with_ids(runner: CliRunner, requests_mock: Mocker) -> None:
    requests_mock.get('https://info.update.sony.net/cat/svc/info/info.xml',
                      content=b'eaid:ENC0003' + b'\r\n\r\n' + b'cipherbytes')
    result = runner.invoke(
        main, ['firmware', 'fetch-info', '--category-id', 'cat', '--service-id', 'svc'])
    assert result.exit_code == 0
    assert 'encryption: AES' in result.output
