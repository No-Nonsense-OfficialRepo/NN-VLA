# GitHub upload packages

Run the app and offline setup builds before running `package-github.ps1`.

| File | Contents |
| --- | --- |
| `github-upload/NNVLA-v<version>-Portable-Windows-x64.zip` | Windows x64 room app, offline Prepare this PC tool, service, signed driver and notices. |
| `github-upload/NN-VLA-v<version>-source.zip` | App and setup source, build scripts, and the exact native runtime inputs under `vendor/vla`. |
| `dist/NN-VLA-Prepare-this-PC-Windows-x64.zip` | Setup on its own for users who already have the app EXE. |
| `github-upload/SHA256SUMS.txt` | SHA-256 values for all three ZIPs. |

Attach these files to the test-build prerelease. The portable ZIP is the Windows download. First-time users extract it in full and run **Prepare this PC** before opening NN VLA. The source repository includes the setup source and native runtime inputs.
