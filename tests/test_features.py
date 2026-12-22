from __future__ import annotations

import pytest

from mdrtool.features import (
    BACKUP_ITEMS,
    CommandError,
    Request,
    build,
    decode_functions,
    decode_protocol,
    fill_clear_bass,
    query,
)


@pytest.mark.parametrize(('req', 'expected'), [
    (Request(feature='eq', action='preset', preset=0x01), [(1, bytes.fromhex('58 00 01 00'))]),
    (Request(feature='eq', action='bands',
             levels=(1, 0, -1)), [(1, bytes.fromhex('58 00 a0 03 06 05 04'))]),
    (Request(feature='eq', action='ebb', level=-5), [(1, bytes.fromhex('58 01 fb'))]),
    (Request(feature='ncasm', state='nc'), [(1, bytes.fromhex('68 17 01 01 00 00 00'))]),
    (Request(feature='ncasm', state='off'), [(1, bytes.fromhex('68 17 01 00 00 00 00'))]),
    (Request(feature='speak-to-chat', action='on'), [(1, bytes.fromhex('f8 0c 00 01'))]),
    (Request(feature='multipoint', action='connect',
             target=b'AA:BB:CC:DD:EE:FF'), [(2, b'\x3c\x00\x01AA:BB:CC:DD:EE:FF')]),
    (Request(feature='voice-guidance', action='language',
             language=0x0B), [(2, bytes.fromhex('48 02 00 0b'))]),
    (Request(feature='nc-amb-button', action='set',
             presets=(0x00, 0x10)), [(1, bytes.fromhex('f8 03 02 00 10'))]),
    (Request(feature='auto-power-off', element='30min'), [(1, bytes.fromhex('28 04 01 01'))]),
    (Request(feature='dsee', action='auto'), [(1, bytes.fromhex('e8 01 01'))]),
    (Request(feature='power-off'), [(1, bytes.fromhex('24 03 01'))]),
    (Request(feature='power-off', v1=True), [(1, bytes.fromhex('22 00 01'))]),
    (Request(feature='reset', factory=True), [(1, bytes.fromhex('f8 09 01'))]),
    (Request(feature='raw', raw_table=1, payload_hex=('f6', '0c')), [(1, bytes.fromhex('f6 0c'))]),
])
def test_build_payloads(req: Request, expected: list[tuple[int, bytes]]) -> None:
    assert build(req) == expected


def test_build_ncasm_ambient_needs_level() -> None:
    with pytest.raises(CommandError):
        build(Request(feature='ncasm', state='ambient'))


def test_build_nc_amb_cycle_unknown_modes() -> None:
    with pytest.raises(CommandError):
        build(Request(feature='nc-amb-button', action='cycle', modes=('nc', 'nc')))


@pytest.mark.asyncio
async def test_fill_clear_bass_reads_from_device() -> None:
    replies = {
        bytes((0x50, 0x00, 0x01)): b'\x51\x00\x05\x0b',
        bytes((0x56, 0x00)): b'\x57\x00\xa0\x03\x05\x05\x05',
        bytes((0x5a, 0x00)): b'\x5b\x00\x01\x10\x00\x01',
    }

    async def request(_table: int, payload: bytes) -> bytes:
        return replies[payload]

    filled = await fill_clear_bass(request, Request(feature='eq', action='clear-bass', level=3))
    assert (filled.steps, filled.index, filled.bands) == (0x0b, 0, (0, 0, 0))
    assert build(filled) == [(1, bytes.fromhex('58 00 a0 03 08 05 05'))]


@pytest.mark.asyncio
async def test_fill_clear_bass_without_band() -> None:
    replies = {
        bytes((0x50, 0x00, 0x01)): b'\x51\x00\x05\x0b',
        bytes((0x56, 0x00)): b'\x57\x00\xa0\x03\x05\x05\x05',
        bytes((0x5a, 0x00)): b'\x5b\x00\x00',
    }

    async def request(_table: int, payload: bytes) -> bytes:
        return replies[payload]

    with pytest.raises(CommandError):
        await fill_clear_bass(request, Request(feature='eq', action='clear-bass', level=3))


def test_build_toggle_rejects_unknown_action() -> None:
    with pytest.raises(CommandError):
        build(Request(feature='dsee', action='nonsense'))


def test_build_voice_guidance_volume_out_of_range() -> None:
    with pytest.raises(CommandError):
        build(Request(feature='voice-guidance', action='volume', level=5))


