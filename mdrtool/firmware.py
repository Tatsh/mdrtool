"""
Firmware container parsing and the firmware-update lookup.

Two separate files are involved. The ``.bin`` upgrade file is a container with a plaintext header
and an encrypted payload, parsed by :py:func:`parse_container`. The ``info.xml`` lookup file
identifies which firmware to fetch for a device, arrived at by a URL built from two identifiers read
from the headphones (the category and service identifiers, the two path segments of the URL). The
payload of the container is not decrypted here. The body of ``info.xml`` is decrypted by
:py:func:`decrypt_info_xml` with a key the user supplies, and :py:func:`parse_info_xml` reads the
firmware distribution and the localised notices from it.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Literal, NamedTuple
import hashlib
import logging

from Crypto.Cipher import AES, DES3
from defusedxml import ElementTree
import niquests

from .constants import LARGE_DATA_MDR

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from .protocol import Link
    from .typing import UpdateParams

__all__ = ('Distribution', 'FirmwareContainer', 'FirmwareRecord', 'InfoFile',
           'InfoXMLDecryptionError', 'InformationFile', 'MalformedContainerError',
           'TandemFotaError', 'decrypt_info_xml', 'fetch_firmware_binary', 'fetch_info_file',
           'firmware_distribution', 'format_container', 'info_xml_url', 'localized_description',
           'parse_container', 'parse_info_xml', 'parse_update_params', 'read_update_params',
           'tandem_fota_update')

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
_DIGEST_FACTORIES = {'HAS0002': hashlib.md5, 'HAS0003': hashlib.sha1}
_FW_INSTALL_TYPE = 'binary'
_LOCALE_LANGUAGES = {
    'de': 'German',
    'en': 'English',
    'es': 'Spanish',
    'fi': 'Finnish',
    'fr': 'French',
    'it': 'Italian',
    'ja': 'Japanese',
    'ko': 'Korean',
    'nl': 'Dutch',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'sv': 'Swedish',
    'tr': 'Turkish'
}
_TRADITIONAL_CHINESE_REGIONS = {'HK', 'MO', 'TW'}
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


class InfoXMLDecryptionError(Exception):
    """Raised when the ``info.xml`` body cannot be decrypted or its digest does not match."""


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
    """Encrypted body bytes, decrypted by :py:func:`decrypt_info_xml`."""
    @property
    def digest_algorithm(self) -> str:
        """Readable name of the body digest algorithm from the ``daid`` field."""
        return _DIGEST_NAMES.get(self.header.get('daid', ''), 'unknown')

    @property
    def encryption(self) -> str:
        """Readable name of the body encryption from the ``eaid`` field."""
        return _ENCRYPTION_NAMES.get(self.header.get('eaid', ''), 'unknown')


class Distribution(NamedTuple):
    """One downloadable item in an ``info.xml`` apply condition."""

    id_: str
    """Distribution identifier, such as ``FW`` or ``Disclaimer``."""
    install_type: str
    """Install type, such as ``binary`` for firmware or ``notice`` for a disclaimer."""
    uri: str
    """Download URL."""
    mac: str
    """Message authentication code of the item as an ASCII hex string."""
    size: int
    """Size of the item in bytes."""
    version: str
    """Version string of the item."""


class InformationFile(NamedTuple):
    """Parsed contents of a decrypted ``info.xml`` body."""

    version: str
    """Format version of the file."""
    last_update: str
    """Last-update timestamp of the file."""
    distributions: tuple[Distribution, ...]
    """Every distribution across all apply conditions, in document order."""
    descriptions: Mapping[str, str]
    """Notice text by Sony language name, such as ``English`` or ``Chinese(Simplified)``."""
    default_language: str
    """Language name to fall back to when no localised notice matches."""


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


async def read_update_params(link: Link, inquired_type: int = 0x10) -> UpdateParams:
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
    return parse_update_params(await link.request(1, bytes((0x36, inquired_type))))


async def tandem_fota_update(link: Link,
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
    authentication code is the file digest as an ASCII hex string, computed here from ``data``.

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
    await link.request(1, b'\x32\x10')
    _require_result(await link.request(1, b'\x38\x11\x01', timeout=20.0), command=0x01)
    start_cmd = (bytes((0x38, 0x12, 0x03)) + fw + bytes((0x00, 0x01)) + name + bytes(
        (mac_type_byte, mac_len)) + mac)
    reply = await link.request(1, start_cmd, timeout=150.0)
    if reply[2] != 0x03:
        msg = 'No START_TRANSFER reply from the headphones.'
        raise TandemFotaError(msg)
    if reply[3] not in {0x00, _RESULT_FILE_PRESENT}:
        raise TandemFotaError(_TANDEM_RESULTS.get(reply[3], f'result {reply[3]:#04x}'))
    if reply[3] != _RESULT_FILE_PRESENT:
        max_packet = int.from_bytes(reply[4:8], 'big')
        await _transfer(link, data, int.from_bytes(reply[8:12], 'big'), max_packet, progress)
    _require_result(await link.request(1, b'\x38\x11\x04', timeout=20.0), command=0x04)
    execute = bytes((0x38, 0x13, 0x06)) + fw + bytes((0x01,)) + name
    reply = await link.request(1, execute, timeout=20.0)
    if reply[3] != 0x00:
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


def _require_result(reply: bytes, *, command: int) -> None:
    if reply[2] != command:
        msg = f'Unexpected reply to Tandem FOTA command {command:#04x}.'
        raise TandemFotaError(msg)
    if reply[3] != 0x00:
        raise TandemFotaError(_TANDEM_RESULTS.get(reply[3], f'result {reply[3]:#04x}'))


async def _transfer(link: Link, data: bytes, offset: int, max_packet: int,
                    progress: Callable[[int, int], None] | None) -> None:
    if max_packet <= 0:
        msg = 'The headphones reported a zero maximum packet size.'
        raise TandemFotaError(msg)
    total = len(data)
    while offset < total:
        chunk = data[offset:offset + max_packet]
        payload = bytes((0x3E, 0x12)) + offset.to_bytes(4, 'big') + len(chunk).to_bytes(4, 'big') \
            + chunk
        await link.send(1, payload, retries=3, ack_timeout=5.0, data_type=LARGE_DATA_MDR)
        offset += len(chunk)
        if progress is not None:
            progress(offset, total)


async def fetch_info_file(url: str, *, timeout: float = 30.0) -> InfoFile:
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
    async with niquests.AsyncSession() as session:
        response = await session.get(url, timeout=timeout)
    response.raise_for_status()
    content = response.content or b''
    head, _, body = content.partition(b'\r\n\r\n' if b'\r\n\r\n' in content else b'\n\n')
    header = {}
    for line in head.decode('utf-8', 'replace').splitlines():
        key, sep, value = line.partition(':')
        if sep:
            header[key.strip()] = value.strip()
    return InfoFile(header, body)


async def fetch_firmware_binary(uri: str, *, timeout: float = 120.0) -> bytes:
    """
    Download a firmware distribution.

    Parameters
    ----------
    uri : str
        The distribution URL.
    timeout : float
        Request timeout in seconds.

    Returns
    -------
    bytes
        The downloaded file contents.
    """
    async with niquests.AsyncSession() as session:
        response = await session.get(uri, timeout=timeout)
    response.raise_for_status()
    return response.content or b''


def decrypt_info_xml(info: InfoFile, keys: Mapping[str, bytes | None],
                     params: UpdateParams) -> bytes:
    """
    Decrypt the body of an ``info.xml`` file and verify its digest.

    The ``eaid`` header field selects the cipher: ``ENC0003`` is AES, ``ENC0002`` is 3DES, both in
    ECB mode with zero padding, and ``ENC0001`` is plaintext. When the ``daid`` field requests a
    digest, the decrypted body is verified against the ``digest`` header field.

    Parameters
    ----------
    info : InfoFile
        A fetched ``info.xml`` file.
    keys : Mapping[str, bytes | None]
        The decryption key for each ``eaid``, with the AES key under ``ENC0003`` and the 3DES key
        under ``ENC0002``. The cipher's key is required for AES and 3DES, ignored for plaintext.
    params : UpdateParams
        The category and service identifiers, part of the digest input.

    Returns
    -------
    bytes
        The decrypted ``info.xml`` body.

    Raises
    ------
    InfoXMLDecryptionError
        When the key is absent for an encrypted body, the encryption is unsupported, or the digest
        does not match (most often a wrong key).
    """
    eaid = info.header.get('eaid', 'ENC0001')
    match eaid:
        case 'ENC0003':
            aes_key = _require_key(keys.get('ENC0003'), info)
            body = AES.new(aes_key, AES.MODE_ECB).decrypt(info.body).rstrip(b'\x00')
        case 'ENC0002':
            des3_key = _require_key(keys.get('ENC0002'), info)
            body = DES3.new(des3_key, DES3.MODE_ECB).decrypt(info.body).rstrip(b'\x00')
        case 'ENC0001':
            body = info.body
        case _:
            msg = f'Unsupported info.xml encryption {eaid!r}.'
            raise InfoXMLDecryptionError(msg)
    _verify_info_digest(info, body, params)
    return body


def _require_key(key: bytes | None, info: InfoFile) -> bytes:
    if key is None:
        msg = f'A key is required to decrypt the {info.encryption} info.xml body.'
        raise InfoXMLDecryptionError(msg)
    return key


def _verify_info_digest(info: InfoFile, body: bytes, params: UpdateParams) -> None:
    factory = _DIGEST_FACTORIES.get(info.header.get('daid', ''))
    if factory is None:
        return
    inner = factory(body, usedforsecurity=False).hexdigest().encode('ascii')
    digest_input = inner + params['service_id'].encode() + params['category_id'].encode()
    computed = factory(digest_input, usedforsecurity=False).hexdigest()
    if computed != info.header.get('digest', ''):
        msg = 'The info.xml digest does not match. The key is most likely wrong.'
        raise InfoXMLDecryptionError(msg)


def parse_info_xml(body: bytes) -> InformationFile:
    """
    Parse a decrypted ``info.xml`` body.

    Parameters
    ----------
    body : bytes
        The decrypted ``info.xml`` body.

    Returns
    -------
    InformationFile
        The distributions and localised notices from every apply condition.

    Raises
    ------
    MalformedContainerError
        When the body is not well-formed XML.
    """
    try:
        root = ElementTree.fromstring(body)
    except ElementTree.ParseError as e:
        msg = f'The info.xml body is not well-formed XML: {e}'
        raise MalformedContainerError(msg) from e
    distributions = tuple(
        Distribution(id_=node.get('ID', ''),
                     install_type=node.get('InstallType', ''),
                     uri=node.get('URI', ''),
                     mac=node.get('MAC', ''),
                     size=int(node.get('Size', '0')),
                     version=node.get('Version', '')) for node in root.iter('Distribution'))
    descriptions = {node.get('Lang', ''): (node.text or '') for node in root.iter('Description')}
    container = next(iter(root.iter('Descriptions')), None)
    default_language = container.get('DefaultLang',
                                     'English') if container is not None else 'English'
    return InformationFile(version=root.get('Version', ''),
                           last_update=root.get('LastUpdate', ''),
                           distributions=distributions,
                           descriptions=descriptions,
                           default_language=default_language)


def firmware_distribution(info: InformationFile) -> Distribution:
    """
    Find the firmware distribution in a parsed ``info.xml``.

    Parameters
    ----------
    info : InformationFile
        A parsed ``info.xml``.

    Returns
    -------
    Distribution
        The first distribution with a ``binary`` install type.

    Raises
    ------
    MalformedContainerError
        When no firmware distribution is present.
    """
    for distribution in info.distributions:
        if distribution.install_type == _FW_INSTALL_TYPE:
            return distribution
    msg = 'The info.xml has no firmware distribution.'
    raise MalformedContainerError(msg)


def localized_description(info: InformationFile, locale: str) -> str:
    """
    Select the notice text for a POSIX locale.

    Parameters
    ----------
    info : InformationFile
        A parsed ``info.xml``.
    locale : str
        A POSIX locale such as ``fr_FR.UTF-8`` or ``zh_TW``.

    Returns
    -------
    str
        The notice text for the locale, or the default-language text when none matches, or an empty
        string when neither is present.
    """
    language = _language_from_locale(locale)
    return info.descriptions.get(language) or info.descriptions.get(info.default_language, '')


def _language_from_locale(locale: str) -> str:
    base = locale.partition('.')[0].partition('@')[0].replace('-', '_')
    primary, _, rest = base.partition('_')
    region = rest.partition('_')[0].upper()
    if primary.lower() == 'zh':
        if region in _TRADITIONAL_CHINESE_REGIONS or 'Hant' in base:
            return 'Chinese(Traditional)'
        return 'Chinese(Simplified)'
    if primary.lower() == 'pt' and region == 'BR':
        return 'Brazilian'
    return _LOCALE_LANGUAGES.get(primary.lower(), '')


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
