"""Configuration file support."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
import tomllib

from platformdirs import user_config_dir

if TYPE_CHECKING:
    from .typing import UpdateParams

__all__ = ('config_path', 'load_update_params', 'resolve_key')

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


def resolve_key(key_hex: str | None) -> bytes | None:
    """
    Resolve the decryption key from the option or the configuration file.

    The ``--key`` option takes precedence. The configuration file key is a ``key`` entry, either an
    array of byte values (``key = [0x01, 0x02]``) or a hex string.

    Parameters
    ----------
    key_hex : str | None
        The key as a hex string from the command line, or ``None``.

    Returns
    -------
    bytes | None
        The key bytes, or ``None`` when neither source provides one.

    Raises
    ------
    ValueError
        When the configuration file key is not an array of byte values or a hex string.
    """
    if key_hex:
        return bytes.fromhex(key_hex)
    path = config_path()
    if not path.is_file():
        return None
    match tomllib.loads(path.read_text()).get('key'):
        case None:
            return None
        case str(value):
            return bytes.fromhex(value)
        case list(value):
            return bytes(value)
        case _:
            msg = 'The config.toml key must be an array of byte values or a hex string.'
            raise ValueError(msg)


def load_update_params() -> UpdateParams | None:
    """
    Read the default category and service identifiers from the configuration file.

    Returns
    -------
    UpdateParams | None
        The identifiers when the file provides both ``category_id`` and ``service_id`` as strings,
        otherwise ``None``.
    """
    path = config_path()
    if not path.is_file():
        return None
    data = tomllib.loads(path.read_text())
    match (data.get('category_id'), data.get('service_id')):
        case (str(category_id), str(service_id)):
            return {'category_id': category_id, 'service_id': service_id}
        case _:
            return None
