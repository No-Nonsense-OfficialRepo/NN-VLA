NN VLA | Prepare this PC

Offline setup for NN VLA on Windows x64.

1. Extract the whole ZIP. Keep the Prepare this PC folder beside NN VLA.
2. Open NN VLA and choose Settings > Force Setup. Approve the Windows administrator prompt when it appears. Setup runs automatically and shows the results.
3. Check the results, then select Host > Open Room or Join. Repeat Force Setup after moving or renaming the EXE.

In Program Files and Program Files (x86), NN VLA saves each user's settings in %LOCALAPPDATA%\NN VLA. In a writable portable folder, it uses NN VLA Data beside the app. Keep that data folder with the app when moving a portable copy.

Setup checks the service, signed driver, local access and firewall rules. It allows UDP transport for the VLA service and room traffic for the matching app on the local network and VLA subnet. If a different shared driver is installed, setup reports the conflict.

After hosting or joining a room, open Settings to see the current VLA adapter profile. Choose Switch to Private or Switch to Public and approve the Windows prompt. Private is recommended for LAN game discovery. A direct VLA path depends on both networks.

The roster shows the route from this PC and the round-trip time for each peer. Relayed means a peer answered without an active direct path. No reply means the ping test timed out. A network or router can still require a relay.

You can also run Prepare this PC.exe from its folder. From PowerShell, use `& '.\Prepare this PC.exe' --check` for read-only checks or `& '.\Prepare this PC.exe' --validate-package` to verify the bundled files.
