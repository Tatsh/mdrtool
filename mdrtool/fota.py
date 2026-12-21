"""
Firmware-over-the-air transfer drivers for the non-MDR update stacks.

The Sony app updates firmware over three different stacks. Tandem FOTA runs over the MDR link and
lives in :py:mod:`mdrtool.firmware`. The other two run over their own RFCOMM services and are driven
here: CSR GAIA (the VM upgrade sequence) and Airoha RACE (MediaTek chips). Each driver speaks its
own framing directly over a :py:class:`~mdrtool.transport.Transport`, so it reuses the backend
abstraction without the MDR frame layer. None of these sequences is verified against hardware.

The RACE driver stops before writing flash: the documentation does not provide the ``0x0402``
STORAGE_PAGE_PROGRAM CRC-8 polynomial or the partition addressing, and sending wrong data during
flashing could damage the device, so :py:func:`race_fota_update` raises :py:class:`RaceFotaError`
after the read-only inquiry rather than guessing.
"""
from __future__ import annotations

from typing import TYPE_CHECKING
import logging

if TYPE_CHECKING:
    from collections.abc import Callable

    from .transport import Transport

__all__ = ('GaiaError', 'RaceFotaError', 'gaia_vm_upgrade', 'race_fota_update')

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
_RACE_TYPE_COMMAND = 0x5A
_RACE_MIN_LEN = 6
_RACE_STATUS_OFFSET = 6
_RACE_ID_INQUIRY_FOTA = 0x1C00
_RACE_ID_GET_VERSION = 0x1C07


class GaiaError(Exception):
    """Raised when the CSR GAIA VM upgrade fails."""


class RaceFotaError(Exception):
    """Raised when the Airoha RACE firmware transfer cannot proceed."""


