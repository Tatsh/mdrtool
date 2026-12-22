"""
Payload builders and reply decoders for the documented settings commands.

:py:func:`build` produces the messages a setting command sends, and :py:func:`query` produces the
read requests a status command sends together with the decoder for each reply. Both are pure. The
command-line layer can preview messages without a connection, and the tests can exercise them
directly. A :py:class:`CommandError` reports a request that cannot be built as requested.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from .constants import (
    APO,
    CHARGING,
    CODECS,
    EQ_BAND_INFO,
    EQ_PRESETS,
    LANGUAGES,
    MODE_OUT,
    NCASM_ENUMS,
    NCASM_FIELDS,
    NCASM_V1_FIELDS,
    NC_CYCLES,
    ON_OFF,
    PERI_ACTIONS,
    PERI_RESULT_FT,
    PRESETS,
    SENSITIVITY,
    SERIES,
    ULT,
    UPSCALING,
    UPSCALING_STATUS,
    V1_ON_OFF,
    VOICE_ASSISTANTS,
)

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Mapping

    from .typing import Message, Query, ToggleSpec, ValueSpec

__all__ = ('BACKUP_ITEMS', 'TOGGLES', 'CommandError', 'Request', 'build', 'decode_functions',
           'decode_protocol', 'fill_clear_bass', 'fill_eq', 'query')


class CommandError(ValueError):
    """Raised when a command cannot be built or decoded as requested."""


@dataclass(frozen=True)
class Request:
    """A fully resolved command, independent of the command-line parser."""

    feature: str
    """Feature name, such as ``'ncasm'`` or ``'eq'``."""
    action: str = ''
    """Sub-action, such as ``'get'`` or ``'set'``."""
    asm_setting_type: int = 0x01
    """v1 ``AsmSettingType``."""
    bands: tuple[int, ...] | None = None
    """Current displayed band levels, for ``eq clear-bass`` without a connection."""
    element: str = ''
    """Auto power off element name."""
    factory: bool = False
    """Whether a reset is a factory reset."""
    feedback: str = 'on'
    """Whether to play a sample at the new voice-guidance volume."""
    gesture: int = 0x00
    """Action whose function is the NC/AMB cycle."""
    index: int | None = None
    """Position of the Clear Bass band, for ``eq clear-bass`` without a connection."""
    inquired_type: int | None = None
    """Inquired type override. ``None`` uses the documented default for the protocol version."""
    language: int = 0x01
    """Display language value."""
    last: str | None = None
    """Last-selected auto power off time."""
    level: int | None = None
    """Ambient level, equaliser band level, or guidance volume."""
    levels: tuple[int, ...] = ()
    """Displayed equaliser band levels."""
    modes: tuple[str, ...] = ()
    """NC/AMB cycle modes."""
    mode_out: int = 0x00
    """Speak-to-chat mode-out time."""
    na_sensitivity: int = 0x00
    """Noise-adaptive sensitivity (NCASM type ``0x19``)."""
    nc_setting_type: int | None = None
    """v1 ``NcAsmSettingType``."""
    nc_value: int = 0x02
    """Noise-cancelling value."""
    noise_adaptive: int = 0x00
    """Noise-adaptive on or off (NCASM type ``0x19``)."""
    payload_hex: tuple[str, ...] = ()
    """Raw payload byte strings in hexadecimal, for the ``raw`` command."""
    preset: int = 0xA0
    """Equaliser preset edited, or the NC/AMB cycle preset."""
    presets: tuple[int, ...] = ()
    """Assignable-key presets for the NC/AMB button."""
    preview: str = 'off'
    """Speak-to-chat preview mode."""
    raw_table: int = 1
    """Command table for the ``raw`` command."""
    sensitivity: int = 0x00
    """Speak-to-chat detection sensitivity."""
    state: str = ''
    """Target state, such as ``'on'``, ``'nc'``, or ``'ambient'``."""
    steps: int = 11
    """Number of equaliser level steps."""
    target: bytes = b''
    """Multipoint target device address as 17 ASCII bytes."""
    threshold: bool = False
    """Whether to request battery levels with thresholds."""
    ult: int = 0x00
    """ULT sound-effect mode."""
    v1: bool = False
    """Whether to use protocol v1 message forms."""
    voice: bool = False
    """Whether voice focus or the voice ASM mode is on."""
    voice_focus: str = 'off'
    """Speak-to-chat voice focus (type 1 and v1 only)."""
    which: str = 'single'
    """Which battery to read: ``'single'``, ``'lr'``, or ``'case'``."""

    extra_queries: tuple[int, ...] = field(default=())
    """Reserved for future multi-request commands."""


TOGGLES: dict[str, tuple[ToggleSpec, ToggleSpec | None, str]] = {
    'pause-when-removed': ((1, b'\xf8\x01', ON_OFF), (1, b'\xf8\x03\x00', V1_ON_OFF),
                           'system-settings CONTROL_BY_WEARING (v2 type 01, v1 type 03)'),
    'auto-standby': ((2, b'\x28\x00', ON_OFF), None, 'power-and-common v2 POWER table 2'),
    'power-saving': ((1, b'\x28\x06', ON_OFF), (1, b'\xf8\x02\x00', V1_ON_OFF),
                     'power-and-common POWER_SAVE_MODE (v2 POWER 06, v1 SYSTEM 02)'),
    'stamina': ((1, b'\x28\x0e', ON_OFF), None, 'power-and-common v2 POWER table 1, STAMINA'),
    'caring-charge': ((1, b'\x28\x0c', ON_OFF), None, 'power-and-common v2 POWER table 1'),
    'caring-charge-threshold': ((2, b'\x28\x01', ON_OFF), None,
                                'power-and-common v2 POWER table 2, CARING_CHARGE_WITH_THRESHOLD'),
    'battery-safe-mode': ((1, b'\x28\x0b', {
        'on': b'\x00\x00',
        'off': b'\x01\x00',
        'stop-effect': b'\x00\x01'
    }), None, 'power-and-common, Battery safe mode (0B)'),
    'bt-standby': ((1, b'\x28\x0d', ON_OFF), None, 'power-and-common v2 POWER table 1, BT_STANDBY'),
    'touch-backlight-auto-off': ((1, b'\x28\x0f', ON_OFF), None,
                                 'power-and-common, AUTOMATIC_TOUCH_PANEL_BACKLIGHT_TURN_OFF'),
    'dsee': ((1, b'\xe8\x01', {
        'auto': 0x01,
        'off': 0x00
    }), (1, b'\xe8\x02\x00', {
        'auto': 0x01,
        'off': 0x00
    }), 'playback-and-audio AUDIO UPSCALING (v2 type 01 or 0B, v1 type 02)'),
    'connection-priority': ((1, b'\xe8\x00', {
        'sound': 0x00,
        'connection': 0x01,
        'low-latency': 0x02
    }), (1, b'\xe8\x01\x00', {
        'sound': 0x00,
        'connection': 0x01
    }), 'playback-and-audio AUDIO CONNECTION_MODE (PriorMode)'),
    'voice-assistant': (
        (1, b'\xf8\x04', VOICE_ASSISTANTS), None, 'system-settings VOICE_ASSISTANT_SETTINGS'),
    'safe-listening': ((2, b'\x58\x00', {
        'on': b'\x00\x01',
        'preview': b'\x01\x00',
        'off': b'\x01\x01'
    }), None, 'other-groups SAFE_LISTENING (logging types 00-03, default 00 HBS_1)'),
    'adaptive-volume': ((1, b'\xf8\x0a', ON_OFF), None, 'system-settings AUTO_VOLUME'),
    'vibrator': (
        (1, b'\xf8\x00', ON_OFF), (1, b'\xf8\x01\x00', V1_ON_OFF), 'system-settings VIBRATOR'),
    'head-gestures': ((1, b'\xf8\x0f', ON_OFF), None, 'system-settings HEAD_GESTURE_ON_OFF'),
    'wake-word': ((1, b'\xf8\x05', ON_OFF), None, 'system-settings VOICE_ASSISTANT_WAKE_WORD'),
}
"""On and off style settings. Each value is the v2 spec, the v1 spec or ``None``, and a doc note."""

_TOGGLE_RET: dict[str, dict[bytes, str]] = {
    'safe-listening': {
        b'\x00': 'enabled',
        b'\x01': 'disabled'
    },
    'battery-safe-mode': {
        b'\x00\x00': 'on',
        b'\x00\x01': 'on, effect active',
        b'\x01\x00': 'off',
        b'\x01\x01': 'off, effect active'
    },
}


def _as_bytes(value: int | bytes) -> bytes:
    return bytes((value,)) if isinstance(value, int) else value


def _round_trips(name: str, spec: ToggleSpec) -> bool:
    set_width = len(_as_bytes(next(iter(spec[2].values()))))
    ret = _TOGGLE_RET.get(name)
    return ret is None or len(next(iter(ret))) == set_width


BACKUP_ITEMS: dict[str, tuple[int, int, int]] = {
    'speak-to-chat': (1, 0xF6, 0x0C),
    'voice-guidance': (2, 0x46, 0x02),
    'nc-amb-button': (1, 0xF6, 0x03),
    **{
        name: (spec[0], spec[1][0] - 2, spec[1][1])
        for name, (spec, _v1, _doc) in TOGGLES.items() if _round_trips(name, spec)
    },
}
"""
GET requests whose reply shape matches the set, used by backup and restore.

