# NN VLA 1.0.12 portable preview

This is a Windows x64 development preview of the standalone No-Nonsense room UI.

- Borderless 320 px wide window, vertically resizable to show more room members.
- Host or Join room controls, passwords, room keys, roster, blocking, diagnostics, and profile editing.
- NNLL style profile picture crop, zoom, and pan. Name and picture changes propagate to connected peers.
- The compact crop dialog and 13 px checkbox indicators fit the 320 × 320 starting window.

On a new PC or after moving the app, extract the full ZIP and open **Options → Complete setup**. Review the results and approve the changes when prompted. Setup can install the service and signed driver offline, start the service and update firewall rules for this copy. Keep the **Prepare this PC** folder with the app.

The roster checks peer paths immediately and in parallel. It shows the route from this PC and the measured round-trip time. Relayed peers are checked more often. Direct connections depend on both networks.

The app and setup executable are unsigned. The app passed its packaged window smoke test. Setup verified the bundled signed driver and reached an existing VLA service. Fresh-PC installation and a two-PC Host/Join test remain unverified.

Source and licence information: `README.md`, `SOURCE-PROVENANCE.md`, `THIRD_PARTY_NOTICES.md`, and `LICENSE` in the source archive.
