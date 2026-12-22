"""Command-line interface."""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast
import asyncio
import json
import os
import re

from bascom import setup_logging
from bleak.exc import BleakError
from typing_extensions import override
import click
import niquests

from .config import config_path, load_update_params, resolve_keys
from .constants import (
    APO,
    DATA_TYPE,
    EQ_PRESETS,
    GAIA_SERVICE_UUID,
    LANGUAGES,
    NC_VALUES,
    PRESETS,
    RACE_SERVICE_UUID,
    SENSITIVITY,
    ULT,
)
from .features import (
    BACKUP_ITEMS,
    TOGGLES,
    CommandError,
    Request,
    build,
    decode_protocol,
    fill_clear_bass,
    fill_eq,
    query,
)
from .firmware import (
    InfoXMLDecryptionError,
    MalformedContainerError,
    TandemFotaError,
    decrypt_info_xml,
    fetch_firmware_binary,
    fetch_info_file,
    firmware_distribution,
    format_container,
    info_xml_url,
    localized_description,
    parse_container,
    parse_info_xml,
    read_update_params,
    tandem_fota_update,
)
from .fota import GaiaError, RaceFotaError, gaia_vm_upgrade, race_fota_update
from .protocol import Link, encode
from .transport import (
    UnknownBackendError,
    UnsupportedPlatform,
    available_backends,
    default_backend,
    get_backend,
)

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Coroutine, Mapping

    from .firmware import InfoFile
    from .transport import Transport
    from .typing import UpdateParams

__all__ = ('main',)

_ADDRESS_RE = re.compile(
    r'([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}|[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}')
_MODE_OUT = {'fast': 0, 'mid': 1, 'slow': 2, 'none': 3}
_APO_SELECTABLE_MAX = 0x10
_APO_TIMED = tuple(k for k, v in APO.items() if v < _APO_SELECTABLE_MAX)


class _IntBase0(click.ParamType[int]):
    """Integer parameter that accepts decimal, hexadecimal, and octal literals."""
    name = 'integer'

    @override
    def convert(self, value: str | int, param: click.Parameter | None,
                ctx: click.Context | None) -> int:
        """
        Convert a literal to an integer.

        Parameters
        ----------
        value : str | int
            The raw value.
        param : click.Parameter | None
            The parameter being converted.
        ctx : click.Context | None
            The current context.

        Returns
        -------
        int
            The parsed integer.
        """
        try:
            return int(value, 0) if isinstance(value, str) else int(value)
        except ValueError:
            self.fail(f'{value!r} is not a valid integer.', param, ctx)


_INT = _IntBase0()


@dataclass(frozen=True)
class Connection:
    """Connection options shared by every device command."""

    address: str | None
    """Device address, or ``None`` to detect the single compatible device."""
    backend: str | None
    """Backend name, or ``None`` to use the first available backend."""
    channel: int | None
    """RFCOMM channel, or ``None`` to discover it."""
    dry_run: bool
    """Whether to print messages instead of sending them."""
    explicit_v1: bool
    """Whether the user requested v1 explicitly."""
    wait: float
    """Seconds to collect replies after a command."""


def _address(_ctx: click.Context, _param: click.Parameter, value: str | None) -> str | None:
    if value is not None and not _ADDRESS_RE.fullmatch(value):
        msg = f'Not a Bluetooth address: {value}.'
        raise click.BadParameter(msg)
    return value


def _int_list(_ctx: click.Context, _param: click.Parameter,
              value: str | None) -> tuple[int, ...] | None:
    if value is None:
        return None
    try:
        return tuple(int(part) for part in value.replace(',', ' ').split())
    except ValueError as e:
        msg = f'Expected a list of integers: {value}.'
        raise click.BadParameter(msg) from e


def _byte_or_name(table: Mapping[str, int]) -> Callable[[click.Context, click.Parameter, str], int]:
    def convert(_ctx: click.Context, _param: click.Parameter, value: str) -> int:
        key = value.lower().replace('-', '_')
        if key in table:
            return table[key]
        try:
            return int(value, 0)
        except ValueError as e:
            msg = f'Expected one of {", ".join(table)} or a number.'
            raise click.BadParameter(msg) from e

    return convert


def _bytes_or_names(
    table: Mapping[str, int]
) -> (Callable[[click.Context, click.Parameter, tuple[str, ...]], tuple[int, ...]]):
    one = _byte_or_name(table)

    def convert(ctx: click.Context, param: click.Parameter, value: tuple[str,
                                                                         ...]) -> tuple[int, ...]:
        return tuple(one(ctx, param, item) for item in value)

    return convert


def _select_backend(name: str | None) -> type[Transport]:
    try:
        return get_backend(name) if name else default_backend()
    except (UnknownBackendError, UnsupportedPlatform) as e:
        raise click.ClickException(str(e)) from e


async def _connect(conn: Connection) -> tuple[Link, int]:
    backend = _select_backend(conn.backend)
    address = await _resolve_address(conn, backend)
    channel, version = conn.channel, 2
    if channel is None:
        found = await backend.discover_channel(address)
        if found is None:
            msg = f'No MDR service found on {address}. Pass --channel.'
            raise click.ClickException(msg)
        channel, version = found
    return Link(await backend.connect(address, channel)), version


