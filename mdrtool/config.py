"""Configuration file support."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
import tomllib

from platformdirs import user_config_dir

if TYPE_CHECKING:
    from .typing import UpdateParams

__all__ = ('config_path', 'load_update_params', 'resolve_keys')

_APP_NAME = 'mdrtool'


def config_path() -> Path:
    """
    Return the path to the configuration file.

    Returns
    -------
    Path
        ``config.toml`` inside the user configuration directory.
    """
    return Path(user_config_dir(_APP_NAME)) / 'config.toml'


def _coerce_key(value: object) -> bytes | None:
    match value:
        case None:
            return None
        case str(text):
            return bytes.fromhex(text)
        case int(number):
            return bytes((number,))
        case list(numbers):
            return bytes(numbers)
        case _:
            msg = 'A key must be a single byte value, an array of byte values, or a hex string.'
            raise ValueError(msg)


def resolve_keys(aes_hex: str | None, des3_hex: str | None) -> dict[str, bytes | None]:
    """
    Resolve the ``info.xml`` decryption keys from the options or the configuration file.

    The body cipher is chosen by the ``eaid`` header: ``ENC0003`` is AES and ``ENC0002`` is 3DES.
    Each key comes from its ``--aes-key`` or ``--des3-key`` option, or from the ``aes-key`` or
    ``des3-key`` entry in the configuration file when the option is absent. A configuration entry is
    a single byte value, an array of byte values, or a hex string. A command-line key is a hex
    string.

    Parameters
    ----------
    aes_hex : str | None
        The AES key as a hex string from the command line, or ``None``.
    des3_hex : str | None
        The 3DES key as a hex string from the command line, or ``None``.

    Returns
    -------
    dict[str, bytes | None]
        The key bytes for each ``eaid``, with ``None`` where neither source provides one.
    """
    path = config_path()
    config = tomllib.loads(path.read_text()) if path.is_file() else {}
    return {
        'ENC0003': _coerce_key(aes_hex) if aes_hex else _coerce_key(config.get('aes-key')),
        'ENC0002': _coerce_key(des3_hex) if des3_hex else _coerce_key(config.get('des3-key')),
    }


def load_update_params() -> UpdateParams | None:
    """
    Read the default category and service identifiers from the configuration file.

    Returns
    -------
    UpdateParams | None
        The identifiers when the file provides both ``category-id`` and ``service-id`` as strings,
        otherwise ``None``.
    """
    path = config_path()
    if not path.is_file():
        return None
    data = tomllib.loads(path.read_text())
    match (data.get('category-id'), data.get('service-id')):
        case (str(category_id), str(service_id)):
            return {'category_id': category_id, 'service_id': service_id}
        case _:
            return None
