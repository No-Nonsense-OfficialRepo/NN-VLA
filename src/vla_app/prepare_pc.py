"""Offline, console-based setup for the standalone NN VLA preview."""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

from silent_tunnel import installer
from silent_tunnel.admin_actions import run_admin_child
from silent_tunnel.errors import ServiceError
from silent_tunnel.local import LocalClient


def check_service(wait: bool = False) -> None:
    client = LocalClient()
    deadline = time.monotonic() + (15 if wait else 0)
    while True:
        try:
            if client.status().get("address"):
                return
            raise ServiceError("The service returned no device address.")
        except ServiceError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.5)


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "--lan-admin-action":
        return run_admin_child(sys.argv[2])

    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check readiness without changing this PC.")
    mode.add_argument("--validate-package", action="store_true", help="Verify the bundled service and driver files.")
    args = parser.parse_args()
    interactive = not (args.check or args.validate_package)

    try:
        if not installer.is_windows():
            raise RuntimeError("Prepare this PC requires Windows x64.")
        if args.validate_package:
            package = installer.bundled_package_path()
            if package is None:
                raise RuntimeError("The bundled native VLA package is missing. Extract the whole ZIP.")
            installer.validate_package(package)
            print("Bundled VLA package and signed driver verified.")
            return 0

        print("NN VLA | Prepare this PC", flush=True)
        installed = installer.is_installed() and not installer.installation_pending()
        if interactive:
            if not installed:
                print("This installs the private VLA Windows service and signed network driver from this folder. "
                      "Setup works offline and requires Windows administrator approval.")
                input("Press Enter to continue, or close this window to cancel. ")
                installer.install(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Temp", print)
            print("Checking the VLA service…", flush=True)
            installer.start_service()
        elif not installed:
            raise RuntimeError("The compatible VLA service and driver are missing or setup is incomplete.")

        check_service(wait=interactive)
        print("Ready. You can now open NN VLA and create or join a room.")
        return 0
    except Exception as exc:
        print(f"Setup failed: {exc}", file=sys.stderr)
        return 1
    finally:
        if interactive and sys.stdin.isatty():
            try:
                input("Press Enter to close. ")
            except (EOFError, KeyboardInterrupt):
                pass


if __name__ == "__main__":
    raise SystemExit(main())
