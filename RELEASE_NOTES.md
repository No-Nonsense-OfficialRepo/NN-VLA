# NN VLA 1.0.11 portable preview

This is a Windows x64 development preview of the standalone No-Nonsense room UI.

- Borderless 320 px wide window, vertically resizable to show more room members.
- Host or Join room controls, passwords, room keys, roster, blocking, diagnostics, and profile editing.
- NNLL style profile picture crop, zoom, and pan. Name and picture changes propagate to connected peers.
- The compact crop dialog and 13 px checkbox indicators fit the 320 × 320 starting window.

The portable ZIP includes the room app and **Prepare this PC**, which installs the included native service and signed driver offline. On a new PC, extract the entire ZIP, run `Prepare this PC\Prepare this PC.exe`, and wait for **Ready** before opening NN VLA. The app and data folder can move together. The Windows service and driver are installed once per PC. Automatic removal is disabled because this preview shares the service with NN LAN Launcher.

The app and setup executable are unsigned. The app passed its packaged window smoke test. Setup verified the bundled signed driver and reached an existing VLA service. Fresh-PC installation and a two-PC Host/Join test remain unverified.

Source and licence information: `README.md`, `SOURCE-PROVENANCE.md`, `THIRD_PARTY_NOTICES.md`, and `LICENSE` in the source archive.