async def _execute(conn: Connection, req: Request) -> None:
    if conn.dry_run:
        _print_dry_run(req)
        return
    link, version = await _connect(conn)
    if version == 1 and not req.v1 and not conn.explicit_v1:
        click.echo('Headphones advertise only the v1 service: using v1 message forms.', err=True)
        req = replace(req, v1=True)
    try:
        if queries := query(req):
            failed = False
            for table, payload, decoder in queries:
                try:
                    click.echo(decoder(await link.request(table, payload)))
                except (CommandError, TimeoutError) as exc:
                    click.echo(str(exc), err=True)
                    failed = True
            if failed:
                raise click.exceptions.Exit(1)
            return
        for table, payload in build(req):
            received = await link.send(table, payload)
            async for frame in link.receive(conn.wait):
                received.append(frame)
            for t, rx in received:
                click.echo(f'table {t}: {rx.hex(" ")}')
    finally:
        await link.close()


def _print_dry_run(req: Request) -> None:
    messages = [(t, p) for t, p, _ in query(req)] or build(req)
    for table, payload in messages:
        frame = encode(DATA_TYPE[table], 0, payload).hex(' ')
        click.echo(f'table {table}: {payload.hex(" ")}  frame {frame}')


def _run_async(coro: Coroutine[Any, Any, None]) -> None:
    try:
        asyncio.run(coro)
    except (CommandError, MalformedContainerError, TandemFotaError, GaiaError, RaceFotaError,
            UnknownBackendError, UnsupportedPlatform, InfoXMLDecryptionError,
            niquests.RequestException, BleakError, OSError) as e:
        raise click.ClickException(str(e)) from e


def _run(conn: Connection, req: Request) -> None:
    _run_async(_execute(conn, req))


def _enable_debug(ctx: click.Context, _param: click.Parameter, value: bool) -> None:
    if value and not ctx.ensure_object(dict).get('debug'):
        ctx.ensure_object(dict)['debug'] = True
        setup_logging(debug=True, loggers={'mdrtool': {}})


_debug_option = click.option('-d',
                             '--debug',
                             is_flag=True,
                             is_eager=True,
                             expose_value=False,
                             callback=_enable_debug,
                             help='Enable debug level logging.')
_connection_options = (
    _debug_option,
    click.option('-a',
                 '--address',
                 callback=_address,
                 help='Headphones Bluetooth address, or the device UUID with the bleak backend '
                 'on macOS.'),
    click.option('--backend', help='Bluetooth backend name (default: first available).'),
    click.option('--channel', type=int, help='RFCOMM channel (default: discover with SDP).'),
    click.option('-n', '--dry-run', is_flag=True, help='Print the frames instead of sending them.'),
    click.option('--v1', 'v1', is_flag=True, help='Use protocol v1 message forms.'),
    click.option('--wait',
                 default=1.5,
                 type=float,
                 help='Seconds to collect replies after a command.'),
)

_aes_key_option = click.option('--aes-key',
                               'aes_hex',
                               help='AES (ENC0003) key as a hex string. Overrides the config file.')
_des3_key_option = click.option(
    '--des3-key', 'des3_hex', help='3DES (ENC0002) key as a hex string. Overrides the config file.')


def _with_connection(func: Callable[..., None]) -> Callable[..., None]:
    for option in reversed(_connection_options):
        func = option(func)
    return func


def _resolve_keys(aes_hex: str | None, des3_hex: str | None) -> dict[str, bytes | None]:
    try:
        return resolve_keys(aes_hex, des3_hex)
    except ValueError as e:
        raise click.ClickException(str(e)) from e


def _check_info_key(info: InfoFile, keys: Mapping[str, bytes | None]) -> None:
    eaid = info.header.get('eaid', 'ENC0001')
    if eaid not in {'ENC0002', 'ENC0003'} or keys.get(eaid) is not None:
        return
    option, setting = ('--des3-key', 'des3-key') if eaid == 'ENC0002' else ('--aes-key', 'aes-key')
    msg = (f'A key is required to decrypt this {info.encryption} info.xml body. Pass {option}, or '
           f'set {setting} in {config_path()}.')
    raise click.ClickException(msg)


def _current_locale() -> str:
    for name in ('LC_ALL', 'LC_MESSAGES', 'LANG'):
        if value := os.environ.get(name):
            return value
    return 'C'


async def _resolve_address(conn: Connection, backend: type[Transport]) -> str:
    if conn.address is not None:
        return conn.address
    match await backend.connected_addresses():
        case (address,):
            return address
        case ():
            msg = 'No compatible device is connected. Pass -a/--address.'
        case addresses:
            msg = ('Multiple compatible devices are connected; pass -a/--address '
                   f'({", ".join(addresses)}).')
    raise click.UsageError(msg)


def _connection_from(address: str | None, backend: str | None, channel: int | None, *,
                     dry_run: bool, v1: bool, wait: float) -> Connection:
    return Connection(address=address,
                      backend=backend,
                      channel=channel,
                      dry_run=dry_run,
                      explicit_v1=v1,
                      wait=wait)


@click.group(context_settings={'help_option_names': ('-h', '--help')})
@_debug_option
@click.pass_context
def main(ctx: click.Context) -> None:
    """Control Sony MDR Bluetooth headphones from the command line. Pass -d anywhere for debug."""
    if not ctx.ensure_object(dict).get('debug'):
        setup_logging(debug=False, loggers={'mdrtool': {}})


