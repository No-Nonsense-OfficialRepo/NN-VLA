# NN VLA 1.0.17 portable preview

NN VLA can run from Program Files and Program Files (x86) under a standard Windows account. Protected locations use %LOCALAPPDATA%\NN VLA for per-user data. The portable ZIP contains the app, Read me.txt and the Prepare this PC folder.

This is a Windows x64 development preview of the standalone No-Nonsense room UI.

- Borderless 320 px wide window, vertically resizable to show more room members.
- Host or Join room controls, passwords, room keys, roster, blocking, diagnostics, and profile editing.
- NNLL style profile picture crop, zoom, and pan. Name and picture changes propagate to connected peers.
- The compact crop dialog and 13 px checkbox indicators fit the 320 × 320 starting window.

The main screen has two actions, **Host** and **Join**. On a new PC or after moving the app, extract the full ZIP and open **Settings → Force Setup**. Each click requests Windows administrator access and runs setup automatically. Setup can install the service and signed driver offline, start the service and update firewall rules for this copy. Keep the **Prepare this PC** folder with the app.

A brass scrollbar stays visible on the right whenever a screen or list has more content below.

Force Setup now reports TCP fallback, offline status and missing root paths separately from local setup. The read-only check reports when the network needs attention even if the service and firewall rules pass.

Settings shows the active room's VLA network profile and lets you switch between Public and Private. Private is recommended for LAN game discovery. Windows verifies the selected adapter before applying the change.

The roster checks peer paths immediately and in parallel. It shows the route from this PC and the measured round-trip time. Relayed peers are checked more often. Direct connections depend on both networks.

The app and setup executable are unsigned. The app passed its packaged window smoke test. Setup verified the bundled signed driver and reached an existing VLA service. Profile switching was tested in simulation. Fresh-PC installation, live profile changes and two-PC gameplay remain unverified.

Source and licence information: `README.md`, `SOURCE-PROVENANCE.md`, `THIRD_PARTY_NOTICES.md`, and `LICENSE` in the source archive.
