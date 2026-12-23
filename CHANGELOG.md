<!-- markdownlint-configure-file {"MD024": { "siblings_only": true } } -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.1/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased]

### Added

- A `bleak` backend that connects to headphones over the MDR over GATT service (headphones paired
  as LE Audio) on Linux, macOS, and Windows.
- An `iobluetooth` RFCOMM backend (macOS, PyObjC IOBluetooth), tested on macOS 13, and a draft
  `winrt` RFCOMM backend (Windows, WinRT) that has not been tested on real hardware.
  - `iobluetooth` tries to open the RFCOMM channel up to 5 times, 1 s apart, and closes a channel
    that a failed attempt opened. The error after the last attempt reports the number of attempts
    and the elapsed time, and suggests checking whether another program (a browser with Sound Affix
    open, for example) is using the headphones.
- A set of supported link protocols (`gatt`, `rfcomm`) for each backend. `mdrtool backends` prints
  the protocols next to each backend.
- Device UUID support in `-a/--address`. The `bleak` backend on macOS identifies devices by
  CoreBluetooth UUID.
- Dependencies on `bleak` (every platform), `pyobjc-framework-iobluetooth` (macOS), and the
  `winrt-windows-*` packages (Windows).

### Changed

- Address auto-detection depends on the backend. `rfcomm` and `iobluetooth` list connected devices
  from the system Bluetooth stack, and `winrt` and `bleak` scan for Sony audio LE advertisements.
  Detection runs only when a command connects to a device.
- The default backend is the first available backend in registration order (`rfcomm`,
  `iobluetooth`, `winrt`, and `bleak`).
- The `rfcomm` backend is available on Linux only. On Windows, `mdrtool backends` no longer lists
  it, and `winrt` is the default backend.
- `firmware update --method csr` and `firmware update --method mtk` report an error when the
  selected backend does not support RFCOMM.
- Bluetooth connection errors from the `bleak` backend are reported as one-line errors.

### Fixed

- Sound Affix waits for a classic port to finish closing before it reopens the port. Connect no
  longer fails right after Close.

## [0.0.1] - 2026-12-22

### Added

- Command-line control of Sony MDR ("Tandem") Bluetooth headphones over RFCOMM, Linux only.
- Automatic address selection. When exactly one compatible device is connected, its address is
  found over the BlueZ D-Bus interface, and `-a/--address` can be omitted.
- An async-first design with a synchronous sans-I/O protocol core (`encode`, `decode`,
  `FrameBuffer`, `Connection`) and an asynchronous with-I/O bridge (`Link`). The command-line layer
  runs the async work with `asyncio.run`.
- A pluggable asynchronous Bluetooth transport: a `Transport` abstract base class with a backend
  registry, and a default `rfcomm` backend built on the standard library socket. `default_backend`
  auto-detects the backend for the platform and raises `UnsupportedPlatform` when none is available.
- Commands for multipoint, speak to chat, adaptive sound control, noise cancelling and ambient
  sound, the equaliser, voice guidance, the NC/AMB button, auto power off, battery, codec, device
  info, the settings toggles, backup and restore, and a raw sender.
- Firmware container header parsing and the update lookup, including the category and service
  identifiers and the `info.xml` URL.
- Decryption of the `info.xml` body (AES for `ENC0003`, 3DES for `ENC0002`) with user-supplied keys,
  digest verification, and parsing with `defusedxml` to read the firmware distribution and the
  localised update notices. The cipher's key comes from `--aes-key` or `--des3-key` as a hex string,
  or from the `aes-key` or `des3-key` entry in `config.toml` (a single byte value, an array of byte
  values, or a hex string). `firmware fetch-info --show-xml` prints the full decrypted body. The
  configuration file also provides default `category-id` and `service-id` values that stand in for
  the device read.
- Firmware flashing behind `--force` over three stacks: Tandem FOTA, CSR GAIA, and Airoha RACE. The
  update command flashes a local `.bin`, or downloads the firmware identified in the decrypted
  `info.xml` when no file is provided.
- Selection of the update notice for the current POSIX locale.
- Sound Affix, a browser app in `webbt/` for Chromium-based browsers (version 117 or later),
  published to GitHub Pages at <https://tatsh.github.io/mdrtool/webbt/>. The app supports protocol
  v2 only and does not update firmware.
  - Classic Bluetooth headphones connect over RFCOMM through Web Serial. Headphones paired as LE
    Audio connect over the MDR over GATT service through Web Bluetooth.
  - Only features matching the support functions a device announces are shown: battery, codec, DSEE
    status, noise cancelling and ambient sound (mode, level, voice focus, and noise adaptation),
    equaliser (presets, ULT mode, bands, and bass level), speak to chat, button functions, voice
    guidance, paired devices (multipoint connect and disconnect, and pairing mode), on/off settings,
    auto power off, and power off.
  - Live updates from device notifications.
  - Several devices connected at once, with a device selector. Known devices connect on page load
    and can be forgotten.
  - A link for each device (`#/device/...`). A refresh or a bookmark opens the same device.
  - The last known settings show at once when switching devices and refresh in the background.
  - Installable as an app and usable offline after the first visit.
  - Only one window connects devices at a time; other windows wait and take over when it closes.

[unreleased]: https://github.com/Tatsh/mdrtool/compare/v0.0.1...HEAD
[0.0.1]: https://github.com/Tatsh/mdrtool/releases/tag/v0.0.1
