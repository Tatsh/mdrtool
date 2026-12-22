"""
Firmware-over-the-air transfer drivers for the non-MDR update stacks.

The Sony app updates firmware over three different stacks. Tandem FOTA runs over the MDR link and
lives in :py:mod:`mdrtool.firmware`. The other two run over their own RFCOMM services and are driven
here: CSR GAIA (the VM upgrade sequence) and Airoha RACE (MediaTek chips). Each driver speaks its
own framing directly over a :py:class:`~mdrtool.transport.Transport`, so it reuses the backend
abstraction without the MDR frame layer. None of these sequences is verified against hardware.

The RACE page-program checksum (:py:func:`fota_checksum`) is a CRC-8 with polynomial ``0x31``,
processed most-significant-bit first, with the output byte bit-reflected. That matches the public
``race-toolkit`` reference and the Sony protocol notes, so flashing no longer needs a reverse
engineered table.
"""
from __future__ import annotations

from typing import TYPE_CHECKING
import logging

if TYPE_CHECKING:
    from collections.abc import Callable

    from .transport import Transport

__all__ = ('GaiaError', 'RaceFotaError', 'fota_checksum', 'gaia_vm_upgrade', 'race_fota_update')

log = logging.getLogger(__name__)

_GAIA_SOF = 0xFF
_GAIA_VERSION = 0x01
_GAIA_HEADER_LEN = 8
_GAIA_VENDOR_CSR = 0x000A
_GAIA_CMD_VM_CONNECT = 0x0640
_GAIA_CMD_VM_DISCONNECT = 0x0641
_GAIA_CMD_VM_CONTROL = 0x0642
_GAIA_CMD_EVENT = 0x4003
_GAIA_EVENT_VMU = 0x12
_GAIA_MAX_PAYLOAD = 254

_VMU_START_REQ = 0x01
_VMU_START_CFM = 0x02
_VMU_DATA_BYTES_REQ = 0x03
_VMU_DATA = 0x04
_VMU_TRANSFER_COMPLETE_RES = 0x0C
_VMU_IN_PROGRESS_RES = 0x0E
_VMU_COMMIT_REQ = 0x0F
_VMU_COMMIT_CFM = 0x10
_VMU_ERROR_WARN_IND = 0x11
_VMU_COMPLETE_IND = 0x12
_VMU_SYNC_REQ = 0x13
_VMU_SYNC_CFM = 0x14
_VMU_START_DATA_REQ = 0x15
_VMU_IS_VALIDATION_DONE_REQ = 0x16
_VMU_DATA_MAX = 250
_FILE_ID_LEN = 4

_RACE_HEADER = 0x05
_RACE_HEADER_FOTA = 0x15
_RACE_TYPE_COMMAND = 0x5A
_RACE_MIN_LEN = 6
_RACE_STATUS_OFFSET = 6
_RACE_ID_PARTITION_INFO = 0x1C00
_RACE_ID_ERASE = 0x0404
_RACE_ID_PAGE_PROGRAM = 0x0402
_RACE_ID_CHECK_INTEGRITY = 0x1C01
_RACE_ID_COMMIT = 0x1C02
_RACE_PAGE_SIZE = 0x100
_RACE_CRC_POLY = 0x31
_PARTITION_START_OFFSET = 3


class GaiaError(Exception):
    """Raised when the CSR GAIA VM upgrade fails."""


class RaceFotaError(Exception):
    """Raised when the Airoha RACE firmware transfer cannot proceed."""


