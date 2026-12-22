from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.config import load_update_params, resolve_key

if TYPE_CHECKING:
    from pathlib import Path


def test_resolve_key_from_hex() -> None:
    assert resolve_key('0a0b0c') == b'\x0a\x0b\x0c'


def test_resolve_key_from_config_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('key = [0x01, 0x02, 0x03]\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_key(None) == b'\x01\x02\x03'


def test_resolve_key_from_config_hex_string(tmp_path: Path,
                                            monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('key = "aabb"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_key(None) == b'\xaa\xbb'


def test_resolve_key_absent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr('mdrtool.config.config_path', lambda: tmp_path / 'missing.toml')
    assert resolve_key(None) is None


def test_resolve_key_no_key_entry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('category-id = "HP002"\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    assert resolve_key(None) is None


def test_resolve_key_invalid_type(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = tmp_path / 'config.toml'
    config.write_text('key = 5\n')
    monkeypatch.setattr('mdrtool.config.config_path', lambda: config)
    with pytest.raises(ValueError, match='array of byte values'):
        resolve_key(None)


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
