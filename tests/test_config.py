from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.config import load_update_params, resolve_keys

if TYPE_CHECKING:
    from pathlib import Path


def test_resolve_keys_aes_from_hex() -> None:
    assert resolve_keys('0a0b0c', None)['ENC0003'] == b'\x0a\x0b\x0c'


def test_resolve_keys_des3_from_hex() -> None:
    assert resolve_keys(None, 'aabb')['ENC0002'] == b'\xaa\xbb'


def test_resolve_keys_aes_from_config_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('aes-key = [0x01, 0x02, 0x03]\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_keys(None, None)['ENC0003'] == b'\x01\x02\x03'


def test_resolve_keys_aes_from_config_hex_string(tmp_path: Path,
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('aes-key = "aabb"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_keys(None, None)['ENC0003'] == b'\xaa\xbb'


def test_resolve_keys_des3_from_config_number(tmp_path: Path,
                                              monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('des3-key = 5\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_keys(None, None)['ENC0002'] == b'\x05'


def test_resolve_keys_absent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    assert resolve_keys(None, None) == {'ENC0003': None, 'ENC0002': None}


def test_resolve_keys_no_key_entry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('category-id = "HP002"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_keys(None, None) == {'ENC0003': None, 'ENC0002': None}


def test_resolve_keys_invalid_type(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('aes-key = 1.5\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    with pytest.raises(ValueError, match='single byte value'):
        resolve_keys(None, None)


def test_load_update_params(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('category-id = "HP002"\nservice-id = "MDRID295400"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert load_update_params() == {'category_id': 'HP002', 'service_id': 'MDRID295400'}


def test_load_update_params_partial(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('category-id = "HP002"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert load_update_params() is None


def test_load_update_params_absent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    assert load_update_params() is None
