"""
Protocol constants and enumeration tables for the Sony MDR (``Tandem``) protocol.

Everything here is derived from the documentation in the ``sony-headphones-protocol`` project. That
documentation was read from the Sound Connect app, not from hardware. The values are unverified
against real devices. Names map a readable string to the byte value sent on the wire.
"""
from __future__ import annotations

from typing import Final

__all__ = ('ACK', 'APO', 'CHARGING', 'CODECS', 'DATA_TYPE', 'ENABLE', 'END', 'EQ_BAND_INFO',
           'EQ_PRESETS', 'ESC', 'GAIA_SERVICE_UUID', 'LANGUAGES', 'LARGE_DATA_MDR', 'MODE_OUT',
           'NA_SENSITIVITY', 'NCASM_ENUMS', 'NCASM_FIELDS', 'NCASM_V1_FIELDS', 'NC_CYCLES',
           'NC_VALUES', 'OFF_ON', 'ON_OFF', 'PERI_ACTIONS', 'PERI_RESULT_FT', 'PRESETS',
           'RACE_SERVICE_UUID', 'RESET_RESULT', 'SENSITIVITY', 'SERIES', 'SERVICE_UUIDS', 'START',
           'TABLE_OF', 'ULT', 'UPSCALING', 'UPSCALING_STATUS', 'V1_ON_OFF', 'VOICE_ASSISTANTS')

START: Final = 0x3E
"""Start-of-frame marker.

:meta hide-value:
"""
END: Final = 0x3C
"""End-of-frame marker.

:meta hide-value:
"""
ESC: Final = 0x3D
"""Escape byte; the next byte is sent with bit 4 cleared.

:meta hide-value:
"""
ACK: Final = 0x01
"""Acknowledgement data type.

:meta hide-value:
"""

DATA_TYPE: Final = {1: 0x0C, 2: 0x0E}
"""Command table number to the data type byte (``DATA_MDR`` / ``DATA_MDR_NO2``)."""
TABLE_OF: Final = {v: k for k, v in DATA_TYPE.items()}
"""Inverse of :py:data:`DATA_TYPE`: data type byte to command table number."""
LARGE_DATA_MDR: Final = 0x2C
"""Data type for a large-data frame on table 1, used by ``UPDT_TRANSFER_DATA``.

:meta hide-value:
"""

SERVICE_UUIDS: Final = (('956C7B26-D49A-4BA8-B03F-B17D393CB6E2', 2),
                        ('96CC203E-5068-46AD-B32D-E316F5E069BA', 1))
"""
RFCOMM service UUIDs paired with the protocol generation each selects.

The app tries v2 first. A device advertising both is treated as v2.
"""
GAIA_SERVICE_UUID: Final = '7B265B0E-2232-4D45-BEF4-BB8AE62F813D'
"""RFCOMM service UUID of the CSR GAIA interface, a separate channel from MDR.

:meta hide-value:
"""
RACE_SERVICE_UUID: Final = '8901DFA8-5C7E-4D8F-9F0C-C2B70683F5F0'
"""RFCOMM service UUID of the Airoha RACE interface, a separate channel from MDR.

:meta hide-value:
"""

ON_OFF: Final = {'on': 0x00, 'off': 0x01}
"""``OnOffSettingValue`` / ``EnableDisable``, where ``on`` is ``0x00`` (inverted)."""
V1_ON_OFF: Final = {'on': 0x01, 'off': 0x00}
"""v1 on and off values. These are not inverted."""
ENABLE: Final = {'enable': 0x00, 'disable': 0x01}
"""``EnableDisable`` value, where ``enable`` is ``0x00`` (inverted)."""

