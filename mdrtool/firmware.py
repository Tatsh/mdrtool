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

from typing import TYPE_CHECKING, NamedTuple
import logging

import requests

if TYPE_CHECKING:
    from collections.abc import Mapping

    from .protocol import Link
    from .typing import UpdateParams

__all__ = ('FirmwareContainer', 'FirmwareRecord', 'InfoFile', 'InfoXMLDecryptionError',
           'MalformedContainerError', 'decrypt_info_xml', 'fetch_info_file', 'format_container',
           'info_xml_url', 'parse_container', 'parse_update_params', 'read_update_params')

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


class MalformedContainerError(ValueError):
    """Raised when a firmware container cannot be parsed."""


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
