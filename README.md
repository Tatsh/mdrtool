# mdrtool

<!-- WISWA-GENERATED-README:START -->

[![Python versions](https://img.shields.io/pypi/pyversions/mdrtool.svg?color=blue&logo=python&logoColor=white)](https://www.python.org/)
[![PyPI - Version](https://img.shields.io/pypi/v/mdrtool)](https://pypi.org/project/mdrtool/)
[![GitHub tag (with filter)](https://img.shields.io/github/v/tag/Tatsh/mdrtool)](https://github.com/Tatsh/mdrtool/tags)
[![License](https://img.shields.io/github/license/Tatsh/mdrtool)](https://github.com/Tatsh/mdrtool/blob/master/LICENSE.txt)
[![GitHub commits since latest release (by SemVer including pre-releases)](https://img.shields.io/github/commits-since/Tatsh/mdrtool/v0.0.1/master)](https://github.com/Tatsh/mdrtool/compare/v0.0.1...master)
[![CodeQL](https://github.com/Tatsh/mdrtool/actions/workflows/codeql.yml/badge.svg)](https://github.com/Tatsh/mdrtool/actions/workflows/codeql.yml)
[![QA](https://github.com/Tatsh/mdrtool/actions/workflows/qa.yml/badge.svg)](https://github.com/Tatsh/mdrtool/actions/workflows/qa.yml)
[![Tests](https://github.com/Tatsh/mdrtool/actions/workflows/tests.yml/badge.svg)](https://github.com/Tatsh/mdrtool/actions/workflows/tests.yml)
[![Coverage Status](https://coveralls.io/repos/github/Tatsh/mdrtool/badge.svg?branch=master)](https://coveralls.io/github/Tatsh/mdrtool?branch=master)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-blue?logo=dependabot)](https://github.com/dependabot)
[![Documentation Status](https://readthedocs.org/projects/mdrtool/badge/?version=latest)](https://mdrtool.readthedocs.org/?badge=latest)
[![mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![uv](https://img.shields.io/badge/uv-261230?logo=astral)](https://docs.astral.sh/uv/)
[![pytest](https://img.shields.io/badge/pytest-zz?logo=Pytest&labelColor=black&color=black)](https://docs.pytest.org/en/stable/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Downloads](https://static.pepy.tech/badge/mdrtool/month)](https://pepy.tech/project/mdrtool)
[![Stargazers](https://img.shields.io/github/stars/Tatsh/mdrtool?logo=github&style=flat)](https://github.com/Tatsh/mdrtool/stargazers)
[![pre-commit.ci status](https://results.pre-commit.ci/badge/github/Tatsh/mdrtool/master.svg)](https://results.pre-commit.ci/latest/github/Tatsh/mdrtool/master)
[![Prettier](https://img.shields.io/badge/Prettier-black?logo=prettier)](https://prettier.io/)

[![@Tatsh](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fpublic.api.bsky.app%2Fxrpc%2Fapp.bsky.actor.getProfile%2F%3Factor=did%3Aplc%3Auq42idtvuccnmtl57nsucz72&query=%24.followersCount&label=Follow+%40Tatsh&logo=bluesky&style=social)](https://bsky.app/profile/Tatsh.bsky.social)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Tatsh-black?logo=buymeacoffee)](https://buymeacoffee.com/Tatsh)
[![Libera.Chat](https://img.shields.io/badge/Libera.Chat-Tatsh-black?logo=liberadotchat)](irc://irc.libera.chat/Tatsh)
[![Mastodon Follow](https://img.shields.io/mastodon/follow/109370961877277568?domain=hostux.social&style=social)](https://hostux.social/@Tatsh)
[![Patreon](https://img.shields.io/badge/Patreon-Tatsh2-F96854?logo=patreon)](https://www.patreon.com/Tatsh2)

<!-- WISWA-GENERATED-README:STOP -->

Control Sony headphones from CLI and the web browser.

## Sound Affix (browser app)

**[Open Sound Affix](https://tatsh.github.io/mdrtool/webbt/)** to control the headphones from the
browser without installing anything. Use a Chromium-based browser (version 117 or later), and pair and
connect the headphones in the system settings first. Classic Bluetooth headphones connect over
RFCOMM through Web Serial, and headphones paired as LE Audio connect over GATT through Web
Bluetooth. The app supports protocol v2 only. It detects the features each device announces and
shows only those. Several devices can be connected at once.

The source is in `webbt/`. Run `yarn install` and then `yarn dev` in that directory to start a
local server.

## Installation

```shell
pip install mdrtool
```

## Usage

`mdrtool` controls Sony MDR ("Tandem") headphones over Bluetooth. Pair and connect the headphones
in the system Bluetooth settings first. Add `-d` for debug logs, and `-n` to any command to print
the frames instead of sending them.

Each backend supports one or more link protocols, and `mdrtool backends` lists them. Classic
headphones use RFCOMM, and headphones paired as LE Audio use GATT. Firmware updates with the `csr`
and `mtk` methods require RFCOMM.

| Backend       | Platform              | Protocols | Notes                                                  |
| ------------- | --------------------- | --------- | ------------------------------------------------------ |
| `rfcomm`      | Linux                 | RFCOMM    | Standard library socket (Python built with Bluetooth). |
| `iobluetooth` | macOS                 | RFCOMM    | IOBluetooth through PyObjC. Tested on macOS 13.        |
| `winrt`       | Windows               | RFCOMM    | Windows Runtime through pywinrt. Untested draft.       |
| `bleak`       | Linux, macOS, Windows | GATT      | On macOS, `-a` is the CoreBluetooth device UUID.       |

The default backend is the first available backend in table order. Pass
`--backend bleak` to use GATT.

Options follow the command name. Each command accepts `-a/--address` (the headphones Bluetooth
address); when exactly one compatible device is found, its address is detected automatically and
`-a` can be omitted. The `rfcomm` and `iobluetooth` backends list the connected devices of the
system Bluetooth stack. The other backends scan for Sony audio LE advertisements for five seconds,
and a connected device that has stopped advertising is not found. Commands also accept `--channel`
(skip SDP discovery), `--backend` (the Bluetooth backend, default the first available), and `--v1`
(force protocol v1).

```shell
mdrtool backends                               # list available Bluetooth backends
mdrtool info                                   # protocol info (address auto-detected)
mdrtool battery                                # battery level
mdrtool ncasm nc                               # noise cancelling on
mdrtool ncasm ambient --level 10
mdrtool eq preset rock
mdrtool multipoint pairing on
mdrtool raw 1 f6 0c                             # send any payload
mdrtool battery -a AA:BB:CC:DD:EE:FF           # target a specific device
```

Run `mdrtool --help`, or `mdrtool <group> --help`, for the full command surface (multipoint, speak
to chat, adaptive sound control, equaliser, voice guidance, the NC/AMB button, auto power off, the
settings toggles, backup and restore, and more).

### Library design

The library is async first. The protocol is split into a sans-I/O core and a with-I/O bridge.
`mdrtool.protocol` provides `encode`, `decode`, `FrameBuffer`, and `Connection`, which are pure and
synchronous: you feed them bytes with `Connection.receive_data`, pull events with
`Connection.next_event`, and transmit the bytes from `Connection.frame` and each event's
acknowledgement yourself. No sockets are involved, so the core runs over any transport or in tests.
`Link` is the async with-I/O bridge that drives a `mdrtool.transport.Transport` and implements the
stop-and-wait handshake. The transport, the firmware and FOTA drivers, and the `info.xml` fetch
(over `niquests`) are all `async`; the command-line layer runs them with `asyncio.run`.

The Bluetooth transport is pluggable. A backend is a subclass of `mdrtool.transport.Transport`
registered with `register_backend`, and its `protocols` attribute lists the link protocols it
supports (`gatt`, `rfcomm`). A new stack is added without touching the protocol or command code.
`default_backend` returns the first registered backend that is available on the current platform
and raises `UnsupportedPlatform` (a `NotImplementedError` subclass) when none is available.

### Firmware

Firmware commands read the plaintext container header and the update lookup, decrypt `info.xml`
with a key you supply, and flash firmware.

```shell
mdrtool firmware header firmware.bin           # dump the plaintext container header
mdrtool firmware params                        # print seg1/seg2 and the info.xml URL
mdrtool firmware fetch-info --decrypt --aes-key <hex>
mdrtool firmware fetch-info --show-xml --aes-key <hex>   # print the full decrypted info.xml
mdrtool firmware update --force --aes-key <hex>   # fetch and flash
mdrtool firmware update firmware.bin --force --fw-version 1.2.3
```

The `info.xml` body is AES (`ENC0003`) or 3DES (`ENC0002`) encrypted, and each cipher uses its own
key. The keys are not included; supply the matching key with `--aes-key` or `--des3-key` as a hex
string, or store it in the configuration file. `firmware fetch-info --decrypt` verifies the body
digest, prints the firmware distribution, and prints the update notice in the current locale.
`--show-xml` decrypts as well and prints the full body, and needs a key.

Flashing requires `--force`. With a `.bin` path the local file is flashed, and `--fw-version` is
required for the `tandem` method. Without a path the firmware URL is read from the decrypted
`info.xml` and the `.bin` is downloaded. A key is required for that path. Three transfer stacks match
the app: `tandem` (over the MDR link), `csr` (CSR GAIA), and `mtk` (Airoha RACE). The transfer
sequences follow the protocol documentation and the public `race-toolkit` packet formats. Flashing
may damage the device.

### Configuration

Settings can be stored in `config.toml` in the user configuration directory (the platform-specific
path from `platformdirs`, such as `~/.config/mdrtool/config.toml` on Linux). The decryption keys are
`aes-key` for AES (`ENC0003`) and `des3-key` for 3DES (`ENC0002`); each is a single byte value, an
array of byte values, or a hex string. The default category and service identifiers avoid the device
read when both are set. A command-line `--category-id`/`--service-id` wins, then the configuration
file, then the value read from the headphones.

```toml
aes-key = [0x01, 0x02, 0x03]
des3-key = 5
category-id = 'HP002'
service-id = 'MDRID295400'
```
