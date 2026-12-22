from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.fota import (
    GaiaError,
    RaceFotaError,
    fota_checksum,
    gaia_vm_upgrade,
    race_fota_update,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from .conftest import ScriptedTransport


def _gaia_frame(vendor: int, command: int, payload: bytes) -> bytes:
    return (bytes((0xFF, 0x01, 0x00, len(payload))) + vendor.to_bytes(2, 'big') +
            command.to_bytes(2, 'big') + payload)


def _gaia_event(vmu_opcode: int, vmu_data: bytes = b'') -> bytes:
    vmu = bytes((vmu_opcode,)) + len(vmu_data).to_bytes(2, 'big') + vmu_data
    return _gaia_frame(0x000A, 0x4003, bytes((0x12,)) + vmu)


def _race_frame(race_id: int, payload: bytes) -> bytes:
    length = 2 + len(payload)
    return (bytes(
        (0x05, 0x5B)) + length.to_bytes(2, 'little') + race_id.to_bytes(2, 'little') + payload)


@pytest.mark.asyncio
async def test_gaia_vm_upgrade_transfers(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        _gaia_event(0x14),
        _gaia_event(0x02),
        _gaia_event(0x03, (4).to_bytes(4, 'big') + (0).to_bytes(4, 'big')),
        _gaia_event(0x12),
    ])
    await gaia_vm_upgrade(transport, b'ABCD')
    vmu_opcodes = [
        f[8] for f in transport.sent if f[0] == 0xFF and f[6:8] == (0x0642).to_bytes(2, 'big')
    ]
    assert 0x04 in vmu_opcodes


@pytest.mark.asyncio
async def test_gaia_vm_upgrade_error(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([_gaia_event(0x14), _gaia_event(0x02), _gaia_event(0x11, b'\x05')])
    with pytest.raises(GaiaError):
        await gaia_vm_upgrade(transport, b'ABCD')


@pytest.mark.asyncio
async def test_gaia_vm_upgrade_full_flow(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        _gaia_event(0x14),
        _gaia_event(0x02),
        _gaia_event(0x03, (4).to_bytes(4, 'big') + (0).to_bytes(4, 'big')),
        _gaia_event(0x55),
        _gaia_event(0x0F),
        _gaia_event(0x12),
    ])
    seen: list[tuple[int, int]] = []
    await gaia_vm_upgrade(transport, b'ABCD', lambda done, total: seen.append((done, total)))
    assert seen == [(4, 4)]
    commit_cfm = [
        f for f in transport.sent
        if f[0] == 0xFF and f[6:8] == (0x0642).to_bytes(2, 'big') and f[8] == 0x10
    ]
    assert len(commit_cfm) == 1


@pytest.mark.asyncio
async def test_gaia_recv_skips_non_event(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        _gaia_frame(0x000A, 0x0642, b''),
        _gaia_event(0x14),
        _gaia_event(0x02),
        _gaia_event(0x12),
    ])
    await gaia_vm_upgrade(transport, b'ABCD')


@pytest.mark.asyncio
async def test_gaia_expect_wrong_opcode(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([_gaia_event(0x02)])
    with pytest.raises(GaiaError, match='Expected GAIA VMU'):
        await gaia_vm_upgrade(transport, b'ABCD')


@pytest.mark.asyncio
async def test_gaia_no_response(make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([])
    with pytest.raises(GaiaError, match='No response'):
        await gaia_vm_upgrade(transport, b'ABCD')


@pytest.mark.asyncio
async def test_gaia_reassembles_partial_packet(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    frame = _gaia_event(0x14)
    transport = make_transport([frame[:10], frame[10:], _gaia_event(0x02), _gaia_event(0x12)])
    await gaia_vm_upgrade(transport, b'ABCD')


def test_fota_checksum_matches_reference() -> None:
    assert fota_checksum(b'\x01') == 0x8C
    assert fota_checksum(b'\x00') == 0x00


@pytest.mark.asyncio
async def test_race_fota_transfers(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    info = b'\x00\x00\x00' + (0x1000).to_bytes(4, 'little') + (0x200).to_bytes(4, 'little')
    transport = make_transport([
        _race_frame(0x1C00, info),
        _race_frame(0x0404, b'\x00'),
        _race_frame(0x0402, b'\x00'),
        _race_frame(0x1C01, b'\x00'),
        _race_frame(0x1C02, b'\x00'),
    ])
    await race_fota_update(transport, b'\x11' * 0x100)
    page_writes = [
        f for f in transport.sent if f[0] == 0x15 and f[4:6] == (0x0402).to_bytes(2, 'little')
    ]
    assert len(page_writes) == 1
    assert page_writes[0][6:9] == bytes((0x00, 0x01, fota_checksum(b'\x11' * 0x100)))
    assert page_writes[0][9:13] == (0x1000).to_bytes(4, 'little')


@pytest.mark.asyncio
async def test_race_status_error(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([_race_frame(0x1C00, b'\x01')])
    with pytest.raises(RaceFotaError):
        await race_fota_update(transport, b'ABCD')


@pytest.mark.asyncio
async def test_race_fota_skips_blank_page_and_reports_progress(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    info = b'\x00\x00\x00' + (0x1000).to_bytes(4, 'little') + (0x200).to_bytes(4, 'little')
    transport = make_transport([
        _race_frame(0x1C00, info),
        _race_frame(0x0404, b'\x00'),
        _race_frame(0x1C01, b'\x00'),
        _race_frame(0x1C02, b'\x00'),
    ])
    seen: list[tuple[int, int]] = []
    await race_fota_update(transport, b'\xff' * 0x100, lambda done, total: seen.append(
        (done, total)))
    assert seen == [(0x100, 0x100)]
    assert [f for f in transport.sent if f[0] == 0x15] == []


@pytest.mark.asyncio
async def test_race_fota_no_response(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([])
    with pytest.raises(RaceFotaError, match='No response'):
        await race_fota_update(transport, b'ABCD')


@pytest.mark.asyncio
async def test_race_recv_skips_wrong_id_and_reassembles(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    info = b'\x00\x00\x00' + (0x1000).to_bytes(4, 'little') + (0x200).to_bytes(4, 'little')
    right = _race_frame(0x1C00, info)
    transport = make_transport([
        _race_frame(0x9999, b'\x00'),
        right[:10],
        right[10:],
        _race_frame(0x0404, b'\x00'),
        _race_frame(0x0402, b'\x00'),
        _race_frame(0x1C01, b'\x00'),
        _race_frame(0x1C02, b'\x00'),
    ])
    await race_fota_update(transport, b'\x11' * 0x100)