@main.command()
@_debug_option
def backends() -> None:
    """List the Bluetooth backends available in this environment."""
    names = available_backends()
    click.echo('\n'.join(f'{name} ({", ".join(sorted(get_backend(name).protocols))})'
                         for name in names) if names else 'No Bluetooth backend is available.')


@main.command()
@_with_connection
def info(address: str | None, backend: str | None, channel: int | None, *, dry_run: bool, v1: bool,
         wait: float) -> None:
    """Read protocol info (CONNECT_GET_PROTOCOL_INFO)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    if conn.dry_run:
        click.echo('table 1: 00 00')
        return

    async def run() -> None:
        link, _ = await _connect(conn)
        try:
            click.echo(decode_protocol(await link.request(1, b'\x00\x00')))
        finally:
            await link.close()

    _run_async(run())


@main.command()
@click.argument('which', type=click.Choice(('single', 'lr', 'case')), default='single')
@click.option('--threshold', is_flag=True, help='Request levels with thresholds (v2).')
@_with_connection
def battery(which: str, address: str | None, backend: str | None, channel: int | None, *,
            dry_run: bool, threshold: bool, v1: bool, wait: float) -> None:
    """Read battery levels."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='battery', which=which, threshold=threshold, v1=v1))


@main.command()
@_with_connection
def codec(address: str | None, backend: str | None, channel: int | None, *, dry_run: bool, v1: bool,
          wait: float) -> None:
    """Read the current codec."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='codec', v1=v1))


@main.command(name='dsee-indicator')
@_with_connection
def dsee_indicator(address: str | None, backend: str | None, channel: int | None, *, dry_run: bool,
                   v1: bool, wait: float) -> None:
    """Read the DSEE upscaling effect state."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='dsee-indicator', v1=v1))


@main.command(name='power-off')
@_with_connection
def power_off(address: str | None, backend: str | None, channel: int | None, *, dry_run: bool,
              v1: bool, wait: float) -> None:
    """Turn the headphones off."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='power-off', v1=v1))


@main.command()
@click.option('--factory', is_flag=True, help='Factory reset that also clears pairings.')
@click.option('--yes', is_flag=True, help='Confirm the reset.')
@_with_connection
def reset(address: str | None, backend: str | None, channel: int | None, *, factory: bool,
          yes: bool, dry_run: bool, v1: bool, wait: float) -> None:
    """
    Reset settings, or factory reset with --factory.

    Raises
    ------
    click.UsageError
        When neither --yes nor --dry-run is given.
    """
    if not yes and not dry_run:
        msg = 'reset needs --yes. A factory reset also clears pairings.'
        raise click.UsageError(msg)
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='reset', factory=factory, v1=v1))


@main.command(name='device-info')
@click.argument('action', type=click.Choice(('model', 'fw', 'series', 'display-fw', 'functions')))
@_with_connection
def device_info(action: str, address: str | None, backend: str | None, channel: int | None, *,
                dry_run: bool, v1: bool, wait: float) -> None:
    """Read model, firmware version, series, or announced functions."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='device-info', action=action, v1=v1))


@main.command()
@click.argument('action', type=click.Choice(('start', 'end')))
@click.option('--inquired-type', type=_INT, default=0x00, help='SENSE inquired type.')
@_with_connection
def asc(action: str, address: str | None, backend: str | None, channel: int | None, *,
        inquired_type: int, dry_run: bool, v1: bool, wait: float) -> None:
    """Start or end an Adaptive Sound Control setting session."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='asc', action=action, inquired_type=inquired_type, v1=v1))


@main.command(name='speak-to-chat')
@click.argument('action', type=click.Choice(('on', 'off', 'get', 'detail', 'detail-get')))
@click.option('--preview',
              type=click.Choice(('on', 'off')),
              default='off',
              help='Preview mode for on and off.')
@click.option('--inquired-type', type=_INT, help='Inquired type override.')
@click.option('--sensitivity',
              callback=_byte_or_name(SENSITIVITY),
              default='auto',
              help='Detail: auto, high, or low.')
@click.option('--mode-out',
              callback=_byte_or_name(_MODE_OUT),
              default='fast',
              help='Detail: fast, mid, slow, or none.')
@click.option('--voice-focus',
              type=click.Choice(('on', 'off')),
              default='off',
              help='Detail: type 1 and v1 only.')
@_with_connection
def speak_to_chat(action: str, address: str | None, backend: str | None, channel: int | None, *,
                  preview: str, inquired_type: int | None, sensitivity: int, mode_out: int,
                  voice_focus: str, dry_run: bool, v1: bool, wait: float) -> None:
    """Control speak-to-chat (SMART_TALKING_MODE)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(
        conn,
        Request(feature='speak-to-chat',
                action=action,
                preview=preview,
                inquired_type=inquired_type,
                sensitivity=sensitivity,
                mode_out=mode_out,
                voice_focus=voice_focus,
                v1=v1))


@main.command()
@click.argument('state', type=click.Choice(('nc', 'ambient', 'off', 'get', 'caps')))
@click.option('--inquired-type', type=_INT, help='NcAsmInquiredType override.')
@click.option('--level', type=int, help='Ambient level (range from ncasm caps).')
@click.option('--voice', is_flag=True, help='Voice focus (ASM mode VOICE).')
@click.option('--nc-value',
              callback=_byte_or_name(NC_VALUES),
              default='on_dual',
              help='Noise-cancelling value.')