On-off toggles join the three base entries when the read reply has the same value width as the set
frame. safe-listening is excluded because its reply value is one byte and its set value is two.

:meta hide-value:
"""


def _s8(b: int) -> int:
    return b - 256 if b > 127 else b


def _name(table: Mapping[str, int], value: int) -> str:
    return next((k.strip() for k, v in table.items() if v == value), f'{value:#04x}')


def _onoff(b: int) -> str:
    return {0: 'on', 1: 'off'}.get(b, f'{b:#04x}')


def _typ(req: Request, v2: int, v1: int | None = None) -> int:
    if req.inquired_type is not None:
        return req.inquired_type
    if req.v1:
        if v1 is None:
            msg = f'{req.feature}: no v1 message is documented.'
            raise CommandError(msg)
        return v1
    return v2


def _toggle_spec(req: Request) -> ToggleSpec:
    v2, v1, _ = TOGGLES[req.feature]
    spec = v1 if req.v1 else v2
    if spec is None:
        msg = f'{req.feature}: no v1 message is documented.'
        raise CommandError(msg)
    table, prefix, values = spec
    if req.inquired_type is not None:
        prefix = bytes((prefix[0], req.inquired_type)) + prefix[2:]
    return table, prefix, values


def _eq_levels(req: Request, t: int, preset: int, levels: list[int]) -> list[Message]:
    half = (req.steps - 1) // 2
    wire = [lv + half for lv in levels]
    if any(not 0 <= w < req.steps for w in wire):
        msg = f'Levels must be within -{half}..+{half} for {req.steps} steps.'
        raise CommandError(msg)
    if req.v1:
        return [(1, bytes((0x58, t, 0xFF, len(wire), *wire)))]
    if t == 0x31:
        return [(1, bytes((0x58, 0x31, len(wire), *wire)))]
    if t in {0x03, 0x05}:
        return [(1, bytes((0x58, t, preset, req.ult, len(wire), *wire)))]
    return [(1, bytes((0x58, t, preset, len(wire), *wire)))]


def _build_ncasm(req: Request) -> bytes:
    st, v1 = req.state, req.v1
    t = _typ(req, 0x17, 0x02)
    on = st != 'off'
    if v1:
        default_nst = 0x00 if t == 0x01 else 0x02
        nst = req.nc_setting_type if req.nc_setting_type is not None else default_nst
        if t == 0x01:
            return bytes((0x68, 0x01, nst, int(st == 'nc')))
        if st == 'ambient' and req.asm_setting_type == 0x01 and req.level is None:
            msg = 'ambient needs a level (steps: `ncasm caps`).'
            raise CommandError(msg)
        effect = 0x11 if on else 0x00
        ncv = (0x02 if nst == 0x02 else 0x01) if st == 'nc' else 0x00
        asmv = ((req.level if req.asm_setting_type == 0x01 else 0x01) if st == 'ambient' else 0x00)
        if t == 0x02:
            return bytes((0x68, 0x02, effect, nst, ncv, req.asm_setting_type, int(req.voice), asmv
                          or 0))
        if t == 0x03:
            return bytes((0x68, 0x03, effect, req.asm_setting_type, int(req.voice), asmv or 0))
        msg = f'v1 NCASM type {t:#04x} is not documented (01, 02, 03).'
        raise CommandError(msg)
    if t not in NCASM_FIELDS:
        types = ', '.join(f'{k:02x}' for k in NCASM_FIELDS)
        msg = f'NCASM type {t:#04x} has no documented SET layout ({types}).'
        raise CommandError(msg)
    if st == 'ambient' and req.level is None and 'level' in NCASM_FIELDS[t]:
        msg = 'ambient needs a level (range: `ncasm caps`).'
        raise CommandError(msg)
    v = {
        'nc': int(st == 'nc'),
        'asm': int(st == 'ambient'),
        'nc_value': req.nc_value if st == 'nc' else 0,
        'mode': int(st == 'ambient'),
        'asm_mode': int(req.voice),
        'level': req.level or 0,
        'noise_adaptive': req.noise_adaptive,
        'na_sensitivity': req.na_sensitivity
    }
    return bytes((0x68, t, 0x01, int(on), *(v[k] for k in NCASM_FIELDS[t])))


def build(req: Request) -> list[Message]:  # ruff: ignore[too-many-return-statements]
    """
    Build the messages a setting command sends.

    Parameters
    ----------
    req : Request
        The resolved command.

    Returns
    -------
    list[Message]
        Each command table number paired with its payload.

    Raises
    ------
    CommandError
        When the command or its options cannot produce a documented message.
    """
    f, act, v1 = req.feature, req.action, req.v1
    if f == 'multipoint':
        return _build_multipoint(req)
    if f == 'speak-to-chat':
        return _build_speak_to_chat(req)
    if f == 'asc':
        return [(1, bytes((0x74, _typ(req, 0x00), 0x00 if req.action == 'start' else 0x01)))]
    if f == 'reset':
        return [(1, bytes((0xF8, 0x09, 0x01 if req.factory else 0x00)))]
    if f == 'voice-guidance':
        return _build_voice_guidance(req)
    if f == 'nc-amb-button':
        return _build_nc_amb_button(req)
    if f == 'ncasm':
        return [(1, _build_ncasm(req))]
    if f == 'eq':
        return _build_eq(req)
    if f == 'auto-power-off' and req.element != 'get':
        return _build_auto_power_off(req)
    if f == 'power-off':
        return [(1, b'\x22\x00\x01' if v1 else b'\x24\x03\x01')]
    if f in TOGGLES and act != 'get':
        table, prefix, values = _toggle_spec(req)
        if act not in values:
            msg = f'{f}: {act} is not available here ({", ".join(values)}).'
            raise CommandError(msg)
        return [(table, prefix + _as_bytes(values[act]))]
    if f == 'raw':
        return [(req.raw_table, bytes.fromhex(''.join(req.payload_hex)))]
    msg = f'{f} {act}: nothing to send.'
    raise CommandError(msg)


def query(req: Request) -> list[Query]:  # ruff: ignore[too-many-return-statements]
    """
    Build the read requests a status command sends.

    Parameters
    ----------
    req : Request
        The resolved command.

    Returns
    -------
    list[Query]
        Each command table, GET payload, and the decoder for its reply. Empty for setting commands.
    """
    f, act, v1 = req.feature, req.action, req.v1
    if f == 'battery':
        kind = ('single', 'lr', 'case').index(req.which)
        if v1:
            return [(1, bytes((0x10, _typ(req, kind, kind))), _dec_battery)]
        return [(1, bytes((0x22, _typ(req, kind + (0x08 if req.threshold else 0)))), _dec_battery)]
    if f == 'codec':
        return [(1, b'\x18\x00' if v1 else b'\x12\x02', _dec_codec)]
    if f == 'dsee-indicator':
        return [(1, b'\x14\x00' if v1 else b'\x12\x03', _dec_upscaling)]
    if f == 'device-info':
        return _query_device_info(req)
    if f == 'multipoint' and act in {'list', 'caps'}:
        t = 0x01 if v1 else (req.inquired_type or 0x00)
        opcode = 0x36 if act == 'list' else 0x30
        return [(2, bytes((opcode, t)), _dec_peri_list if act == 'list' else _dec_peri_caps)]
    if f == 'speak-to-chat' and act in {'get', 'detail-get'}:
        t = 0x05 if v1 else _typ(req, 0x0C)
        opcode = 0xF6 if act == 'get' else 0xFA
        return [(1, bytes((opcode, t)), _dec_stc if act == 'get' else _dec_stc_detail)]
    if f == 'voice-guidance' and act == 'get':
        return [(2, bytes(
            (0x46, req.inquired_type if req.inquired_type is not None else 0x02)), _dec_vg)]
    if f == 'nc-amb-button' and act in {'get', 'functions'}:
        t = _typ(req, 0x03, 0x06)
        if act == 'get':
            return [(1, bytes((0xF6, t)), _dec_presets)]
        return [(1, bytes((0xFA, t)), _dec_key_functions)]
    if f == 'ncasm' and req.state in {'get', 'caps'}:
        t = _typ(req, 0x17, 0x02)
        if req.state == 'caps':
            return [(1, bytes((0x60, t)), _dec_ncasm_caps)]
        return [(1, bytes((0x66, t)), lambda rx: _dec_ncasm(rx, v1=v1))]
    if f == 'eq' and act == 'get':
        return _query_eq(req)
    if f == 'auto-power-off' and req.element == 'get':
        payload = b'\xf6\x04' if v1 else bytes((0x26, _typ(req, 0x04)))
        return [(1, payload, _dec_apo)]
    if f in TOGGLES and act == 'get':
        table, prefix, values = _toggle_spec(req)
        return [(table, bytes(
            (prefix[0] - 2, prefix[1])), lambda rx: _dec_toggle(f, prefix, values, rx))]
    return []


def decode_protocol(rx: bytes) -> str:
    """
    Decode a protocol-info reply.

    Parameters
    ----------
    rx : bytes
        The reply payload.

    Returns
    -------
    str
        A readable description of the protocol version and table states.
    """
    if len(rx) == 8:
        return (f'v2 protocol {rx[2:6].hex()}, table 1 {_onoff(rx[6])}, table 2 {_onoff(rx[7])}')
    return f'v1 protocol {rx[2:4].hex()}'


def decode_functions(rx: bytes) -> str:
    """
    Decode an announced-functions reply.

    Parameters
    ----------
    rx : bytes
        The reply payload.

    Returns
    -------
    str
        Space-separated function bytes in hexadecimal.
    """
    n, body = rx[2], rx[3:]
    return ' '.join(f'{b:02x}' for b in (body[::2] if len(body) == 2 * n else body)[:n])


async def fill_clear_bass(request_fn: Callable[[int, bytes], Awaitable[bytes]],
                          req: Request) -> Request:
    """
    Resolve the band levels, index, steps, preset, and ULT mode for ``eq clear-bass``.

    The values are read from the headphones so the Clear Bass band can be changed without the other
    bands being disturbed.

    Parameters
    ----------
    request_fn : Callable[[int, bytes], Awaitable[bytes]]
        Issues a GET on a command table and returns the matching reply payload.
    req : Request
        The ``eq clear-bass`` request to complete.

    Returns
    -------
    Request
        A copy of ``req`` with the band context filled in.

    Raises
    ------
    CommandError
        When the headphones report no Clear Bass band.
    """
    t = _typ(req, 0x00, 0x01)
    steps = (await request_fn(1, bytes((0x50, t, req.language))))[3]
    preset, ult, levels = _parse_eq_param(await request_fn(1, bytes((0x56, t))), v1=req.v1)
    info = _parse_eq_ext(await request_fn(1, bytes((0x5A, t))))
    if (0x10, 0x01) not in info:
        msg = 'The headphones report no Clear Bass band (extended info 10 00 01).'
        raise CommandError(msg)
    half = (steps - 1) // 2
    ult_type = 0x03 if req.inquired_type is None and ult is not None else req.inquired_type
    return replace(req,
                   steps=steps,
                   index=info.index((0x10, 0x01)),
                   bands=tuple(w - half for w in levels),
                   inquired_type=ult_type,
                   preset=preset if preset is not None else req.preset,
                   ult=ult if ult is not None else req.ult)


async def fill_eq(request_fn: Callable[[int, bytes], Awaitable[bytes]], req: Request) -> Request:
    """
    Resolve the inquired type for an ``eq preset`` or ``eq bands`` set.

    ULT devices apply a preset or band change only through inquired type ``0x03``; a type ``0x00``
    set is acknowledged and ignored. The device is read once to detect the ULT layout, and the
    request keeps type ``0x00`` on devices that are not ULT.

    Parameters
    ----------
    request_fn : Callable[[int, bytes], Awaitable[bytes]]
        Issues a GET on a command table and returns the matching reply payload.
    req : Request
        The ``eq`` set request to complete.

    Returns
    -------
    Request
        A copy of ``req`` with the inquired type resolved, or ``req`` itself when no change is
        needed.
    """
    if req.inquired_type is not None or req.v1:
        return req
    _, ult, _ = _parse_eq_param(await request_fn(1, bytes((0x56, _typ(req, 0x00, 0x01)))),
                                v1=req.v1)
    return req if ult is None else replace(req, inquired_type=0x03)


def _build_multipoint(req: Request) -> list[Message]:
    act = req.action
    if act in PERI_ACTIONS:
        if req.v1:
            return [(2, bytes((0x3C, 0x01, 0x00, PERI_ACTIONS[act])) + req.target)]
        t = req.inquired_type or 0x00
        return [(2, bytes((0x3C, t, PERI_ACTIONS[act])) + req.target)]
    if act == 'pairing':
        mode = 0x01 if req.state == 'on' else 0x00
        t = 0x01 if req.v1 else (req.inquired_type or 0x00)
        return [(2, bytes((0x34, t, mode, 0x00)))]
    if act == 'switch':
        return [(2, bytes((0x3C, 0x01)) + req.target)]
    if act == 'handover':
        return [(2, bytes((0x38, 0x03, ON_OFF[req.state])))]
    msg = f'multipoint {act}: nothing to send.'
    raise CommandError(msg)


def _build_speak_to_chat(req: Request) -> list[Message]:
    act, v1 = req.action, req.v1
    if act == 'detail':
        if v1:
            return [(1,
                     bytes((0xFC, 0x05, 0x00, req.sensitivity, V1_ON_OFF[req.voice_focus],
                            req.mode_out)))]
        t = _typ(req, 0x0C)
        if t == 0x02:
            return [(1, bytes(
                (0xFC, 0x02, req.sensitivity, ON_OFF[req.voice_focus], req.mode_out)))]
        return [(1, bytes((0xFC, t, req.sensitivity, req.mode_out)))]
    if v1:
        return [(1, bytes((0xF8, 0x05, 0x01, V1_ON_OFF[act]))),
                (1, bytes((0xF8, 0x05, 0x02, V1_ON_OFF[req.preview])))]
    return [(1, bytes((0xF8, _typ(req, 0x0C), ON_OFF[act], ON_OFF[req.preview])))]


def _build_voice_guidance(req: Request) -> list[Message]:
    act = req.action
    if act == 'volume':
        if req.level is None or not -2 <= req.level <= 2:
            msg = 'Volume must be within -2..+2.'
            raise CommandError(msg)
        return [(2, bytes((0x48, _typ(req, 0x20), req.level & 0xFF, ON_OFF[req.feedback])))]
    t = req.inquired_type if req.inquired_type is not None else 0x02
    if act == 'language':
        return [(2, bytes((0x48, t, ON_OFF['on'], req.language)))]
    return [(2, bytes((0x48, t, ON_OFF[act])))]


def _build_nc_amb_button(req: Request) -> list[Message]:
    act = req.action
    t = _typ(req, 0x03, 0x06)
    if act == 'set':
        return [(1, bytes((0xF8, t, len(req.presets), *req.presets)))]
    if act == 'cycle':
        if req.v1:
            msg = 'v1 has no functions message. The NC/AMB cycle is fixed by the device.'
            raise CommandError(msg)
        fn = NC_CYCLES.get(frozenset(req.modes))
        if fn is None:
            msg = f'No documented cycle for {" ".join(req.modes)}.'
            raise CommandError(msg)
        return [(1, bytes((0xFC, t, 0x01, req.preset, 0x01, req.gesture, fn)))]
    msg = f'nc-amb-button {act}: nothing to send.'
    raise CommandError(msg)


def _build_eq(req: Request) -> list[Message]:
    act, v1 = req.action, req.v1
    if act == 'ebb':
        if req.level is None:
            msg = 'ebb needs a level.'
            raise CommandError(msg)
        return [(1, bytes((0x58, _typ(req, 0x01, 0x02), req.level & 0xFF)))]
    t = _typ(req, 0x00, 0x01)
    if act == 'preset':
        if not v1 and t in {0x03, 0x05}:
            return [(1, bytes((0x58, t, req.preset, req.ult, 0x00)))]
        return [(1, bytes((0x58, t, req.preset, 0x00)))]
    if act == 'bands':
        return _eq_levels(req, t, req.preset, list(req.levels))
    if act == 'clear-bass':
        if req.bands is None or req.index is None or req.level is None:
            msg = 'clear-bass without a connection needs the band levels, the index, and a level.'
            raise CommandError(msg)
        levels = list(req.bands)
        levels[req.index] = req.level
        return _eq_levels(req, t, req.preset, levels)
    msg = f'eq {act}: nothing to send.'
    raise CommandError(msg)


def _build_auto_power_off(req: Request) -> list[Message]:
    elem = APO[req.element]
    last = APO[req.last] if req.last else (elem if elem < 0x10 else APO['30min'])
    if req.v1:
        if 0x04 in {elem, last}:
            msg = 'v1 has no 15 minute element.'
            raise CommandError(msg)
        return [(1, bytes((0xF8, 0x04, 0x01, elem, last)))]
    return [(1, bytes((0x28, _typ(req, 0x05 if elem == 0x10 else 0x04), elem, last)))]


def _query_device_info(req: Request) -> list[Query]:
    act, v1 = req.action, req.v1
    if act == 'display-fw':
        if v1:
            msg = 'DISPLAY_FW_VERSION is v2 only. Use device-info fw.'
            raise CommandError(msg)
        return [(1, b'\x10\x09', _dec_devinfo)]
    if act == 'functions':
        out: list[Query] = [(1, b'\x06\x00', lambda rx: 'table 1: ' + decode_functions(rx))]
        if v1:
            return out
        return [*out, (2, b'\x06\x00', lambda rx: 'table 2: ' + decode_functions(rx))]
    return [(1, bytes((0x04, {'model': 0x01, 'fw': 0x02, 'series': 0x03}[act])), _dec_devinfo)]


def _query_eq(req: Request) -> list[Query]:
    v1 = req.v1
    t = _typ(req, 0x00, 0x01)
    out: list[Query] = [(1, bytes((0x50, t, req.language)), lambda rx: _dec_eq_cap(rx, v1=v1)),
                        (1, bytes((0x56, t)), lambda rx: _dec_eq_param(rx, v1=v1))]
    if t == (0x02 if v1 else 0x01):
        return out
    return [*out, (1, bytes((0x5A, t)), _dec_eq_ext)]


def _dec_battery(rx: bytes) -> str:
    t, d = rx[1], rx[2:]

    def one(i: int) -> str:
        return f'{d[i]}% {_name(CHARGING, d[i + 1])}'

    if t in {0x01, 0x09}:
        out = f'left {one(0)}, right {one(2)}'
        return out + (f' (thresholds L {d[4]}% R {d[5]}%)' if t == 0x09 else '')
    label = 'case' if t in {0x02, 0x0A} else 'battery'
    return f'{label} {one(0)}' + (f' (threshold {d[2]}%)' if t in {0x08, 0x0A} else '')


def _dec_codec(rx: bytes) -> str:
    return f'codec {_name(CODECS, rx[2])}'


def _dec_upscaling(rx: bytes) -> str:
    return f'{_name(UPSCALING, rx[2])}: {_name(UPSCALING_STATUS, rx[3])}'


def _dec_string(rx: bytes) -> str:
    return rx[3:3 + rx[2]].decode('utf-8', 'replace')


def _dec_devinfo(rx: bytes) -> str:
    if rx[1] == 0x03:
        return f'series {_name(SERIES, rx[2])}, color {rx[3]:#04x}'
    return _dec_string(rx)


def _dec_peri_caps(rx: bytes) -> str:
    return (f'max paired {rx[2]}, max connected {rx[3]}, '
            f'file transfer in multi-connection {_name(PERI_RESULT_FT, rx[4])}')


def _dec_peri_list(rx: bytes) -> str:
    cod = rx[1] in {0x02, 0x04}
    n, i, out = rx[2], 3, []
    for _ in range(n):
        addr, status = rx[i:i + 17].decode('ascii'), rx[i + 17]
        i += 18
        extra = ''
        if cod:
            extra = f'  CoD {int.from_bytes(rx[i:i + 3], "big"):06x}'
            i += 3
        dev = rx[i + 1:i + 1 + rx[i]].decode('utf-8', 'replace')
        i += 1 + rx[i]
        connected = f'connected (slot {status})' if status else 'not connected'
        out.append(f'{addr}  {connected}  {dev}{extra}')
    if i + 1 != len(rx):
        msg = 'Length does not match the device count.'
        raise CommandError(msg)
    out.append(f'playback: slot {rx[i]}')
    return '\n'.join(out)


def _dec_ncasm(rx: bytes, *, v1: bool) -> str:
    t = rx[1]
    if v1:
        fields = NCASM_V1_FIELDS[t]
        pairs = zip(fields, rx[2:], strict=False)
        return f'type {t:#04x}: ' + ' '.join(f'{k}={b:#04x}' for k, b in pairs)
    fields = NCASM_FIELDS[t]
    if len(rx) != 4 + len(fields):
        msg = f'Expected {4 + len(fields)} bytes.'
        raise CommandError(msg)
    parts = [
        f'{k}={_name(NCASM_ENUMS[k], b) if k in NCASM_ENUMS else b}'
        for k, b in zip(fields, rx[4:], strict=True)
    ]
    changed = 'changed' if rx[2] else 'changing'
    on = 'on' if rx[3] else 'off'
    return f'type {t:#04x} {changed}, {on}: {" ".join(parts)}'


def _dec_ncasm_caps(rx: bytes) -> str:
    n = rx[2]
    if len(rx) == 3 + 4 * n:
        groups = zip(*[iter(rx[3:])] * 4, strict=True)
        return '; '.join(f'{_name(NCASM_ENUMS["asm_mode"], m)}: level {lo}..{hi} step {st}'
                         for m, lo, hi, st in groups)
    return f'type {rx[1]:#04x}: {rx[2:].hex(" ")}'


def _eq_presets(rx: bytes, i: int) -> tuple[list[str], int] | None:
    if i >= len(rx):
        return None
    presets: list[str] = []
    for _ in range(rx[i]):
        if i + 2 >= len(rx) or rx[i + 2] > 0x80 or i + 3 + rx[i + 2] > len(rx):
            return None
        pid, ln = rx[i + 1], rx[i + 2]
        label = rx[i + 3:i + 3 + ln].decode('utf-8', 'replace')
        presets.append(f'{pid:02x} {_name(EQ_PRESETS, pid)}' + (f' "{label}"' if label else ''))
        i += 2 + ln
    return presets, i


def _dec_eq_cap(rx: bytes, *, v1: bool) -> str:
    t = rx[1]
    if t == (0x02 if v1 else 0x01):
        return f'EBB range {_s8(rx[2])}..{_s8(rx[3])}'
    bands, steps = rx[2], rx[3]
    out = f'{bands} bands, {steps} level steps (displayed = wire - {(steps - 1) // 2})'
    if t == 0x31 and not v1:
        return out
    i = 5 if t == 0x03 and not v1 else 4
    parsed = _eq_presets(rx, i)
    # Some ULT devices include the ULT2 additional step byte even when the capability reply is
    # tagged type 0x00. The preset count then sits one byte later.
    if parsed is None and i == 4:
        alt = _eq_presets(rx, 5)
        if alt is not None:
            parsed, i = alt, 5
    if i == 5:
        out += f', ULT2 additional step {rx[4]}'
    return out + '\npresets: ' + (', '.join(parsed[0]) if parsed else rx[i:].hex(' '))


def _parse_eq_param(rx: bytes, *, v1: bool) -> tuple[int | None, int | None, list[int]]:
    t = rx[1]
    if t == 0x31 and not v1:
        return None, None, list(rx[3:3 + rx[2]])
    # Some ULT devices send the ULT-mode layout (preset, mode, count, levels) even when the reply
    # is tagged type 0x00; the plain layout then does not consume the whole payload.
    ult = len(rx) > 4 and len(rx) == 5 + rx[4]
    if not v1 and (t in {0x03, 0x05} or (ult and len(rx) != 4 + rx[3])):
        return rx[2], rx[3], list(rx[5:5 + rx[4]])
    return rx[2], None, list(rx[4:4 + rx[3]])


def _dec_eq_param(rx: bytes, *, v1: bool) -> str:
    if rx[1] == (0x02 if v1 else 0x01):
        return f'EBB level {_s8(rx[2])}'
    preset, ult, levels = _parse_eq_param(rx, v1=v1)
    out = '' if preset is None else f'preset {_name(EQ_PRESETS, preset)}, '
    out += '' if ult is None else f'ULT {_name(ULT, ult)}, '
    return out + f'wire levels {" ".join(map(str, levels))}'


def _parse_eq_ext(rx: bytes) -> list[tuple[int, int]]:
    return [(rx[i], int.from_bytes(rx[i + 1:i + 3], 'big')) for i in range(3, 3 + 3 * rx[2], 3)]


def _dec_eq_ext(rx: bytes) -> str:
    parts = ('Clear Bass' if (k, v) == (0x10, 1) else f'{v} {EQ_BAND_INFO.get(k, f"({k:#04x})")}'
             for k, v in _parse_eq_ext(rx))
    return 'bands: ' + ', '.join(parts)


def _dec_stc(rx: bytes) -> str:
    if rx[1] == 0x05:
        return f'speak to chat {"on" if rx[3] else "off"}'
    return f'speak to chat {_onoff(rx[2])}, preview {_onoff(rx[3])}'


def _dec_stc_detail(rx: bytes) -> str:
    t = rx[1]
    if t == 0x05:
        sens, vf, mo = rx[3], ('on' if rx[4] else 'off'), rx[5]
    elif t == 0x02:
        sens, vf, mo = rx[2], _onoff(rx[3]), rx[4]
    else:
        sens, vf, mo = rx[2], None, rx[3]
    out = f'sensitivity {_name(SENSITIVITY, sens)}, mode-out {_name(MODE_OUT, mo)}'
    return out + ('' if vf is None else f', voice focus {vf}')


def _dec_vg(rx: bytes) -> str:
    t = rx[1]
    if t in {0x20, 0x21}:
        return f'guidance volume {_s8(rx[2]):+d}'
    out = f'type {t:#04x}: {_onoff(rx[2])}'
    return out + (f', language {_name(LANGUAGES, rx[3])}' if len(rx) > 3 else '')


def _dec_presets(rx: bytes) -> str:
    return 'keys: ' + ', '.join(_name(PRESETS, p) for p in rx[3:3 + rx[2]])


def _dec_key_functions(rx: bytes) -> str:
    n, i, out = rx[2], 3, []
    for _ in range(n):
        preset, k = rx[i], rx[i + 1]
        pairs = rx[i + 2:i + 2 + 2 * k]
        i += 2 + 2 * k
        mapped = ', '.join(f'action {a:#04x} -> function {fn:#04x}'
                           for a, fn in zip(pairs[::2], pairs[1::2], strict=True))
        out.append(f'preset {_name(PRESETS, preset)}: ' + mapped)
    return '\n'.join(out)


def _dec_apo(rx: bytes) -> str:
    cur, last = (rx[3], rx[4]) if rx[0] == 0xF7 else (rx[2], rx[3])
    return f'auto power off {_name(APO, cur)} (last selected time {_name(APO, last)})'


def _dec_toggle(feature: str, prefix: bytes, values: ValueSpec, rx: bytes) -> str:
    rest = bytes(rx[len(prefix):])
    names = _TOGGLE_RET.get(feature) or {_as_bytes(v): k for k, v in values.items()}
    return f'{feature}: {names.get(rest, rest.hex(" ") or "(empty)")}'
