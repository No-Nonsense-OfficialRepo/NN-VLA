# No-Nonsense Virtual LAN Adapter (NNVLA)

Standalone Windows room tunnelling UI using the No-Nonsense LAN Launcher theme and its existing VLA room protocol components. The borderless window starts at 320 × 320 and can be dragged taller to show more users at once; the room and options views scroll when needed. This repository is a **development build**, not a complete distributable release.

## Download a test build

[Download NN VLA v1.0.17 for Windows x64](https://github.com/No-Nonsense-OfficialRepo/NN-VLA-Test-Build/releases/download/v1.0.17/NNVLA-v1.0.17-Portable-Windows-x64.zip)

Extract the full ZIP. NN VLA supports Program Files and Program Files (x86). It stores per-user data in `%LOCALAPPDATA%\NN VLA` for protected locations and in `NN VLA Data` beside the EXE for writable portable folders.

Open NN VLA and choose **Settings → Force Setup** on a new PC or after moving the app. Each click requests administrator access from Windows and runs setup. Keep the app, `NN VLA Data` and `Prepare this PC` together when moving folders. [Setup guide](PREPARE-PC.md)

## Implemented source

- The main screen offers Host and Join. Open Settings with the gear icon to run Force Setup.
- In a room, Settings shows the active VLA adapter profile and offers a switch between Public and Private. Private is recommended for LAN game discovery.
- Host and Join keep the selected role for the current run. Close and reopen the app to choose the other role. Use Back to return from Settings.
- Hosts manage blocked users from Settings.
- Signed LAN discovery, 16-hex room-key joining, optional password admission with approval after three wrong attempts, and a room-scoped blacklist.
- Copyable room keys and VLA IPs, profile name and avatar, room roster, peer TCP round-trip checks, kick-only or kick-and-block, and a basic network diagnostic.
- Profile name edits stay in the field while the roster updates. The picture editor supports NNLL-style square crop, zoom, and drag-to-pan, with its actions fitting the compact window; saved names and avatars update connected peers. Checkbox indicators are 13 px.
- Room action buttons use green for opening/joining, amber with Retry after errors, and red for closing/leaving. There is no separate status row; hovering the action shows its status and guidance in NNLL-style help.
- Leaving or closing a room tears down its connection state. The window and EXE use NNLL's icon; UI controls and fonts are copied from NNLL.

## Current release blockers

The copied native backend still uses NNLL's `LanLauncherVLA` service identity, paths, elevation helper, and shared driver ownership records. This app must have its own native service build, package manifest, and owner checks before its requested **Remove VLA on exit** setting can be enabled. The setting is shown disabled in this development UI. Automatic deletion of NNLL's service would be unsafe.

Use the same NN VLA version on both PCs. A clean-PC setup and two-PC room test remain outstanding.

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
