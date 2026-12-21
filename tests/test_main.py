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
    (['eq', 'preset', 'rock', '-n'], '58 00 01 00'),
    (['eq', 'clear-bass', '3', '--bands', '0 0 0', '--index', '1', '-n'], '58 00 a0 03 05 08 05'),
    (['eq', 'bands', '1', '0', '-1', '-n'], '58 00 a0 03 06 05 04'),
    (['ncasm', 'nc', '-n'], '68 17 01 01 00 00 00'),
    (['codec', '-n'], '12 02'),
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