@_with_connection
def ncasm(state: str, address: str | None, backend: str | None, channel: int | None, *,
          inquired_type: int | None, level: int | None, voice: bool, nc_value: int, dry_run: bool,
          v1: bool, wait: float) -> None:
    """Noise cancelling and ambient sound (NCASM)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(
        conn,
        Request(feature='ncasm',
                state=state,
                inquired_type=inquired_type,
                level=level,
                voice=voice,
                nc_value=nc_value,
                v1=v1))


@main.command(name='auto-power-off')
@click.argument('element', type=click.Choice((*APO, 'get')))
@click.option('--last',
              type=click.Choice(_APO_TIMED),
              help='Last-selected time (default: the element, or 30min).')
@click.option('--inquired-type', type=_INT, help='Inquired type override.')
@_with_connection
def auto_power_off(element: str, address: str | None, backend: str | None, channel: int | None, *,
                   last: str | None, inquired_type: int | None, dry_run: bool, v1: bool,
                   wait: float) -> None:
    """Set or read the auto power off timer."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(
        conn,
        Request(feature='auto-power-off',
                element=element,
                last=last,
                inquired_type=inquired_type,
                v1=v1))


@main.group(name='voice-guidance')
@_debug_option
def voice_guidance() -> None:
    """Voice guidance on, off, volume, and language."""


@voice_guidance.command(name='set')
@click.argument('action', type=click.Choice(('on', 'off', 'get')))
@click.option('--inquired-type', type=_INT, help='Inquired type override.')
@_with_connection
def voice_guidance_set(action: str, address: str | None, backend: str | None, channel: int | None,
                       *, inquired_type: int | None, dry_run: bool, v1: bool, wait: float) -> None:
    """Turn voice guidance on or off, or read its state."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='voice-guidance', action=action, inquired_type=inquired_type, v1=v1))


@voice_guidance.command(name='volume', context_settings={'ignore_unknown_options': True})
@click.argument('level', type=int)
@click.option('--feedback',
              type=click.Choice(('on', 'off')),
              default='on',
              help='Play a sample at the new level.')
@click.option('--inquired-type', type=_INT, help='Inquired type override (0x20 or 0x21).')
@_with_connection
def voice_guidance_volume(level: int, address: str | None, backend: str | None, channel: int | None,
                          *, feedback: str, inquired_type: int | None, dry_run: bool, v1: bool,
                          wait: float) -> None:
    """Set the voice-guidance volume, within -2 to +2."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(
        conn,
        Request(feature='voice-guidance',
                action='volume',
                level=level,
                feedback=feedback,
                inquired_type=inquired_type,
                v1=v1))


@voice_guidance.command(name='language')
@click.argument('language', callback=_byte_or_name(LANGUAGES))
@_with_connection
def voice_guidance_language(language: int, address: str | None, backend: str | None,
                            channel: int | None, *, dry_run: bool, v1: bool, wait: float) -> None:
    """Set the voice-guidance language."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='voice-guidance', action='language', language=language, v1=v1))


@main.group(name='nc-amb-button')
@_debug_option
def nc_amb_button() -> None:
    """Manage assignable NC/AMB button actions."""


@nc_amb_button.command(name='set')
@click.argument('presets', nargs=-1, required=True, callback=_bytes_or_names(PRESETS))
@_with_connection
def nc_amb_button_set(presets: tuple[int, ...], address: str | None, backend: str | None,
                      channel: int | None, *, dry_run: bool, v1: bool, wait: float) -> None:
    """Assign one preset per assignable key, in device order."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='nc-amb-button', action='set', presets=presets, v1=v1))


@nc_amb_button.command(name='get')
@_with_connection
def nc_amb_button_get(address: str | None, backend: str | None, channel: int | None, *,
                      dry_run: bool, v1: bool, wait: float) -> None:
    """Read the assigned key presets."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='nc-amb-button', action='get', v1=v1))


@nc_amb_button.command(name='functions')
@_with_connection
def nc_amb_button_functions(address: str | None, backend: str | None, channel: int | None, *,
                            dry_run: bool, v1: bool, wait: float) -> None:
    """Read the key functions (SYSTEM_GET_EXT_PARAM)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='nc-amb-button', action='functions', v1=v1))


@nc_amb_button.command(name='cycle')
@click.argument('modes',
                nargs=-1,
                required=True,
                type=click.Choice(('nc', 'ncss', 'ambient', 'off')))
@click.option('--preset',
              callback=_byte_or_name(PRESETS),
              default='ambient_sound_control',
              help='The key preset.')
