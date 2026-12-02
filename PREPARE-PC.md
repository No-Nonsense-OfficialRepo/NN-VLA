NN VLA | Prepare this PC

One-time offline setup for the NN VLA v1.0.11 standalone preview on Windows x64.

1. Extract the whole ZIP. Keep the _internal folder beside Prepare this PC.exe.
2. Open Prepare this PC.exe from your usual Windows account. Press Enter when prompted and approve the Windows administrator prompt.
3. Wait for Ready, then open NN VLA and select Host > Open Room or Join.

Setup checks the bundled service and signed driver, installs the private LanLauncherVLA service and its transport firewall rule, and checks that your account can reach the service. It uses the same native package as No-Nonsense LAN Launcher v0.9.63. If a different shared driver is already installed, setup leaves it in place and reports the conflict.

If setup reports an error, copy the Setup failed message before closing the window. From PowerShell, you can run `& '.\Prepare this PC.exe' --check` to check readiness or `& '.\Prepare this PC.exe' --validate-package` to verify the bundled files.