@pytest.mark.parametrize(('req', 'payload'), [
    (Request(feature='codec'), b'\x12\x02'),
    (Request(feature='codec', v1=True), b'\x18\x00'),
    (Request(feature='battery', which='single'), b'\x22\x00'),
    (Request(feature='battery', which='case'), b'\x22\x02'),
])
def test_query_payloads(req: Request, payload: bytes) -> None:
    queries = query(req)
    assert len(queries) == 1
    assert queries[0][1] == payload


def test_query_empty_for_setting_command() -> None:
    assert query(Request(feature='power-off')) == []


@pytest.mark.parametrize(('req', 'reply', 'expected'), [
    (Request(feature='codec'), b'\x13\x02\x02', 'codec AAC'),
    (Request(feature='battery', which='single'), b'\x23\x01\x5a\x01\x50\x00',
     'left 90% charging, right 80% not charging'),
    (Request(feature='battery', which='case'), b'\x23\x02\x4b\x03', 'case 75% charged'),
    (Request(feature='dsee-indicator'), b'\x13\x03\x00\x01', 'DSEE HX: valid'),
    (Request(feature='auto-power-off', element='get'), b'\x27\x04\x01\x01',
     'auto power off 30min (last selected time 30min)'),
    (Request(feature='device-info', action='model'), b'\x05\x01\x03ABC', 'ABC'),
    (Request(feature='device-info',
             action='series'), b'\x05\x03\x10\x01', 'series extra bass, color 0x01'),
    (Request(feature='speak-to-chat',
             action='get'), b'\xf7\x0c\x00\x01', 'speak to chat on, preview off'),
    (Request(feature='speak-to-chat',
             action='detail-get'), b'\xfb\x0c\x01\x00', 'sensitivity high, mode-out fast'),
    (Request(feature='voice-guidance',
             action='get'), b'\x47\x02\x00\x0b', 'type 0x02: on, language japanese'),
    (Request(feature='nc-amb-button',
             action='get'), b'\xf7\x03\x02\x00\x10', 'keys: ambient_sound_control, volume_control'),
    (Request(feature='ncasm', state='get'), b'\x67\x17\x01\x01\x00\x00\x0a',
     'type 0x17 changed, on: mode=nc asm_mode=normal level=10'),
    (Request(feature='ncasm',
             state='caps'), b'\x61\x17\x01\x00\x00\x14\x01', 'normal: level 0..20 step 1'),
    (Request(feature='multipoint', action='caps'), b'\x31\x00\x04\x02\x00',
     'max paired 4, max connected 2, file transfer in multi-connection possible'),
    (Request(feature='dsee', action='get'), b'\xe7\x01\x01', 'dsee: auto'),
])
def test_reply_decoders(req: Request, reply: bytes, expected: str) -> None:
    assert query(req)[0][2](reply) == expected


@pytest.mark.parametrize('req', [
    Request(feature='multipoint', action='pairing', state='on'),
    Request(feature='multipoint', action='switch', target=b'AA:BB:CC:DD:EE:FF'),
    Request(feature='multipoint', action='handover', state='on'),
    Request(feature='speak-to-chat', action='detail'),
    Request(feature='speak-to-chat', action='on', v1=True),
    Request(feature='voice-guidance', action='on'),
    Request(feature='eq', action='preset', preset=0x31, inquired_type=0x03),
    Request(feature='auto-power-off', element='when-removed'),
    Request(feature='nc-amb-button', action='cycle', modes=('nc', 'ambient', 'off')),
    Request(feature='dsee', action='auto', v1=True),
    Request(feature='pause-when-removed', action='on', v1=True),
])
def test_build_more_branches(req: Request) -> None:
    messages = build(req)
    assert messages
    assert all(isinstance(table, int) and isinstance(payload, bytes) for table, payload in messages)


def test_decode_protocol_v2() -> None:
    assert decode_protocol(b'\x01\x00\x00\x00\x00\x01\x00\x01') == (
        'v2 protocol 00000001, table 1 on, table 2 off')


def test_decode_protocol_v1() -> None:
    assert decode_protocol(b'\x01\x00\x00\x01') == 'v1 protocol 0001'


def test_decode_functions() -> None:
    assert decode_functions(b'\x07\x00\x02\x10\x20') == '10 20'