LANGUAGES: Final = {
    'undefined': 0x00,
    'english': 0x01,
    'french': 0x02,
    'german': 0x03,
    'spanish': 0x04,
    'italian': 0x05,
    'portuguese': 0x06,
    'dutch': 0x07,
    'swedish': 0x08,
    'finnish': 0x09,
    'russian': 0x0A,
    'japanese': 0x0B,
    'simplified_chinese': 0x0C,
    'brazilian_portuguese': 0x0D,
    'traditional_chinese': 0x0E,
    'korean': 0x0F,
    'turkish': 0x10,
    'chinese': 0xF0,
}
"""Voice-guidance and display languages (``DisplayLanguage``)."""
PRESETS: Final = {
    'ambient_sound_control': 0x00,
    'volume_control': 0x10,
    'playback_control': 0x20,
    'track_control': 0x21,
    'playback_control_voice_assistant_limitation': 0x22,
    'voice_recognition': 0x30,
    'google_assist': 0x31,
    'amazon_alexa': 0x32,
    'tencent_xiaowei': 0x33,
    'ms': 0x34,
    'ambient_sound_control_quick_access': 0x35,
    'quick_access': 0x36,
    'tencent_xiaowei_q_msc': 0x37,
    'teams': 0x38,
    'ambient_sound_control_mic': 0x45,
    'listening_mode_quick_access': 0x46,
    'ambient_sound_control_listening_mode': 0x47,
    'chat_mix': 0x70,
    'custom1': 0x71,
    'custom2': 0x72,
    'no_function': 0xFF,
}
"""Assignable-key functions for the NC/AMB button."""
PERI_ACTIONS: Final = {'disconnect': 0x00, 'connect': 0x01, 'unpair': 0x02}
"""Multipoint connection-control actions."""
RESET_RESULT: Final = {
    0: 'success',
    1: 'error: left earbud not connected',
    2: 'error: right earbud not connected'
}
"""Result codes of a reset notification."""

CHARGING: Final = {
    'not charging': 0x00,
    'charging': 0x01,
    'unknown': 0x02,
    'charged': 0x03,
    'unknown ': 0xF0
}
"""Battery charging state (v1 ``UNKNOWN`` is ``0xF0``, v2 ``UNKNOWN`` is ``0x02``)."""
CODECS: Final = {
    'unsettled': 0x00,
    'SBC': 0x01,
    'AAC': 0x02,
    'LDAC': 0x10,
    'aptX': 0x20,
    'aptX HD': 0x21,
    'LC3': 0x30,
    'other': 0xFF
}
"""Audio codec identifiers."""
UPSCALING: Final = {'DSEE HX': 0x00, 'DSEE': 0x01, 'DSEE HX AI': 0x02, 'DSEE Ultimate': 0x03}
"""Audio upscaling effect types."""
UPSCALING_STATUS: Final = {'off': 0x00, 'valid': 0x01, 'invalid': 0x02}
"""Audio upscaling effect status."""
SERIES: Final = {
    'none': 0x00,
    'extra bass': 0x10,
    'ULT power sound': 0x11,
    'hear': 0x20,
    'premium': 0x30,
    'sports': 0x40,
    'casual': 0x50,
    'LinkBuds': 0x60,
    'neckband': 0x70,
    'linkpod': 0x80,
    'gaming': 0x90
}
"""Device product series."""
APO: Final = {
    '5min': 0x00,
    '30min': 0x01,
    '60min': 0x02,
    '180min': 0x03,
    '15min': 0x04,
    'when-removed': 0x10,
    'off': 0x11
}
"""Auto power off elements (v1 has no 15 minute element)."""
VOICE_ASSISTANTS: Final = {
    'voice_recognition': 0x30,
    'google_assistant': 0x31,
    'amazon_alexa': 0x32,
    'tencent_xiaowei': 0x33,
    'sony_voice_assistant': 0x34,
    'no_function': 0xFF
}
"""Voice assistant settings."""