@click.option('--gesture', type=_INT, default=0x00, help='Action whose function is the cycle.')
@_with_connection
def nc_amb_button_cycle(modes: tuple[str, ...], address: str | None, backend: str | None,
                        channel: int | None, *, preset: int, gesture: int, dry_run: bool, v1: bool,
                        wait: float) -> None:
    """Set the modes the NC/AMB key cycles through (v2)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(
        conn,
        Request(feature='nc-amb-button',
                action='cycle',
                modes=modes,
                preset=preset,
                gesture=gesture,
                v1=v1))


@main.group()
@_debug_option
def multipoint() -> None:
    """Multipoint paired-device management."""


def _multipoint_target(action: str) -> Callable[..., None]:
    @click.argument('target', callback=_address)
    @click.option('--inquired-type', type=_INT, default=0x00, help='Device-list type.')
    @_with_connection
    def command(target: str, address: str | None, backend: str | None, channel: int | None, *,
                inquired_type: int, dry_run: bool, v1: bool, wait: float) -> None:
        conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
        _run(
            conn,
            Request(feature='multipoint',
                    action=action,
                    target=target.encode('ascii'),
                    inquired_type=inquired_type,
                    v1=v1))

    return command


for _mp_action in ('connect', 'disconnect', 'unpair', 'switch'):
    multipoint.command(name=_mp_action,
                       help=f'{_mp_action.capitalize()} a paired source '
                       'device.')(_multipoint_target(_mp_action))


@multipoint.command(name='pairing')
@click.argument('state', type=click.Choice(('on', 'off')))
@click.option('--inquired-type', type=_INT, default=0x00, help='Device-list type.')
@_with_connection
def multipoint_pairing(state: str, address: str | None, backend: str | None, channel: int | None, *,
                       inquired_type: int, dry_run: bool, v1: bool, wait: float) -> None:
    """Turn pairing mode on or off."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(
        conn,
        Request(feature='multipoint',
                action='pairing',
                state=state,
                inquired_type=inquired_type,
                v1=v1))


@multipoint.command(name='handover')
@click.argument('state', type=click.Choice(('on', 'off')))
@_with_connection
def multipoint_handover(state: str, address: str | None, backend: str | None, channel: int | None,
                        *, dry_run: bool, v1: bool, wait: float) -> None:
    """Turn music hand-over between sources on or off."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='multipoint', action='handover', state=state, v1=v1))


@multipoint.command(name='list')
@click.option('--inquired-type', type=_INT, default=0x00, help='Device-list type.')
@_with_connection
def multipoint_list(address: str | None, backend: str | None, channel: int | None, *,
                    inquired_type: int, dry_run: bool, v1: bool, wait: float) -> None:
    """List paired devices, slots, and names."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='multipoint', action='list', inquired_type=inquired_type, v1=v1))


@multipoint.command(name='caps')
@click.option('--inquired-type', type=_INT, default=0x00, help='Device-list type.')
@_with_connection
def multipoint_caps(address: str | None, backend: str | None, channel: int | None, *,
                    inquired_type: int, dry_run: bool, v1: bool, wait: float) -> None:
    """Read the maximum paired and connected device counts."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='multipoint', action='caps', inquired_type=inquired_type, v1=v1))


@main.group()
@_debug_option
def eq() -> None:
    """Equaliser presets, bands, and sound effects."""


@eq.command(name='preset')
@click.argument('preset', callback=_byte_or_name(EQ_PRESETS))
@click.option('--inquired-type', type=_INT, help='EqEbbInquiredType override.')
@click.option('--ult',
              callback=_byte_or_name(ULT),
              default='off',
              help='Types 03 and 05: off, ult1, or ult2.')
@_with_connection
def eq_preset(preset: int, address: str | None, backend: str | None, channel: int | None, *,
              inquired_type: int | None, ult: int, dry_run: bool, v1: bool, wait: float) -> None:
    """Select an equaliser preset."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    req = Request(feature='eq',
                  action='preset',
                  preset=preset,
                  inquired_type=inquired_type,
                  ult=ult,
                  v1=v1)
    if conn.dry_run:
        _run(conn, req)
        return
    _run_async(_eq_set(conn, req, fill_eq))


@eq.command(name='bands', context_settings={'ignore_unknown_options': True})
@click.argument('levels', nargs=-1, required=True, type=int)
@click.option('--inquired-type', type=_INT, help='EqEbbInquiredType override.')
@click.option('--steps', type=int, default=11, help='Level steps from eq get.')
@click.option('--ult', callback=_byte_or_name(ULT), default='off', help='Types 03 and 05.')
@click.option('--preset',
              callback=_byte_or_name(EQ_PRESETS),
              default='custom',
              help='Preset edited.')
@_with_connection
def eq_bands(levels: tuple[int, ...], address: str | None, backend: str | None, channel: int | None,
             *, inquired_type: int | None, steps: int, ult: int, preset: int, dry_run: bool,
             v1: bool, wait: float) -> None:
    """Set band levels, as displayed values."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    req = Request(feature='eq',
                  action='bands',
                  levels=levels,
                  inquired_type=inquired_type,
                  steps=steps,
                  ult=ult,
                  preset=preset,
                  v1=v1)
    if conn.dry_run:
        _run(conn, req)
        return
    _run_async(_eq_set(conn, req, fill_eq))


@eq.command(name='ebb', context_settings={'ignore_unknown_options': True})
@click.argument('level', type=int)
@click.option('--inquired-type', type=_INT, help='EqEbbInquiredType override.')
@_with_connection
def eq_ebb(level: int, address: str | None, backend: str | None, channel: int | None, *,
           inquired_type: int | None, dry_run: bool, v1: bool, wait: float) -> None:
    """Set the EBB bass level (signed)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='eq', action='ebb', level=level, inquired_type=inquired_type, v1=v1))


@eq.command(name='clear-bass', context_settings={'ignore_unknown_options': True})
@click.argument('level', type=int)
@click.option('--bands',
              callback=_int_list,
              help='Current displayed band levels, comma or space separated. Read when omitted.')