@pytest.mark.parametrize(('req', 'expected'), [
    (Request(feature='ncasm', state='nc', v1=True,
             inquired_type=0x01), [(1, bytes.fromhex('68 01 00 01'))]),
    (Request(feature='ncasm', state='nc', v1=True), [(1, bytes.fromhex('68 02 11 02 02 01 00 00'))
                                                     ]),
    (Request(feature='ncasm', state='nc', v1=True,
             inquired_type=0x03), [(1, bytes.fromhex('68 03 11 01 00 00'))]),
    (Request(feature='eq', action='bands', levels=(0,),
             v1=True), [(1, bytes.fromhex('58 01 ff 01 05'))]),
    (Request(feature='eq', action='bands', levels=(0,),
             inquired_type=0x31), [(1, bytes.fromhex('58 31 01 05'))]),
    (Request(feature='eq', action='bands', levels=(0,),
             inquired_type=0x03), [(1, bytes.fromhex('58 03 a0 00 01 05'))]),
    (Request(feature='dsee', action='auto', inquired_type=0x0b), [(1, bytes.fromhex('e8 0b 01'))]),
    (Request(feature='multipoint', action='connect', v1=True,
             target=b'AA:BB:CC:DD:EE:FF'), [(2, b'\x3c\x01\x00\x01AA:BB:CC:DD:EE:FF')]),
    (Request(feature='speak-to-chat', action='detail',
             v1=True), [(1, bytes.fromhex('fc 05 00 00 00 00'))]),
    (Request(feature='speak-to-chat', action='detail',
             inquired_type=0x02), [(1, bytes.fromhex('fc 02 00 01 00'))]),
    (Request(feature='auto-power-off', element='30min',
             v1=True), [(1, bytes.fromhex('f8 04 01 01 01'))]),
])
def test_build_more_payloads(req: Request, expected: list[tuple[int, bytes]]) -> None:
    assert build(req) == expected


@pytest.mark.parametrize('req', [
    Request(feature='asc', action='start', v1=True),
    Request(feature='auto-standby', action='on', v1=True),
    Request(feature='eq', action='bands', levels=(100,)),
    Request(feature='ncasm', state='ambient', v1=True),
    Request(feature='ncasm', state='nc', v1=True, inquired_type=0x04),
    Request(feature='ncasm', state='nc', inquired_type=0x99),
    Request(feature='does-not-exist'),
    Request(feature='multipoint', action='nonsense'),
    Request(feature='nc-amb-button', action='cycle', v1=True, modes=('nc', 'ambient', 'off')),
    Request(feature='nc-amb-button'),
    Request(feature='eq', action='ebb'),
    Request(feature='eq', action='clear-bass'),
    Request(feature='eq', action='nonsense'),
    Request(feature='auto-power-off', element='15min', v1=True),
])
def test_build_error_paths(req: Request) -> None:
    with pytest.raises(CommandError):
        build(req)


def test_query_display_fw_v1_rejected() -> None:
    with pytest.raises(CommandError):
        query(Request(feature='device-info', action='display-fw', v1=True))


@pytest.mark.parametrize(('req', 'length'), [
    (Request(feature='battery', which='single', v1=True), 1),
    (Request(feature='device-info', action='functions', v1=True), 1),
    (Request(feature='eq', action='get', inquired_type=0x01), 2),
    (Request(feature='device-info', action='display-fw'), 1),
])
def test_query_lengths(req: Request, length: int) -> None:
    assert len(query(req)) == length


