"""Typing helpers."""
from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from typing import Literal, TypeAlias

__all__ = ('Decoder', 'LinkProtocol', 'Message', 'Query', 'ToggleSpec', 'UpdateParams', 'ValueSpec')

LinkProtocol: TypeAlias = "Literal['gatt', 'rfcomm']"
"""A Bluetooth link protocol for MDR frames (LE GATT or classic RFCOMM)."""
Message: TypeAlias = 'tuple[int, bytes]'
"""One message to send: the command table number and the raw payload."""
Decoder: TypeAlias = 'Callable[[bytes], str]'
"""Turns a reply payload into a human-readable line."""
Query: TypeAlias = 'tuple[int, bytes, Decoder]'
"""A read request: the table, the GET payload, and the decoder for its reply."""
ValueSpec: TypeAlias = 'Mapping[str, int | bytes]'
"""Maps an action name to the byte or bytes it sends."""
ToggleSpec: TypeAlias = 'tuple[int, bytes, ValueSpec]'
"""A toggle command: the table, the SET prefix, and the per-action values."""


class UpdateParams(TypedDict):
    """Firmware-update parameters read from the headphones (``UPDT_RET_PARAM``)."""

    category_id: str
    """Category identifier. The first path segment of the ``info.xml`` URL."""
    service_id: str
    """Service identifier. The second path segment of the ``info.xml`` URL."""
