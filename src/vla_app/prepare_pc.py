"""Offline, console-based setup for the standalone NN VLA preview."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from silent_tunnel import backend, installer
from silent_tunnel.admin_actions import run_admin_child, run_elevated
from silent_tunnel.errors import ServiceError
from silent_tunnel.local import LocalClient
from vla_app import pc_setup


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
        return run_admin_child(sys.argv[2], handler=pc_setup.prepare)

    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check readiness without changing this PC.")
    mode.add_argument("--validate-package", action="store_true", help="Verify the bundled service and driver files.")
    parser.add_argument("--app", type=Path, help="Path of the matching NN VLA executable.")
    parser.add_argument("--guided", action="store_true", help="Run from the NN VLA setup screen.")
    args = parser.parse_args()
    interactive = not (args.check or args.validate_package or args.guided)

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

        app = args.app
        if not app and getattr(sys, "frozen", False):
            candidates = list(Path(sys.executable).resolve().parents[1].glob("NN VLA V*.exe"))
            if len(candidates) == 1:
                app = candidates[0]
            elif len(candidates) > 1:
                raise RuntimeError("Open your NN VLA app and select Prepare PC to choose the correct copy.")
        if app:
            app = pc_setup.verified_app(str(app.resolve()))
        elif args.guided:
            raise RuntimeError("The room app path is missing.")
        print("NN VLA | Prepare this PC", flush=True)
        rows, needs_setup = pc_setup.check_pc(app)
        for row in rows:
            print(row["title"], row["detail"], flush=True)
        if needs_setup and not args.check:
            if interactive:
                print("Setup installs or starts the VLA service and signed driver as needed. "
                      "It allows VLA and the selected room app through Windows Firewall.")
                if app:
                    print(f"Room app: {app}")
                input("Press Enter to continue, or close this window to cancel. ")
            grant_access = False
            try:
                with (backend.default_home() / "authtoken.secret").open("rb"):
                    pass
            except PermissionError:
                grant_access = True
            except FileNotFoundError:
                pass
            run_elevated("prepare_vla", handler=pc_setup.prepare, grant_access=grant_access,
                         user_sid=installer._current_user_sid(), app=str(app) if app else "")
            check_service(wait=True)
            rows, needs_setup = pc_setup.check_pc(app)
            if needs_setup:
                raise RuntimeError(rows[0]["detail"])
        if needs_setup:
            return 1
        if any(row["title"] == "Firewall block detected" for row in rows):
            raise RuntimeError("A Windows Firewall block still applies. Ask your administrator to review it.")
        print("Ready." if app else "VLA service ready. For room firewall checks, use Prepare PC in NN VLA.")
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