@pytest.mark.parametrize(('req', 'reply', 'idx', 'expected'), [
    (Request(feature='multipoint', action='list'), bytes([0x37, 0x00, 0x01]) +
     b'AA:BB:CC:DD:EE:FF' + bytes([0x01, 0x03]) + b'ABC' + bytes([0x00]), 0,
     'AA:BB:CC:DD:EE:FF  connected (slot 1)  ABC\nplayback: slot 0'),
    (Request(feature='multipoint', action='list'), bytes([0x37, 0x02, 0x01]) +
     b'AA:BB:CC:DD:EE:FF' + bytes([0x01, 0x12, 0x34, 0x56, 0x03]) + b'ABC' + bytes([0x00]), 0,
     'AA:BB:CC:DD:EE:FF  connected (slot 1)  ABC  CoD 123456\nplayback: slot 0'),
    (Request(feature='ncasm', state='get',
             v1=True), bytes([0x67, 0x02, 0x11, 0x02, 0x02, 0x01, 0x00, 0x05]), 0,
     ('type 0x02: effect=0x11 nc_setting_type=0x02 nc_value=0x02 asm_setting_type=0x01 '
      'asm_id=0x00 asm_value=0x05')),
    (Request(feature='ncasm', state='caps'), bytes([0x61, 0x17, 0x02, 0x00, 0x01
                                                    ]), 0, 'type 0x17: 02 00 01'),
    (Request(feature='eq', action='get', inquired_type=0x01), bytes([0x51, 0x01, 0x05, 0x0b
                                                                     ]), 0, 'EBB range 5..11'),
    (Request(feature='eq', action='get'), bytes([0x51, 0x00, 0x05, 0x0b, 0x01, 0xa0, 0x03]) +
     b'abc', 0, '5 bands, 11 level steps (displayed = wire - 5)\npresets: a0 custom "abc"'),
    (Request(feature='eq', action='get', inquired_type=0x31), bytes(
        [0x51, 0x31, 0x05, 0x0b]), 0, '5 bands, 11 level steps (displayed = wire - 5)'),
    (Request(feature='eq', action='get',
             inquired_type=0x03), bytes([0x51, 0x03, 0x05, 0x0b, 0x02, 0x01, 0xa0, 0x00]), 0,
     '5 bands, 11 level steps (displayed = wire - 5), ULT2 additional step 2\npresets: a0 custom'),
    (Request(feature='eq', action='get', inquired_type=0x31), bytes([0x57, 0x31, 0x02, 0x05, 0x05
                                                                     ]), 1, 'wire levels 5 5'),
    (Request(feature='eq', action='get', inquired_type=0x03),
     bytes([0x57, 0x03, 0xa0, 0x01, 0x02, 0x05, 0x05]), 1, ('preset custom, ULT ult1, '
                                                            'wire levels 5 5')),
    (Request(feature='eq', action='get', inquired_type=0x01), bytes([0x57, 0x01, 0xfb
                                                                     ]), 1, 'EBB level -5'),
    (Request(feature='eq', action='get',
             inquired_type=0x03), bytes([0x5b, 0x03, 0x02, 0x10, 0x00, 0x01, 0x20, 0x00, 0x05
                                         ]), 2, 'bands: Clear Bass, 5 (0x20)'),
    (Request(feature='eq', action='get'),
     bytes.fromhex('510006150a0c000010001100120013001400150016001700a000a100a200'), 0,
     ('6 bands, 21 level steps (displayed = wire - 10), ULT2 additional step 10\npresets: 00 off, '
      '10 bright, 11 excited, 12 mellow, 13 relaxed, 14 vocal, 15 treble, 16 bass, 17 speech, '
      'a0 custom, a1 user_setting1, a2 user_setting2')),
    (Request(feature='eq', action='get'), bytes.fromhex('5100050b'), 0,
     '5 bands, 11 level steps (displayed = wire - 5)\npresets: '),
    (Request(feature='eq', action='get'), bytes.fromhex('57000002060a0a0a0a0a0a'), 1,
     'preset off, ULT ult2, wire levels 10 10 10 10 10 10'),
    (Request(feature='eq',
             action='get'), bytes.fromhex('5700a0020505'), 1, 'preset custom, wire levels 5 5'),
    (Request(feature='speak-to-chat', action='get', v1=True), bytes([0xf7, 0x05, 0x00, 0x01
                                                                     ]), 0, 'speak to chat on'),
    (Request(feature='speak-to-chat', action='detail-get',
             v1=True), bytes([0xfb, 0x05, 0x00, 0x01, 0x01, 0x00
                              ]), 0, 'sensitivity high, mode-out fast, voice focus on'),
    (Request(feature='speak-to-chat', action='detail-get', inquired_type=0x02),
     bytes([0xfb, 0x02, 0x01, 0x00, 0x00]), 0, 'sensitivity high, mode-out fast, voice focus on'),
    (Request(feature='voice-guidance', action='get', inquired_type=0x20), bytes(
        [0x47, 0x20, 0xfe]), 0, 'guidance volume -2'),
    (Request(feature='nc-amb-button',
             action='functions'), bytes([0xfb, 0x03, 0x01, 0xa0, 0x01, 0x01, 0x02
                                         ]), 0, 'preset 0xa0: action 0x01 -> function 0x02'),
])
def test_more_reply_decoders(req: Request, reply: bytes, idx: int, expected: str) -> None:
    assert query(req)[idx][2](reply) == expected


@pytest.mark.parametrize(('req', 'reply', 'idx'), [
    (Request(feature='multipoint', action='list'), bytes([0x37, 0x00, 0x01]) +
     b'AA:BB:CC:DD:EE:FF' + bytes([0x01, 0x03]) + b'ABC' + bytes([0x00, 0x00]), 0),
    (Request(feature='ncasm', state='get'), bytes([0x67, 0x17, 0x01, 0x01]), 0),
])
def test_reply_decoder_errors(req: Request, reply: bytes, idx: int) -> None:
    with pytest.raises(CommandError):
        query(req)[idx][2](reply)


def test_backup_items_include_round_trip_toggles() -> None:
    assert BACKUP_ITEMS['dsee'] == (1, 0xE6, 0x01)
    assert BACKUP_ITEMS['connection-priority'] == (1, 0xE6, 0x00)
    assert BACKUP_ITEMS['battery-safe-mode'] == (1, 0x26, 0x0B)
    assert 'safe-listening' not in BACKUP_ITEMS
