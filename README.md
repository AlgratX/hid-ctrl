# HID-CTRL

English | [简体中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%2011-0f1115.svg)](#requirements)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/downloads/windows/)
[![Tests](https://img.shields.io/badge/tests-19%20passing-22c55e.svg)](tests/)

A small, light-themed desktop controller for USB HID relay boards on Windows 11.
It sends raw HID output reports to whichever interface you pick, so it works with
any board whose vendor documents the on/off byte sequences — no vendor SDK, no
driver, no cloud account.

![HID-CTRL main window](docs/screenshot.png)

> The interface is Simplified Chinese only. The application name, executable and
> configuration directory stay `HID-CTRL` even though the repository is
> `hid-ctrl`, so upgrades keep your saved device profiles.

## Features

- **Pick the exact interface.** HID enumeration often lists keyboards, mice and
  vendor-defined collections side by side; the list shows VID/PID, manufacturer,
  product, interface number and usage page, and nothing is selected or written
  automatically.
- **Raw hex commands.** Enter the complete output report for close and open,
  including the Report ID byte when the device uses one. Commands are validated
  and normalised before they are stored.
- **Manual control.** Close, open, or a single timed pulse.
- **Periodic cycling.** Interval, pulse width and an optional repeat count
  (`0` = run until stopped). The interval is start-to-start and the UI refuses
  an interval shorter than the pulse.
- **Safe teardown.** Stopping a task, disconnecting and quitting all try to send
  the open command first; the behaviour is a checkbox you can turn off.
- **Per-device profiles.** Commands are stored per VID/PID and reloaded when you
  select the device again.
- **Readable logs.** A timestamped log panel that keeps the last 5000 blocks,
  auto-scrolls only when you are already at the bottom, and can be cleared.
- **Adaptive layout.** Three columns at 1080 logical pixels and wider, two at
  720–1079, one below that, with vertical scrolling when the window is short.

## Requirements

- Windows 11 (Windows 10 should work; only 11 is tested).
- 64-bit Python 3.10 or newer. **Python 3.12 from [python.org](https://www.python.org/downloads/windows/)
  is recommended** — the bundled `setup.bat` looks for 3.12 first.
- A USB HID relay board whose vendor documents the output report bytes.
- Network access the first time dependencies are installed.

Runtime dependencies are `PySide6` (desktop UI) and `hidapi` (USB HID access),
both installed from `requirements.txt`.

## Quick start

Unzip or clone the project into an ordinary folder, then use the batch scripts.
They are written in English, handle paths containing spaces, and pause on
failure so the error stays on screen.

| Script | What it does |
| --- | --- |
| `start.bat` | Creates `.venv` and installs dependencies on first run, then launches the app. Reuses the environment afterwards. |
| `build.bat` | Installs build dependencies, runs the test suite, and produces a standalone `dist\HID-CTRL.exe` (no Python needed on the target machine). |
| `test.bat` | Runs the protocol, configuration and UI layout tests. |
| `setup.bat` | Installs and verifies the environment only. Successful or not, it prints the result and waits. |

If an existing `.venv` is broken (for example after moving or upgrading Python),
delete **only** that folder and run `setup.bat` again. Dependency installation
output is logged to `setup-pip.log`.

Build on Windows: PyInstaller cannot cross-compile a Windows executable.

### Without the batch scripts

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Or install it as a package and use the console entry point:

```bat
py -3.12 -m pip install .
hid-ctrl
```

## Usage

1. Plug in the USB HID relay, click **刷新设备** (refresh), and select the board
   using the VID/PID, product and interface details from the vendor. HID
   enumeration includes unrelated input devices; the app never guesses.
2. Type the complete close and open HID output reports in hex, including the
   Report ID (usually `00` when the device has none). The placeholders are
   format examples, **not** universal commands.
3. Save the command profile, then connect. Connecting does not send anything.
4. Use **闭合继电器** (close), **断开继电器** (open), **单次脉冲** (single pulse)
   or **启动循环** (start cycling). A single pulse uses the duration from the
   cycle panel. A repeat count of `0` means unlimited, and the interval may not
   be shorter than the pulse.
5. **停止任务并断开** (stop and disconnect) cancels timers and sends the open
   command. Disconnecting or quitting does the same by default.

## Configuration

| Item | Location |
| --- | --- |
| Device profiles and preferences | `%LOCALAPPDATA%\HID-CTRL\device_profiles.json` |
| Legacy profiles (read once, never modified) | `%LOCALAPPDATA%\HID RELAY\device_profiles.json` |
| Blank template | [`config/device_profiles.example.json`](config/device_profiles.example.json) |

Profiles are keyed by VID/PID, so two interfaces of the same board share one
stored command pair — **check the selected interface and its commands before
connecting**. The new location is always written to; the old `HID RELAY` file is
left untouched.

## Hardware and safety boundaries

- Boards differ in how they expect commands: some use output reports, some use
  feature reports. This project keeps the upstream output-report path and **does
  not claim compatibility with every HID relay**.
- There is **no state readback**. The UI shows the last command that was written
  successfully, not the physical contact state.
- Unplugging, sleep, crashes and power loss leave the hardware in whatever state
  the device itself decides.
- Test with the load disconnected first, and never send unknown bytes to a HID
  device you do not own or recognise.
- This is not a hard-real-time or safety-rated controller. Timed intervals are
  approximate: scheduling and USB writes add latency, and a single timer is
  capped at about 23.1 days.

## Project structure

```text
hid-ctrl/
  main.py
  start.bat / setup.bat / build.bat / test.bat
  hid_ctrl/
    app.py                  application bootstrap, palette, icon
    config.py               profile storage and legacy migration
    backends/               relay interface, hex parsing, HID transport
    ui/                     adaptive layout, light theme
    assets/                 pixel-art logo (PNG, ICO) and chevrons
  scripts/                  reproducible logo/chevron generation, screenshot
  config/                   blank profile template
  docs/                     README screenshot
  tests/                    protocol, configuration and layout tests
  requirements.txt / requirements-dev.txt / pyproject.toml
  NOTICE / LICENSE
```

## Development

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
```

The suite is hardware-free: it covers hex command parsing and rejection, HID
write-result handling with a stub transport, profile storage and legacy import,
theme tokens, bundled assets and the three-column/two-column/single-column
layout switch. `tests/test_ui.py` runs Qt with the `offscreen` platform plugin.

To regenerate the README screenshot:

```bat
.venv\Scripts\python.exe scripts\screenshot.py
```

It builds the real `MainWindow` without a relay attached and writes
`docs/screenshot.png` at 2x scale.

## License

MIT — see [LICENSE](LICENSE). This project builds on the earlier HID RELAY
codebase (Python / PySide6 / HID transport) by the same authors; see
[NOTICE](NOTICE) for attribution and third-party licenses.
