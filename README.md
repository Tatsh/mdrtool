# mdrtool

<!-- WISWA-GENERATED-README:START -->

[![Python versions](https://img.shields.io/pypi/pyversions/mdrtool.svg?color=blue&logo=python&logoColor=white)](https://www.python.org/)
[![PyPI - Version](https://img.shields.io/pypi/v/mdrtool)](https://pypi.org/project/mdrtool/)
[![GitHub tag (with filter)](https://img.shields.io/github/v/tag/Tatsh/mdrtool)](https://github.com/Tatsh/mdrtool/tags)
[![License](https://img.shields.io/github/license/Tatsh/mdrtool)](https://github.com/Tatsh/mdrtool/blob/master/LICENSE.txt)
[![GitHub commits since latest release (by SemVer including pre-releases)](https://img.shields.io/github/commits-since/Tatsh/mdrtool/v0.0.0/master)](https://github.com/Tatsh/mdrtool/compare/v0.0.0...master)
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

Control Sony MDR ("Tandem") Bluetooth headphones from the command line.

## Installation

```shell
pip install mdrtool
```

## Usage

`mdrtool` controls Sony MDR ("Tandem") headphones over Bluetooth. It is Linux only, because it uses
the standard library `AF_BLUETOOTH` socket that a Python built with `USE=bluetooth` provides. Pair
and connect the headphones with BlueZ first. Add `-d` for debug logs, and `-n` to any command to
print the frames instead of sending them.

Most commands accept `-a/--address` (the headphones Bluetooth address), `--channel` (skip SDP
discovery), `--backend` (the Bluetooth backend, default the first available), and `--v1` (force
protocol v1).

```shell
mdrtool backends                               # list available Bluetooth backends
mdrtool -a AA:BB:CC:DD:EE:FF info              # protocol info
mdrtool -a AA:BB:CC:DD:EE:FF battery lr        # battery levels
mdrtool -a AA:BB:CC:DD:EE:FF ncasm nc          # noise cancelling on
mdrtool -a AA:BB:CC:DD:EE:FF ncasm ambient --level 10
mdrtool -a AA:BB:CC:DD:EE:FF eq preset rock
mdrtool -a AA:BB:CC:DD:EE:FF speak-to-chat on
mdrtool -a AA:BB:CC:DD:EE:FF multipoint list
mdrtool -a AA:BB:CC:DD:EE:FF raw 1 f6 0c       # send any payload
```

Run `mdrtool --help`, or `mdrtool <group> --help`, for the full command surface (multipoint, speak
to chat, adaptive sound control, equaliser, voice guidance, the NC/AMB button, auto power off, the
settings toggles, backup and restore, and more).

### Backends

The Bluetooth transport is pluggable. A backend is a subclass of `mdrtool.transport.Transport`
registered with `register_backend`; the default `rfcomm` backend uses the standard library socket.
A new stack (for example a D-Bus or `pybluez` backend) is added without touching the protocol or
command code.

### Firmware

Firmware commands read the plaintext container header and the update lookup, and can flash a `.bin`
you provide.

```shell
mdrtool firmware header firmware.bin           # dump the plaintext container header
mdrtool -a AA:BB:CC:DD:EE:FF firmware params   # print seg1/seg2 and the info.xml URL
mdrtool -a AA:BB:CC:DD:EE:FF firmware fetch-info --decrypt
mdrtool -a AA:BB:CC:DD:EE:FF firmware update firmware.bin --force --fw-version 1.2.3
```

Flashing requires `--force` and a `.bin` you supply. Three transfer stacks match the app: `tandem`
(over the MDR link), `csr` (CSR GAIA), and `mtk` (Airoha RACE). The transfer sequences follow the
protocol documentation and are **unverified against hardware**, so flashing may damage the device.
Two steps stop at a documented boundary and report it: `fetch-info --decrypt` does not decrypt the
`info.xml` body (the keys are in the Sony app), and the `mtk` transfer does not write flash (the
Airoha page-program CRC and addressing are in native libraries absent from the app).
