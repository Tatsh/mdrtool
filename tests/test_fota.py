from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.fota import GaiaError, RaceFotaError, gaia_vm_upgrade, race_fota_update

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


def test_gaia_vm_upgrade_transfers(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([
        _gaia_event(0x14),
        _gaia_event(0x02),
        _gaia_event(0x03, (4).to_bytes(4, 'big') + (0).to_bytes(4, 'big')),
        _gaia_event(0x12),
    ])
    gaia_vm_upgrade(transport, b'ABCD')
    vmu_opcodes = [
        f[8] for f in transport.sent if f[0] == 0xFF and f[6:8] == (0x0642).to_bytes(2, 'big')
    ]
    assert 0x04 in vmu_opcodes


def test_gaia_vm_upgrade_error(make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([_gaia_event(0x14), _gaia_event(0x02), _gaia_event(0x11, b'\x05')])
    with pytest.raises(GaiaError):
        gaia_vm_upgrade(transport, b'ABCD')


def test_race_fota_refuses_flash_write(
        make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([_race_frame(0x1C00, b'\x00'), _race_frame(0x1C07, b'\x00')])
    with pytest.raises(RaceFotaError, match='flash programming'):
        race_fota_update(transport, b'ABCD')


def test_race_status_error(make_transport: Callable[[list[bytes]], ScriptedTransport]) -> None:
    transport = make_transport([_race_frame(0x1C00, b'\x01')])
    with pytest.raises(RaceFotaError):
        race_fota_update(transport, b'ABCD')
