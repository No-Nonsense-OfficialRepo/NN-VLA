NN VLA | Prepare this PC

Offline setup for NN VLA on Windows x64.

1. Extract the whole ZIP to a writable folder. Keep the Prepare this PC folder beside NN VLA.
2. Open NN VLA and choose Options > Complete setup. Review the checks and choose Apply when prompted. Approve the Windows administrator prompt if asked.
3. Check the results, then select Host > Open Room or Join. Repeat Complete setup after moving or renaming the EXE.

Setup checks the service, signed driver, local access and firewall rules. It allows UDP transport for the VLA service and room traffic for the matching app on the local network and VLA subnet. If a different shared driver is installed, setup reports the conflict.

The roster shows the route from this PC and the round-trip time for each peer. Relayed means a peer answered without an active direct path. No reply means the ping test timed out. A network or router can still require a relay.

You can also run Prepare this PC.exe from its folder. From PowerShell, use `& '.\Prepare this PC.exe' --check` for read-only checks or `& '.\Prepare this PC.exe' --validate-package` to verify the bundled files.