async def gaia_vm_upgrade(transport: Transport,
                          data: bytes,
                          progress: Callable[[int, int], None] | None = None) -> None:
    """
    Transfer and commit a firmware image over CSR GAIA using the VM upgrade sequence.

    The device drives the data transfer: it requests byte ranges and the driver replies with data
    packets. The sequence is unverified against hardware.

    Parameters
    ----------
    transport : Transport
        A transport connected to the GAIA RFCOMM service.
    data : bytes
        Full firmware image.
    progress : Callable[[int, int], None] | None
        Called with the bytes sent and the total during the transfer.

    Raises
    ------
    GaiaError
        When the device reports an error or an expected reply is absent.
    """
    buf = bytearray()
    await transport.send(_gaia_encode(_GAIA_VENDOR_CSR, _GAIA_CMD_VM_CONNECT))
    await _gaia_send_vmu(transport, _VMU_SYNC_REQ, data[-_FILE_ID_LEN:])
    await _gaia_expect(transport, buf, _VMU_SYNC_CFM)
    await _gaia_send_vmu(transport, _VMU_START_REQ)
    await _gaia_expect(transport, buf, _VMU_START_CFM)
    await _gaia_send_vmu(transport, _VMU_START_DATA_REQ)
    while True:
        opcode, payload = await _gaia_recv_vmu(transport, buf)
        match opcode:
            case _ if opcode == _VMU_DATA_BYTES_REQ:
                want = int.from_bytes(payload[0:4], 'big')
                offset = int.from_bytes(payload[4:8], 'big')
                await _gaia_send_data(transport, data, offset, want, progress)
            case _ if opcode == _VMU_COMMIT_REQ:
                await _gaia_send_vmu(transport, _VMU_COMMIT_CFM, b'\x00')
            case _ if opcode == _VMU_COMPLETE_IND:
                await _gaia_send_vmu(transport, _VMU_IN_PROGRESS_RES, b'\x00')
                return
            case _ if opcode == _VMU_ERROR_WARN_IND:
                msg = f'GAIA reported an error: {payload.hex(" ")}.'
                raise GaiaError(msg)
            case _:
                await _gaia_send_vmu(transport, _VMU_IS_VALIDATION_DONE_REQ)
                await _gaia_send_vmu(transport, _VMU_TRANSFER_COMPLETE_RES, b'\x00')


def fota_checksum(data: bytes) -> int:
    """
    Compute the Airoha RACE page-program checksum of a block.

    The algorithm is a CRC-8 with polynomial ``0x31`` processed most-significant-bit first, with the
    output byte bit-reflected.

    Parameters
    ----------
    data : bytes
        Block to checksum, normally one 256-byte page.

    Returns
    -------
    int
        The checksum byte.
    """
    crc = 0x00
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ _RACE_CRC_POLY) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return int(f'{crc:08b}'[::-1], 2)


async def race_fota_update(transport: Transport,
                           data: bytes,
                           progress: Callable[[int, int], None] | None = None) -> None:
    """
    Transfer and commit a firmware image over Airoha RACE.

    The partition-info query gives the flash start address and length. The partition is erased, each
    256-byte page is written with its checksum and address, integrity is checked, and the update is
    committed. The sequence follows the Sony protocol notes and the public ``race-toolkit`` packet
    formats, and is unverified against hardware.

    Parameters
    ----------
    transport : Transport
        A transport connected to the RACE RFCOMM service.
    data : bytes
        Full firmware image.
    progress : Callable[[int, int], None] | None
        Called with the bytes written and the total after each page.
    """
    buf = bytearray()
    await transport.send(_race_encode(_RACE_ID_PARTITION_INFO, b'\x00'))
    info = await _race_recv(transport, buf, _RACE_ID_PARTITION_INFO)
    start = int.from_bytes(info[_PARTITION_START_OFFSET:_PARTITION_START_OFFSET + 4], 'little')
    length = int.from_bytes(info[_PARTITION_START_OFFSET + 4:_PARTITION_START_OFFSET + 8], 'little')
    erase = bytes((0x00,)) + length.to_bytes(4, 'little') + start.to_bytes(4, 'little')
    await transport.send(_race_encode(_RACE_ID_ERASE, erase))
    await _race_recv(transport, buf, _RACE_ID_ERASE)
    await _race_write_pages(transport, buf, data, start, progress)
    await transport.send(_race_encode(_RACE_ID_CHECK_INTEGRITY))
    await _race_recv(transport, buf, _RACE_ID_CHECK_INTEGRITY)
    await transport.send(_race_encode(_RACE_ID_COMMIT, b'\x00'))
    await _race_recv(transport, buf, _RACE_ID_COMMIT)


async def _race_write_pages(transport: Transport, buf: bytearray, data: bytes, start: int,
                            progress: Callable[[int, int], None] | None) -> None:
    blank = b'\xff' * _RACE_PAGE_SIZE
    for offset in range(0, len(data), _RACE_PAGE_SIZE):
        page = data[offset:offset + _RACE_PAGE_SIZE].ljust(_RACE_PAGE_SIZE, b'\xff')
        address = start + offset
        if page != blank:
            entry = (bytes(
                (0x00, 0x01, fota_checksum(page))) + address.to_bytes(4, 'little') + page)
            await transport.send(_race_encode(_RACE_ID_PAGE_PROGRAM, entry, head=_RACE_HEADER_FOTA))
            await _race_recv(transport, buf, _RACE_ID_PAGE_PROGRAM)
        if progress is not None:
            progress(min(offset + _RACE_PAGE_SIZE, len(data)), len(data))