@click.option('--index', type=int, help='Position of the Clear Bass band. Read when omitted.')
@click.option('--inquired-type', type=_INT, help='EqEbbInquiredType override.')
@click.option('--steps', type=int, default=11, help='Level steps from eq get.')
@click.option('--preset',
              callback=_byte_or_name(EQ_PRESETS),
              default='custom',
              help='Preset edited.')
@_with_connection
def eq_clear_bass(level: int, address: str | None, backend: str | None, channel: int | None, *,
                  bands: tuple[int, ...] | None, index: int | None, inquired_type: int | None,
                  steps: int, preset: int, dry_run: bool, v1: bool, wait: float) -> None:
    """
    Set the Clear Bass band level.

    With both --bands and --index, the message is built directly. Otherwise the band levels and the
    Clear Bass position are read from the headphones first.

    Raises
    ------
    click.UsageError
        When --dry-run is given without both --bands and --index.
    """
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    req = Request(feature='eq',
                  action='clear-bass',
                  level=level,
                  bands=bands,
                  index=index,
                  inquired_type=inquired_type,
                  steps=steps,
                  preset=preset,
                  v1=v1)
    if bands is not None and index is not None:
        _run(conn, req)
        return
    if conn.dry_run:
        msg = 'clear-bass with --dry-run needs both --bands and --index.'
        raise click.UsageError(msg)
    _run_async(_eq_set(conn, req, fill_clear_bass))


async def _eq_set(
    conn: Connection, req: Request,
    fill: Callable[[Callable[[int, bytes], Awaitable[bytes]], Request],
                   Awaitable[Request]]) -> None:
    link, version = await _connect(conn)
    if version == 1 and not req.v1 and not conn.explicit_v1:
        req = replace(req, v1=True)
    try:
        filled = await fill(link.request, req)
        for table, payload in build(filled):
            received = await link.send(table, payload)
            async for frame in link.receive(conn.wait):
                received.append(frame)
            for t, rx in received:
                click.echo(f'table {t}: {rx.hex(" ")}')
    finally:
        await link.close()


@eq.command(name='get')
@click.option('--inquired-type', type=_INT, help='EqEbbInquiredType override.')
@click.option('--language',
              callback=_byte_or_name(LANGUAGES),
              default='english',
              help='Language of preset names.')
@_with_connection
def eq_get(address: str | None, backend: str | None, channel: int | None, *,
           inquired_type: int | None, language: int, dry_run: bool, v1: bool, wait: float) -> None:
    """Read capability, the current preset, levels, and band frequencies."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn,
         Request(feature='eq', action='get', inquired_type=inquired_type, language=language, v1=v1))


@main.command(name='raw')
@click.argument('table', type=click.Choice(('1', '2')))
@click.argument('payload', nargs=-1, required=True)
@_with_connection
def raw(table: str, payload: tuple[str, ...], address: str | None, backend: str | None,
        channel: int | None, *, dry_run: bool, v1: bool, wait: float) -> None:
    """Send any payload. Bytes are hexadecimal, for example f6 0c."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    _run(conn, Request(feature='raw', raw_table=int(table), payload_hex=payload, v1=v1))


@main.command()
@click.argument('file', type=click.Path(dir_okay=False, path_type=Path))
@_with_connection
def backup(file: Path, address: str | None, backend: str | None, channel: int | None, *,
           dry_run: bool, v1: bool, wait: float) -> None:
    """Save supported settings to a JSON file (local, no cloud)."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)

    async def run() -> None:
        link, _ = await _connect(conn)
        saved: dict[str, dict[str, object]] = {}
        try:
            for item, (table, get, type_) in BACKUP_ITEMS.items():
                try:
                    reply = await link.request(table, bytes((get, type_)))
                except TimeoutError as exc:
                    click.echo(f'{item}: skipped ({exc})', err=True)
                    continue
                saved[item] = {'table': table, 'ret': reply.hex()}
        finally:
            await link.close()
        await asyncio.to_thread(file.write_text,
                                json.dumps(saved, indent=2, sort_keys=True) + '\n',
                                encoding='utf-8')
        click.echo(f'Saved {", ".join(saved) or "nothing"} to {file}.')

    _run_async(run())


@main.command()
@click.argument('file', type=click.Path(exists=True, dir_okay=False, path_type=Path))
@_with_connection
def restore(file: Path, address: str | None, backend: str | None, channel: int | None, *,
            dry_run: bool, v1: bool, wait: float) -> None:
    """Restore settings from a JSON file produced by backup."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    entries: Mapping[str, Mapping[str, object]] = json.loads(file.read_text(encoding='utf-8'))

    async def run() -> None:
        link, _ = await _connect(conn)
        try:
            for item, entry in entries.items():
                reply = bytes.fromhex(str(entry['ret']))
                await link.send(int(str(entry['table'])), bytes((reply[0] + 1,)) + reply[1:])
                click.echo(f'{item}: restored.')
        finally:
            await link.close()

    _run_async(run())


def _make_toggle_command(feature: str, doc: str) -> click.Command:
    v2, v1_spec, _ = TOGGLES[feature]
    actions = sorted({*v2[2], *(v1_spec[2] if v1_spec else ()), 'get'})

    @click.command(name=feature, help=f'Toggle {feature} ({doc}).')
    @click.argument('action', type=click.Choice(actions))
    @click.option('--inquired-type', type=_INT, help='Inquired type override.')
    @_with_connection
    def command(action: str, address: str | None, backend: str | None, channel: int | None, *,
                inquired_type: int | None, dry_run: bool, v1: bool, wait: float) -> None:
        conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
        _run(conn, Request(feature=feature, action=action, inquired_type=inquired_type, v1=v1))

    return command


