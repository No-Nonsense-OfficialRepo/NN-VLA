# No-Nonsense Virtual LAN Adapter (NNVLA)

Standalone Windows room tunnelling UI using the No-Nonsense LAN Launcher theme and its existing VLA room protocol components. The borderless window starts at 320 × 320 and can be dragged taller to show more users at once; the room and options views scroll when needed. This repository is a **development build**, not a complete distributable release.

## Download a test build

1. Download and fully extract `NNVLA-v1.0.11-Portable-Windows-x64.zip` to a writable folder. [NNVLA v1.0.11 Portable Test Build](https://github.com/No-Nonsense-OfficialRepo/NN-VLA-Test-Build/releases/tag/v1.0.11-portable)
2. On each new Windows PC, run `Prepare this PC\Prepare this PC.exe` from the extracted folder. Approve the administrator prompt if asked and wait for **Ready**. Setup uses the included VLA service and signed driver offline.
3. Open `NN VLA V1.0.11.exe` to host or join. The app and its `NN VLA Data` folder can be moved together. The Windows service and driver are installed once per PC.

## Implemented source

- Host or Join from one window; Host and Join share an Options screen.
- Host and Join keep the selected role for the current run. Close and reopen the app to choose the other role; Options has a return control.
- Hosts manage blocked users from Options; the Host view keeps the room action full width.
- Signed LAN discovery, 16-hex room-key joining, optional password admission with approval after three wrong attempts, and a room-scoped blacklist.
- Copyable room keys and VLA IPs, profile name and avatar, room roster, peer TCP round-trip checks, kick-only or kick-and-block, and a basic network diagnostic.
- Profile name edits stay in the field while the roster updates. The picture editor supports NNLL-style square crop, zoom, and drag-to-pan, with its actions fitting the compact window; saved names and avatars update connected peers. Checkbox indicators are 13 px.
- Room action buttons use green for opening/joining, amber with Retry after errors, and red for closing/leaving. There is no separate status row; hovering the action shows its status and guidance in NNLL-style help.
- Leaving or closing a room tears down its connection state. The window and EXE use NNLL's icon; UI controls and fonts are copied from NNLL.

## Current release blockers

The copied native backend still uses NNLL's `LanLauncherVLA` service identity, paths, elevation helper, and shared driver ownership records. This app must have its own native service build, package manifest, and owner checks before its requested **Remove VLA on exit** setting can be enabled. The setting is shown disabled in this development UI. Automatic deletion of NNLL's service would be unsafe.

The portable ZIP includes the offline setup tool. The app advertises version 1.0.11 and supports rooms between matching NN VLA clients. A clean-PC setup and two-PC room test remain outstanding.

## Build on Windows

Use Windows x64 Python 3.15.0 and PowerShell 7. Build the app, build the setup tool from `vendor/vla`, then package both into the portable ZIP.

```powershell
$python = 'C:\path\to\python.exe'
.\build.ps1 -Python $python
.\build-prepare-pc.ps1 -Python $python
.\package-github.ps1
```

The app build installs dependencies from `build-requirements.lock`, writes the EXE and its smoke-test record under `dist/`, and bumps the patch version when rebuilding the same version. The packaging script verifies the native files and writes the portable and source ZIPs to `github-upload/`.

## Run from source

From the project root in PowerShell with Windows x64 Python 3.15:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = (Resolve-Path .\src).Path
.\.venv\Scripts\python.exe -m vla_app
```

Run the source UI check with `.\.venv\Scripts\python.exe tests\ui_smoke.py`. Hosting or joining still requires a compatible native VLA service already installed on the PC.

See [GITHUB_UPLOAD.md](GITHUB_UPLOAD.md) for the prepared source and preview release packages.

## Source and licences

Network modules and QML assets derive from the No-Nonsense LAN Launcher source. The project licence, native-package origin, and third-party notices are included. [Source provenance](SOURCE-PROVENANCE.md) · [Licence](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