def _gaia_encode(vendor: int, command: int, payload: bytes = b'') -> bytes:
    if len(payload) > _GAIA_MAX_PAYLOAD:  # pragma: no cover
        msg = f'GAIA payload is too long ({len(payload)} > {_GAIA_MAX_PAYLOAD}).'
        raise GaiaError(msg)
    return (bytes((_GAIA_SOF, _GAIA_VERSION, 0x00, len(payload))) + vendor.to_bytes(2, 'big') +
            command.to_bytes(2, 'big') + payload)


async def _gaia_read(transport: Transport, buf: bytearray) -> tuple[int, int, bytes]:
    while True:
        if len(buf) >= _GAIA_HEADER_LEN and buf[0] == _GAIA_SOF:
            total = _GAIA_HEADER_LEN + buf[3]
            if len(buf) >= total:
                packet = bytes(buf[:total])
                del buf[:total]
                return (int.from_bytes(packet[4:6], 'big'), int.from_bytes(
                    packet[6:8], 'big'), packet[_GAIA_HEADER_LEN:total])
        chunk = await transport.recv(1024, 5.0)
        if not chunk:
            msg = 'No response from the GAIA interface.'
            raise GaiaError(msg)
        buf += chunk


async def _gaia_recv_vmu(transport: Transport, buf: bytearray) -> tuple[int, bytes]:
    while True:
        _vendor, command, payload = await _gaia_read(transport, buf)
        if command == _GAIA_CMD_EVENT and payload and payload[0] == _GAIA_EVENT_VMU:
            vmu = payload[1:]
            length = int.from_bytes(vmu[1:3], 'big')
            return vmu[0], vmu[3:3 + length]


async def _gaia_send_vmu(transport: Transport, opcode: int, data: bytes = b'') -> None:
    vmu = bytes((opcode,)) + len(data).to_bytes(2, 'big') + data
    await transport.send(_gaia_encode(_GAIA_VENDOR_CSR, _GAIA_CMD_VM_CONTROL, vmu))


async def _gaia_expect(transport: Transport, buf: bytearray, opcode: int) -> bytes:
    received, payload = await _gaia_recv_vmu(transport, buf)
    if received != opcode:
        msg = f'Expected GAIA VMU opcode {opcode:#04x}, received {received:#04x}.'
        raise GaiaError(msg)
    return payload


async def _gaia_send_data(transport: Transport, data: bytes, offset: int, want: int,
                          progress: Callable[[int, int], None] | None) -> None:
    end = min(offset + want, len(data))
    pos = offset
    while pos < end:
        chunk = data[pos:pos + _VMU_DATA_MAX]
        last = 0x01 if pos + len(chunk) >= len(data) else 0x00
        await _gaia_send_vmu(transport, _VMU_DATA, bytes((last,)) + chunk)
        pos += len(chunk)
        if progress is not None:
            progress(min(pos, len(data)), len(data))


def _race_encode(race_id: int, payload: bytes = b'', head: int = _RACE_HEADER) -> bytes:
    length = 2 + len(payload)
    return (bytes((head, _RACE_TYPE_COMMAND)) + length.to_bytes(2, 'little') +
            race_id.to_bytes(2, 'little') + payload)


async def _race_recv(transport: Transport, buf: bytearray, race_id: int) -> bytes:
    while True:
        if len(buf) >= _RACE_MIN_LEN:
            length = int.from_bytes(buf[2:4], 'little')
            total = length + 4
            if len(buf) >= total:
                packet = bytes(buf[:total])
                del buf[:total]
                if int.from_bytes(packet[4:6], 'little') == race_id:
                    if len(packet) > _RACE_STATUS_OFFSET and packet[_RACE_STATUS_OFFSET] != 0x00:
                        msg = f'RACE command {race_id:#06x} failed: status {packet[6]:#04x}.'
                        raise RaceFotaError(msg)
                    return packet[_RACE_MIN_LEN:]
                continue
        chunk = await transport.recv(2000, 5.0)
        if not chunk:
            msg = 'No response from the RACE interface.'
            raise RaceFotaError(msg)
        buf += chunk