for _feature, (_v2_spec, _v1_spec, _doc) in TOGGLES.items():
    main.add_command(_make_toggle_command(_feature, _doc))


@main.group()
@_debug_option
def firmware() -> None:
    """Firmware container and update-lookup commands."""


@firmware.command(name='header')
@click.argument('path', type=click.Path(exists=True, dir_okay=False, path_type=Path))
@_debug_option
def firmware_header(path: Path) -> None:
    """
    Print the plaintext header of a firmware .bin file.

    Raises
    ------
    click.ClickException
        When the file cannot be parsed as a firmware container.
    """
    try:
        container = parse_container(path.read_bytes())
    except MalformedContainerError as e:
        raise click.ClickException(str(e)) from e
    click.echo(f'{path.name}: {container.total_size} bytes')
    click.echo(format_container(container))


@firmware.command(name='params')
@click.option('--inquired-type',
              default=0x10,
              type=_INT,
              help='UpdtInquiredType to request (default 0x10, Tandem FOTA).')
@_with_connection
def firmware_params(inquired_type: int, address: str | None, backend: str | None,
                    channel: int | None, *, dry_run: bool, v1: bool, wait: float) -> None:
    """Read the firmware-update parameters and print the info.xml URL."""
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    if conn.dry_run:
        click.echo(f'table 1: 36 {inquired_type:02x}')
        return

    async def run() -> None:
        link, _ = await _connect(conn)
        try:
            params = await read_update_params(link, inquired_type)
        finally:
            await link.close()
        click.echo(f'category_id (seg1): {params["category_id"]}')
        click.echo(f'service_id (seg2): {params["service_id"]}')
        click.echo(f'info.xml URL: {info_xml_url(params)}')

    _run_async(run())


@firmware.command(name='fetch-info')
@click.option('--category-id', help='Category identifier (seg1), to skip reading it from a device.')
@click.option('--service-id', help='Service identifier (seg2), to skip reading it from a device.')
@click.option('--inquired-type',
              default=0x10,
              type=_INT,
              help='UpdtInquiredType to request (default 0x10, Tandem FOTA).')
@click.option('--decrypt',
              is_flag=True,
              help='Decrypt the body with the key and print the firmware distribution.')
@click.option('--show-xml', is_flag=True, help='Print the full decrypted info.xml body.')
@_aes_key_option
@_des3_key_option
@_with_connection
def firmware_fetch_info(category_id: str | None, service_id: str | None, inquired_type: int,
                        aes_hex: str | None, des3_hex: str | None, address: str | None,
                        backend: str | None, channel: int | None, *, decrypt: bool, show_xml: bool,
                        dry_run: bool, v1: bool, wait: float) -> None:
    """
    Fetch info.xml and print its header.

    With --decrypt the firmware distribution is printed, and with --show-xml the full decrypted body
    is printed. Either flag decrypts the body and so needs a key.
    """
    want_body = decrypt or show_xml
    keys = _resolve_keys(aes_hex, des3_hex) if want_body else {}

    async def run() -> None:
        params: UpdateParams
        if category_id is not None and service_id is not None:
            params = {'category_id': category_id, 'service_id': service_id}
        elif (config_params := load_update_params()) is not None:
            params = config_params
        elif dry_run:
            click.echo(f'table 1: 36 {inquired_type:02x}')
            return
        else:
            conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
            link, _ = await _connect(conn)
            try:
                params = await read_update_params(link, inquired_type)
            finally:
                await link.close()
        url = info_xml_url(params)
        click.echo(f'info.xml URL: {url}')
        if dry_run:
            return
        info = await fetch_info_file(url)
        click.echo(f'encryption: {info.encryption}, digest: {info.digest_algorithm}')
        for name, value in sorted(info.header.items()):
            click.echo(f'  {name}: {value}')
        if want_body:
            _check_info_key(info, keys)
            body = decrypt_info_xml(info, keys, params)
            if show_xml:
                click.echo(body.decode('utf-8', 'replace').strip())
            if decrypt:
                parsed = parse_info_xml(body)
                distribution = firmware_distribution(parsed)
                click.echo(f'firmware {distribution.version}: {distribution.uri} '
                           f'({distribution.size} bytes)')
                if notice := localized_description(parsed, _current_locale()):
                    click.echo(notice)

    _run_async(run())