EQ_PRESETS: Final = {
    'off': 0x00,
    'rock': 0x01,
    'pop': 0x02,
    'jazz': 0x03,
    'dance': 0x04,
    'edm': 0x05,
    'r_and_b_hip_hop': 0x06,
    'acoustic': 0x07,
    'bright': 0x10,
    'excited': 0x11,
    'mellow': 0x12,
    'relaxed': 0x13,
    'vocal': 0x14,
    'treble': 0x15,
    'bass': 0x16,
    'speech': 0x17,
    'gaming_eq': 0x20,
    'fps_1': 0x21,
    'fps_2': 0x22,
    'fps_3': 0x23,
    'heavy': 0x30,
    'clear': 0x31,
    'hard': 0x32,
    'soft': 0x33,
    'custom': 0xA0,
    **{
        f'user_setting{i}': 0xA0 + i
        for i in range(1, 6)
    },
    **{
        f'artist_collab{i}': 0xAF + i
        for i in range(1, 13)
    },
    'unspecified': 0xFF,
}
"""Equaliser preset identifiers."""
ULT: Final = {'off': 0x00, 'ult1': 0x01, 'ult2': 0x02}
"""ULT (extra bass) sound-effect modes."""
EQ_BAND_INFO: Final = {0x01: 'Hz', 0x02: 'kHz', 0x21: 'Hz', 0x22: 'kHz'}
"""Equaliser band extended-info unit types."""
SENSITIVITY: Final = {'auto': 0x00, 'high': 0x01, 'low': 0x02}
"""Speak-to-chat detection sensitivity."""
MODE_OUT: Final = {'fast': 0x00, 'mid': 0x01, 'slow': 0x02, 'none': 0x03}
"""Speak-to-chat mode-out time."""
PERI_RESULT_FT: Final = {'possible': 0x00, 'impossible': 0x01}
"""Whether file transfer is possible while multiple devices are connected."""

NC_CYCLES: Final = {
    frozenset(k.split()): v
    for k, v in {
        'nc ambient off': 0x01,
        'nc ambient': 0x02,
        'nc off': 0x03,
        'ambient off': 0x04,
        'nc ncss ambient off': 0x50,
        'nc ncss ambient': 0x51,
        'nc ncss off': 0x52,
        'ncss ambient off': 0x53,
        'nc ncss': 0x54,
        'ncss ambient': 0x55,
        'ncss off': 0x56
    }.items()
}
"""Set of NC/ASM modes to the ``Function`` value that cycles through exactly those modes."""

NCASM_FIELDS: Final = {
    0x01: ('nc',),
    0x11: ('nc', 'asm_mode', 'asm'),
    0x12: ('nc_value', 'asm_mode', 'asm'),
    0x13: ('nc', 'asm_mode', 'level'),
    0x14: ('nc_value', 'asm_mode', 'level'),
    0x15: ('mode', 'nc_value', 'asm_mode', 'level'),
    0x16: ('mode', 'nc_value', 'asm_mode', 'level'),
    0x17: ('mode', 'asm_mode', 'level'),
    0x18: ('mode', 'asm_mode', 'level'),
    0x19: ('mode', 'asm_mode', 'level', 'noise_adaptive', 'na_sensitivity'),
    0x21: ('asm_mode', 'asm'),
    0x22: ('asm_mode', 'level'),
}
"""v2 NCASM field names following the VCS and effect bytes, per inquired type."""
OFF_ON: Final = {'off': 0x00, 'on': 0x01}
"""``NcAsmOnOffValue``. This is not inverted."""
NC_VALUES: Final = {
    'off': 0,
    'on_single': 1,
    'on_dual': 2,
    'auto': 3,
    'auto_single': 4,
    'auto_dual': 5
}
"""Noise-cancelling ``NcValue`` settings."""
NA_SENSITIVITY: Final = {'standard': 0x00, 'high': 0x01, 'low': 0x02}
"""Noise-adaptive sensitivity (NCASM type ``0x19``)."""
NCASM_ENUMS: Final = {
    'nc': OFF_ON,
    'asm': OFF_ON,
    'noise_adaptive': OFF_ON,
    'nc_value': NC_VALUES,
    'mode': {
        'nc': 0,
        'ambient': 1
    },
    'asm_mode': {
        'normal': 0,
        'voice': 1
    },
    'na_sensitivity': NA_SENSITIVITY
}
"""NCASM field name to the enumeration that decodes that field's byte."""
NCASM_V1_FIELDS: Final = {
    0x01: ('nc_setting_type', 'nc'),
    0x02: ('effect', 'nc_setting_type', 'nc_value', 'asm_setting_type', 'asm_id', 'asm_value'),
    0x03: ('effect', 'asm_setting_type', 'asm_id', 'asm_value'),
}
"""v1 NCASM body field names following the type byte, per inquired type."""
