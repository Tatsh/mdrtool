"""Configuration file support."""
from __future__ import annotations

from pathlib import Path
import tomllib

from platformdirs import user_config_dir

__all__ = ('config_path', 'resolve_key')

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