@firmware.command(name='update')
@click.argument('path',
                required=False,
                type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option('--force',
              is_flag=True,
              help='Required. Acknowledge that flashing may damage the device.')
@click.option('--method',
              type=click.Choice(('tandem', 'csr', 'mtk')),
              default='tandem',
              help='Transfer stack, one of tandem (MDR), csr (GAIA), or mtk (RACE).')
@click.option('--fw-version',
              help='Firmware version string (required for tandem with a local file).')
@click.option('--file-name', help='File name reported to the device (default the file basename).')
@click.option('--mac-type',
              type=click.Choice(('none', 'md5', 'sha1')),
              default='md5',
              help='Digest algorithm for the tandem message authentication code.')
@click.option(
    '--inquired-type',
    default=0x10,
    type=_INT,
    help='UpdtInquiredType to request when fetching info.xml (default 0x10, Tandem FOTA).')
@_aes_key_option
@_des3_key_option
@_with_connection
def firmware_update(path: Path | None, method: str, fw_version: str | None, file_name: str | None,
                    mac_type: str, inquired_type: int, aes_hex: str | None, des3_hex: str | None,
                    address: str | None, backend: str | None, channel: int | None, *, force: bool,
                    dry_run: bool, v1: bool, wait: float) -> None:
    """
    Flash firmware. Requires --force. Give a local .bin, or omit it to fetch over info.xml.

    With a PATH, the local .bin is flashed. Without one, the firmware URL is read from the decrypted
    info.xml. Decryption needs a key (--aes-key or --des3-key, or the config file), and the .bin is
    downloaded. Three transfer stacks are supported, matching the app: tandem (over the MDR link),
    csr (CSR GAIA VM upgrade), and mtk (Airoha RACE). Flashing may permanently damage the device.

    Raises
    ------
    click.UsageError
        When --force is absent, or a firmware version is unavailable for the tandem method.
    """
    if not force:
        msg = ('Firmware flashing may permanently damage the device. '
               'Pass --force to proceed.')
        raise click.UsageError(msg)
    conn = _connection_from(address, backend, channel, dry_run=dry_run, v1=v1, wait=wait)
    if conn.dry_run:
        source = 'the provided .bin' if path is not None else 'info.xml'
        click.echo(f'Would resolve firmware from {source} and transfer it via {method}.')
        return
    if method == 'tandem' and path is not None and fw_version is None:
        msg = 'The tandem method needs --fw-version with a local file.'
        raise click.UsageError(msg)
    keys = _resolve_keys(aes_hex, des3_hex) if path is None else {}

    async def run() -> None:
        data, version, name = await _resolve_firmware(conn, path, keys, inquired_type)
        parse_container(data)
        if method == 'tandem':
            effective_version = fw_version or version
            if effective_version is None:  # pragma: no cover
                msg = 'The tandem method needs a firmware version.'
                raise click.UsageError(msg)
            await _update_tandem(conn, data, effective_version, file_name or name, mac_type)
        else:
            await _update_service(conn, data, method)

    _run_async(run())


async def _resolve_firmware(conn: Connection, path: Path | None, keys: Mapping[str, bytes | None],
                            inquired_type: int) -> tuple[bytes, str | None, str]:
    if path is not None:
        return await asyncio.to_thread(path.read_bytes), None, path.name
    params = load_update_params()
    if params is None:
        link, _ = await _connect(conn)
        try:
            params = await read_update_params(link, inquired_type)
        finally:
            await link.close()
    info = await fetch_info_file(info_xml_url(params))
    _check_info_key(info, keys)
    parsed = parse_info_xml(decrypt_info_xml(info, keys, params))
    distribution = firmware_distribution(parsed)
    if notice := localized_description(parsed, _current_locale()):
        click.echo(notice)
    click.echo(f'Downloading firmware {distribution.version} ({distribution.size} bytes) from '
               f'{distribution.uri}')
    data = await fetch_firmware_binary(distribution.uri)
    return data, distribution.version, distribution.uri.rsplit('/', 1)[-1]


async def _update_tandem(conn: Connection, data: bytes, fw_version: str | None, file_name: str,
                         mac_type: str) -> None:
    cast_mac_type = cast('Literal["none", "md5", "sha1"]', mac_type)
    link, _ = await _connect(conn)
    try:
        required = await tandem_fota_update(link,
                                            data,
                                            file_name=file_name,
                                            fw_version=fw_version or '',
                                            mac_type=cast_mac_type,
                                            progress=_transfer_progress)
    finally:
        await link.close()
    click.echo(f'\nTransfer complete. The device reports about {required} seconds to install.')


async def _update_service(conn: Connection, data: bytes, method: str) -> None:
    uuid = GAIA_SERVICE_UUID if method == 'csr' else RACE_SERVICE_UUID
    transport = await _connect_service(conn, uuid)
    try:
        if method == 'csr':
            await gaia_vm_upgrade(transport, data, _transfer_progress)
        else:
            await race_fota_update(transport, data, _transfer_progress)
        click.echo('\nTransfer complete.')
    finally:
        await transport.close()


async def _connect_service(conn: Connection, uuid: str) -> Transport:
    chosen = _select_backend(conn.backend)
    if 'rfcomm' not in chosen.protocols:
        msg = f'The {chosen.name} backend cannot open RFCOMM services. Pass --backend rfcomm.'
        raise click.ClickException(msg)
    address = await _resolve_address(conn, chosen)
    channel = conn.channel
    if channel is None:
        try:
            channel = await chosen.discover_service_channel(address, uuid)
        except NotImplementedError as e:
            msg = f'The {chosen.name} backend cannot discover services. Pass --channel.'
            raise click.ClickException(msg) from e
    if channel is None:
        msg = f'Service {uuid} was not found on {address}. Pass --channel.'
        raise click.ClickException(msg)
    return await chosen.connect(address, channel)


def _transfer_progress(sent: int, total: int) -> None:
    click.echo(f'\rTransferred {sent} of {total} bytes ({100 * sent // total}%).', nl=False)