def gaia_vm_upgrade(transport: Transport,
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
    transport.send(_gaia_encode(_GAIA_VENDOR_CSR, _GAIA_CMD_VM_CONNECT))
    _gaia_send_vmu(transport, _VMU_SYNC_REQ, data[-_FILE_ID_LEN:])
    _gaia_expect(transport, buf, _VMU_SYNC_CFM)
    _gaia_send_vmu(transport, _VMU_START_REQ)
    _gaia_expect(transport, buf, _VMU_START_CFM)
    _gaia_send_vmu(transport, _VMU_START_DATA_REQ)
    while True:
        opcode, payload = _gaia_recv_vmu(transport, buf)
        match opcode:
            case _ if opcode == _VMU_DATA_BYTES_REQ:
                want = int.from_bytes(payload[0:4], 'big')
                offset = int.from_bytes(payload[4:8], 'big')
                _gaia_send_data(transport, data, offset, want, progress)
            case _ if opcode == _VMU_COMMIT_REQ:
                _gaia_send_vmu(transport, _VMU_COMMIT_CFM, b'\x00')
            case _ if opcode == _VMU_COMPLETE_IND:
                _gaia_send_vmu(transport, _VMU_IN_PROGRESS_RES, b'\x00')
                return
            case _ if opcode == _VMU_ERROR_WARN_IND:
                msg = f'GAIA reported an error: {payload.hex(" ")}.'
                raise GaiaError(msg)
            case _:
                _gaia_send_vmu(transport, _VMU_IS_VALIDATION_DONE_REQ)
                _gaia_send_vmu(transport, _VMU_TRANSFER_COMPLETE_RES, b'\x00')


def race_fota_update(transport: Transport,
                     data: bytes,
                     progress: Callable[[int, int], None] | None = None) -> None:
    """
    Begin an Airoha RACE firmware transfer, stopping before any flash write.

    The read-only inquiry commands are sent and acknowledged. Flash programming is then refused
    because the information needed to do it safely lives in native Airoha libraries that are absent
    from the decompiled app.

    Parameters
    ----------
    transport : Transport
        A transport connected to the RACE RFCOMM service.
    data : bytes
        Full firmware image.
    progress : Callable[[int, int], None] | None
        Unused. Present for a common driver signature.

    Raises
    ------
    RaceFotaError
        Always, after the inquiry, because flash programming is not implementable from the
        documentation.
    """
    buf = bytearray()
    transport.send(_race_encode(_RACE_ID_INQUIRY_FOTA))
    _race_recv(transport, buf, _RACE_ID_INQUIRY_FOTA)
    transport.send(_race_encode(_RACE_ID_GET_VERSION))
    _race_recv(transport, buf, _RACE_ID_GET_VERSION)
    msg = ('RACE flash programming is not implemented. The STORAGE_PAGE_PROGRAM (0x0402) CRC-8 '
           'and partition addressing live in the native Airoha FOTA libraries, which are absent '
           'from the decompiled app, so a correct write cannot be derived and a wrong write could '
           'damage the device. The read-only inquiry succeeded.')
    raise RaceFotaError(msg)


def _gaia_encode(vendor: int, command: int, payload: bytes = b'') -> bytes:
    if len(payload) > _GAIA_MAX_PAYLOAD:
        msg = f'GAIA payload is too long ({len(payload)} > {_GAIA_MAX_PAYLOAD}).'
        raise GaiaError(msg)
    return (bytes((_GAIA_SOF, _GAIA_VERSION, 0x00, len(payload))) + vendor.to_bytes(2, 'big') +
            command.to_bytes(2, 'big') + payload)


def _gaia_read(transport: Transport, buf: bytearray) -> tuple[int, int, bytes]:
    while True:
        if len(buf) >= _GAIA_HEADER_LEN and buf[0] == _GAIA_SOF:
            total = _GAIA_HEADER_LEN + buf[3]
            if len(buf) >= total:
                packet = bytes(buf[:total])
                del buf[:total]
                return (int.from_bytes(packet[4:6], 'big'), int.from_bytes(
                    packet[6:8], 'big'), packet[_GAIA_HEADER_LEN:total])
        chunk = transport.recv(1024, 5.0)
        if not chunk:
            msg = 'No response from the GAIA interface.'
            raise GaiaError(msg)
        buf += chunk


def _gaia_recv_vmu(transport: Transport, buf: bytearray) -> tuple[int, bytes]:
    while True:
        _vendor, command, payload = _gaia_read(transport, buf)
        if command == _GAIA_CMD_EVENT and payload and payload[0] == _GAIA_EVENT_VMU:
            vmu = payload[1:]
            length = int.from_bytes(vmu[1:3], 'big')
            return vmu[0], vmu[3:3 + length]


def _gaia_send_vmu(transport: Transport, opcode: int, data: bytes = b'') -> None:
    vmu = bytes((opcode,)) + len(data).to_bytes(2, 'big') + data
    transport.send(_gaia_encode(_GAIA_VENDOR_CSR, _GAIA_CMD_VM_CONTROL, vmu))


def _gaia_expect(transport: Transport, buf: bytearray, opcode: int) -> bytes:
    received, payload = _gaia_recv_vmu(transport, buf)
    if received != opcode:
        msg = f'Expected GAIA VMU opcode {opcode:#04x}, received {received:#04x}.'
        raise GaiaError(msg)
    return payload


def _gaia_send_data(transport: Transport, data: bytes, offset: int, want: int,
                    progress: Callable[[int, int], None] | None) -> None:
    end = min(offset + want, len(data))
    pos = offset
    while pos < end:
        chunk = data[pos:pos + _VMU_DATA_MAX]
        last = 0x01 if pos + len(chunk) >= len(data) else 0x00
        _gaia_send_vmu(transport, _VMU_DATA, bytes((last,)) + chunk)
        pos += len(chunk)
        if progress is not None:
            progress(min(pos, len(data)), len(data))


def _race_encode(race_id: int, payload: bytes = b'') -> bytes:
    length = 2 + len(payload)
    return (bytes((_RACE_HEADER, _RACE_TYPE_COMMAND)) + length.to_bytes(2, 'little') +
            race_id.to_bytes(2, 'little') + payload)


def _race_recv(transport: Transport, buf: bytearray, race_id: int) -> bytes:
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
        chunk = transport.recv(2000, 5.0)
        if not chunk:
            msg = 'No response from the RACE interface.'
            raise RaceFotaError(msg)
        buf += chunk
