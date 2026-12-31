"""Offline, console-based setup for the standalone NN VLA preview."""
from __future__ import annotations

import argparse
import json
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
    mode.add_argument("--guided", action="store_true", help="Run from the NN VLA setup screen.")
    mode.add_argument("--set-profile", nargs=3, metavar=("ROOM", "ADDRESS", "CATEGORY"))
    args = parser.parse_args()
    interactive = not (args.check or args.validate_package or args.guided or args.set_profile)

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
                raise RuntimeError("Open your NN VLA app and select Settings > Force Setup to choose the correct copy.")
        if app:
            app = pc_setup.verified_app(str(app.resolve()))
        elif args.guided or args.set_profile:
            raise RuntimeError("The room app path is missing.")
        if args.set_profile:
            network_id, address, target = args.set_profile
            if target not in ("Public", "Private"):
                raise ValueError("Choose Public or Private.")
            run_elevated("set_vla_profile", handler=pc_setup.prepare, request_elevation=True,
                         app=str(app), network_id=network_id, address=address, target=target)
            return 0
        # Force Setup requests elevation immediately, including on a healthy PC.
        # The standalone console retains its read-only preflight.
        report = None
        if not args.guided:
            report = pc_setup.check_pc(app)
            print("NN VLA | Prepare this PC", flush=True)
        if not args.check and (args.guided or report.needs_setup):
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
            run_elevated("prepare_vla", handler=pc_setup.prepare, request_elevation=args.guided,
                         grant_access=grant_access,
                         user_sid=installer._current_user_sid(), app=str(app) if app else "")
            check_service(wait=True)
            report = pc_setup.check_pc(app)
        incomplete = report.needs_setup or report.needs_attention
        if args.guided:
            print(json.dumps(report.rows))
        else:
            for row in report.rows:
                print(row["title"], row["detail"], flush=True)
            if incomplete:
                print("Needs attention. Review the results above.")
            else:
                print("Local checks passed." if app else "VLA service ready. For room firewall checks, use Settings > Force Setup in NN VLA.")
        return 1 if incomplete else 0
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
