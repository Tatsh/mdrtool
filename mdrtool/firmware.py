"""
Firmware container parsing and the firmware-update lookup.

Two separate files are involved. The ``.bin`` upgrade file is a container with a plaintext header
and an encrypted payload, parsed by :py:func:`parse_container`. The ``info.xml`` lookup file
identifies which firmware to fetch for a device, reached at a URL built from two identifiers read
from the headphones (the category and service identifiers, the two path segments of the URL).
Neither the payload of the container nor the body of ``info.xml`` is decrypted here. The decryption
keys are in the Sony app and are not reproduced. :py:func:`decrypt_info_xml` raises
:py:class:`NotImplementedError`.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Literal, NamedTuple
import hashlib
import logging

import requests

from .constants import LARGE_DATA_MDR

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from .protocol import Link
    from .typing import UpdateParams

__all__ = ('FirmwareContainer', 'FirmwareRecord', 'InfoFile', 'InfoXMLDecryptionError',
           'MalformedContainerError', 'TandemFotaError', 'decrypt_info_xml', 'fetch_info_file',
           'format_container', 'info_xml_url', 'parse_container', 'parse_update_params',
           'read_update_params', 'tandem_fota_update')

log = logging.getLogger(__name__)

_SIGNATURE_LENGTH = 0x20
_HEADER_START = 0x100
_MAX_TAG = 0xFF
_PADDING = 0xFF
_TAG_LABEL = 0x13
_TAG_SEGMENTS = 0x12
_TAG_DIGESTS = 0x14
_SEGMENT_COLUMNS = 3
_INFO_URL = 'https://info.update.sony.net/{category_id}/{service_id}/info/info.xml'
_ENCRYPTION_NAMES = {'ENC0001': 'none', 'ENC0002': '3DES', 'ENC0003': 'AES'}
_DIGEST_NAMES = {'HAS0001': 'none', 'HAS0002': 'MD5', 'HAS0003': 'SHA-1'}
_MAC_TYPES: dict[str, tuple[int, int]] = {
    'none': (0x00, 0x00),
    'md5': (0x01, 0x20),
    'sha1': (0x02, 0x28)
}
_STRING_MAX = 128
_TANDEM_RESULTS = {
    0x00: 'OK',
    0x01: 'error (other)',
    0x02: 'error (illegal state)',
    0x03: 'error (illegal arguments)',
    0x04: 'no data transfer needed',
    0x05: 'error (firmware transfer incomplete)',
    0x06: 'error (needs power cable and enough battery)',
    0x07: 'error (temperature too high)'
}
_RESULT_FILE_PRESENT = 0x04


class MalformedContainerError(ValueError):
    """Raised when a firmware container cannot be parsed."""


class TandemFotaError(Exception):
    """Raised when the Tandem FOTA firmware transfer fails."""


class InfoXMLDecryptionError(NotImplementedError):
    """Raised because ``info.xml`` body decryption is not implemented."""


class FirmwareRecord(NamedTuple):
    """One tag, length, and value record in a container header."""

    offset: int
    """Byte offset of the record within the file."""
    tag: int
    """Record tag."""
    value: bytes
    """Record value."""


class FirmwareContainer(NamedTuple):
    """Parsed plaintext structure of a firmware ``.bin`` file."""

    signature: bytes
    """The signature or hash block at the start of the file."""
    records: tuple[FirmwareRecord, ...]
    """Header records in file order."""
    payload_offset: int
    """Byte offset where the encrypted payload begins."""
    total_size: int
    """Total file size in bytes."""
    @property
    def payload_size(self) -> int:
        """Size of the encrypted payload in bytes."""
        return self.total_size - self.payload_offset


class InfoFile(NamedTuple):
    """An ``info.xml`` lookup file split into its header and body."""

    header: Mapping[str, str]
    """Key-value header fields."""
    body: bytes
    """Encrypted body bytes. Decryption is not implemented."""
    @property
    def digest_algorithm(self) -> str:
        """Readable name of the body digest algorithm from the ``daid`` field."""
        return _DIGEST_NAMES.get(self.header.get('daid', ''), 'unknown')

    @property
    def encryption(self) -> str:
        """Readable name of the body encryption from the ``eaid`` field."""
        return _ENCRYPTION_NAMES.get(self.header.get('eaid', ''), 'unknown')


def parse_container(data: bytes) -> FirmwareContainer:
    """
    Parse the plaintext header of a firmware ``.bin`` file.

    The encrypted payload is located but never read. End of header is detected by the first tag
    above ``0xFF`` or a record that would run past the end of the file. This detection is a
    heuristic, not a documented terminator.

    Parameters
    ----------
    data : bytes
        Full contents of the ``.bin`` file.

    Returns
    -------
    FirmwareContainer
        The signature block, header records, and payload location.

    Raises
    ------
    MalformedContainerError
        When the file is too short for a signature block and a header.
    """
    if len(data) < _HEADER_START:
        msg = f'File is too short to be a firmware container ({len(data)} bytes).'
        raise MalformedContainerError(msg)
    records: list[FirmwareRecord] = []
    offset = _HEADER_START
    while offset + 4 <= len(data):
        tag = int.from_bytes(data[offset:offset + 2], 'little')
        length = int.from_bytes(data[offset + 2:offset + 4], 'little')
        if tag > _MAX_TAG or offset + 4 + length > len(data):
            break
        records.append(FirmwareRecord(offset, tag, data[offset + 4:offset + 4 + length]))
        offset += 4 + length
        while offset < len(data) and data[offset] == _PADDING:
            offset += 1
    return FirmwareContainer(data[:_SIGNATURE_LENGTH], tuple(records), offset, len(data))


def format_container(container: FirmwareContainer) -> str:
    """
    Render a parsed container as human-readable lines.

    Parameters
    ----------
    container : FirmwareContainer
        A parsed container.

    Returns
    -------
    str
        One line for the signature block, each header record, and the payload location.
    """
    lines = [(f'signature/hash block ({len(container.signature)} bytes): '
              f'{container.signature.hex(" ")}')]
    lines.extend(f'@0x{record.offset:06x} tag=0x{record.tag:02x} len=0x{len(record.value):x}  '
                 f'{_describe_record(record)}' for record in container.records)
    lines.append(f'@0x{container.payload_offset:06x} encrypted payload: '
                 f'{container.payload_size} bytes (not parsed)')
    return '\n'.join(lines)


def info_xml_url(params: UpdateParams) -> str:
    """
    Build the ``info.xml`` lookup URL from firmware-update parameters.

    Parameters
    ----------
    params : UpdateParams
        Parameters that include the category and service identifiers.

    Returns
    -------
    str
        The ``info.xml`` URL.
    """
    return _INFO_URL.format(category_id=params['category_id'], service_id=params['service_id'])


def parse_update_params(rx: bytes) -> UpdateParams:
    """
    Read the category and service identifiers from a ``UPDT_RET_PARAM`` reply.

    Parameters
    ----------
    rx : bytes
        The reply payload, starting with the opcode and inquired type bytes.

    Returns
    -------
    UpdateParams
        The category and service identifiers.

    Raises
    ------
    MalformedContainerError
        When the reply is too short for both identifiers.
    """
    offset = 2
    strings: list[str] = []
    for _ in range(2):
        if offset >= len(rx):
            msg = 'Reply is too short for the category and service identifiers.'
            raise MalformedContainerError(msg)
        length = rx[offset]
        strings.append(rx[offset + 1:offset + 1 + length].decode('utf-8', 'replace'))
        offset += 1 + length
    return {'category_id': strings[0], 'service_id': strings[1]}


def read_update_params(link: Link, inquired_type: int = 0x10) -> UpdateParams:
    """
    Query the headphones for the firmware-update parameters.

    Parameters
    ----------
    link : Link
        Connected link to the headphones.
    inquired_type : int
        ``UpdtInquiredType`` to request. The default ``0x10`` is Tandem FOTA.

    Returns
    -------
    UpdateParams
        The category and service identifiers.
    """
    return parse_update_params(link.request(1, bytes((0x36, inquired_type))))


def tandem_fota_update(link: Link,
                       data: bytes,
                       *,
                       fw_version: str,
                       file_name: str,
                       mac_type: Literal['none', 'md5', 'sha1'] = 'md5',
                       progress: Callable[[int, int], None] | None = None) -> int:
    """
    Transfer and install a firmware image over the MDR link using Tandem FOTA.

    This follows the documented ``UPDT`` Tandem FOTA sequence: enter update mode, start a transfer,
    send the image in ``UPDT_TRANSFER_DATA`` frames, finish, and execute the update. The message
    authentication code is the file digest as an ASCII hex string, computed here from ``data``. The
    sequence is unverified against hardware.

    Parameters
    ----------
    link : Link
        Connected link to the headphones.
    data : bytes
        Full firmware image to transfer.
    fw_version : str
        Firmware version string for the start and execute commands.
    file_name : str
        File name reported to the device.
    mac_type : Literal['none', 'md5', 'sha1']
        Digest algorithm for the message authentication code.
    progress : Callable[[int, int], None] | None
        Called with the bytes sent and the total after each transfer frame.

    Returns
    -------
    int
        The required-time estimate in seconds from the execute step.

    Raises
    ------
    TandemFotaError
        When any step returns an error result or the expected reply is absent.
    """
    mac_type_byte, mac_len = _MAC_TYPES[mac_type]
    mac = _fota_mac(data, mac_type)
    fw, name = _fota_string(fw_version), _fota_string(file_name)
    link.request(1, b'\x32\x10')
    _require_ok(_exchange(link, b'\x38\x11\x01', 20.0), command=0x01)
    start = bytes((0x38, 0x12, 0x03)) + fw + bytes((0x00, 0x01)) + name + bytes(
        (mac_type_byte, mac_len)) + mac
    reply = _find(_exchange(link, start, 150.0), 0x39, 0x12)
    if reply is None or reply[2] != 0x03:
        msg = 'No START_TRANSFER reply from the headphones.'
        raise TandemFotaError(msg)
    if reply[3] != 0x00 and reply[3] != _RESULT_FILE_PRESENT:
        raise TandemFotaError(_TANDEM_RESULTS.get(reply[3], f'result {reply[3]:#04x}'))
    if reply[3] != _RESULT_FILE_PRESENT:
        max_packet = int.from_bytes(reply[4:8], 'big')
        _transfer(link, data, int.from_bytes(reply[8:12], 'big'), max_packet, progress)
    _require_ok(_exchange(link, b'\x38\x11\x04', 20.0), command=0x04)
    execute = bytes((0x38, 0x13, 0x06)) + fw + bytes((0x01,)) + name
    reply = _find(_exchange(link, execute, 20.0), 0x39, 0x13)
    if reply is None or reply[3] != 0x00:
        msg = 'EXECUTE_FW_UPDATE was not accepted.'
        raise TandemFotaError(msg)
    return int.from_bytes(reply[4:6], 'big')


def _fota_mac(data: bytes, mac_type: str) -> bytes:
    if mac_type == 'none':
        return b''
    if mac_type == 'md5':
        digest = hashlib.md5(data, usedforsecurity=False).hexdigest()
    else:
        digest = hashlib.sha1(data, usedforsecurity=False).hexdigest()
    return digest.encode('ascii')


def _fota_string(text: str) -> bytes:
    encoded = text.encode('utf-8')
    if not 1 <= len(encoded) <= _STRING_MAX:
        msg = f'String must be 1 to {_STRING_MAX} bytes: {text!r}.'
        raise TandemFotaError(msg)
    return bytes((len(encoded),)) + encoded


def _exchange(link: Link, payload: bytes, timeout: float) -> list[tuple[int, bytes]]:
    return [*link.send(1, payload), *link.receive(timeout)]


def _find(frames: list[tuple[int, bytes]], opcode: int, type_byte: int) -> bytes | None:
    for table, rx in frames:
        if table == 1 and len(rx) >= 2 and rx[0] == opcode and rx[1] == type_byte:
            return rx
    return None


def _require_ok(frames: list[tuple[int, bytes]], *, command: int) -> None:
    reply = _find(frames, 0x39, 0x11)
    if reply is None or reply[2] != command:
        msg = f'No reply to Tandem FOTA command {command:#04x}.'
        raise TandemFotaError(msg)
    if reply[3] != 0x00:
        raise TandemFotaError(_TANDEM_RESULTS.get(reply[3], f'result {reply[3]:#04x}'))


def _transfer(link: Link, data: bytes, offset: int, max_packet: int,
              progress: Callable[[int, int], None] | None) -> None:
    if max_packet <= 0:
        msg = 'The headphones reported a zero maximum packet size.'
        raise TandemFotaError(msg)
    total = len(data)
    while offset < total:
        chunk = data[offset:offset + max_packet]
        payload = bytes((0x3E, 0x12)) + offset.to_bytes(4, 'big') + len(chunk).to_bytes(4, 'big') \
            + chunk
        link.send(1, payload, retries=3, ack_timeout=5.0, data_type=LARGE_DATA_MDR)
        offset += len(chunk)
        if progress is not None:
            progress(offset, total)


def fetch_info_file(url: str, *, timeout: float = 30.0) -> InfoFile:
    """
    Download an ``info.xml`` file and split it into its header and body.

    The file is a block of ``key:value`` header lines, a blank line, and an encrypted body.

    Parameters
    ----------
    url : str
        The ``info.xml`` URL.
    timeout : float
        Request timeout in seconds.

    Returns
    -------
    InfoFile
        The parsed header and the undecrypted body.
    """
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    head, _, body = response.content.partition(b'\r\n\r\n' if b'\r\n\r\n' in
                                               response.content else b'\n\n')
    header = {}
    for line in head.decode('utf-8', 'replace').splitlines():
        key, sep, value = line.partition(':')
        if sep:
            header[key.strip()] = value.strip()
    return InfoFile(header, body)


def decrypt_info_xml(info: InfoFile) -> bytes:
    """
    Decrypt the body of an ``info.xml`` file.

    Parameters
    ----------
    info : InfoFile
        A fetched ``info.xml`` file.

    Raises
    ------
    InfoXMLDecryptionError
        Always. The decryption keys are in the Sony app and are not reproduced here.
    """
    msg = (f'Decryption of the info.xml body ({info.encryption} encryption, '
           f'{info.digest_algorithm} digest) is not implemented. The keys are in the Sony app.')
    raise InfoXMLDecryptionError(msg)


def _describe_record(record: FirmwareRecord) -> str:
    value = record.value
    match record.tag:
        case _ if record.tag == _TAG_LABEL:
            label = value.split(b'\x00', 1)[0].decode('ascii', 'replace')
            return f'label {label!r}'
        case _ if record.tag == _TAG_SEGMENTS and len(value) >= 4:
            count = int.from_bytes(value[:4], 'little')
            words = [int.from_bytes(value[i:i + 4], 'little') for i in range(4, len(value), 4)]
            usable = len(words) - len(words) % _SEGMENT_COLUMNS
            rows = [
                tuple(words[i:i + _SEGMENT_COLUMNS]) for i in range(0, usable, _SEGMENT_COLUMNS)
            ]
            shown = ' '.join('(' + ','.join(f'0x{w:x}' for w in row) + ')' for row in rows)
            return f'segment table: {count} rows of (addr?,size?,addr?) {shown}'
        case _ if record.tag == _TAG_DIGESTS and len(value) >= 4:
            count = int.from_bytes(value[:4], 'little')
            size = (len(value) - 4) // count if count else 0
            return f'per-segment digests: {count} x {size} bytes, first={value[4:4 + size].hex()}'
        case _:
            return 'value ' + (value.hex(' ') if len(value) <= 16 else value[:16].hex(' ') + ' ...')
