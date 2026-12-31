"""Read-only PC checks and the standalone setup tool's fixed Windows operation."""
from __future__ import annotations

import hashlib
import json
import socket
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from silent_tunnel import backend, installer
from silent_tunnel.errors import ServiceError
from silent_tunnel.local import LocalClient


def setup_exe() -> Path:
    return Path(sys.executable).resolve().parent / "Prepare this PC" / "Prepare this PC.exe"


def verified_app(path: str) -> Path:
    """Accept a moved or renamed copy of the exact app shipped with this tool."""
    app = Path(path)
    if not app.is_absolute() or app.suffix.lower() != ".exe":
        raise ValueError("Choose the NN VLA Windows executable.")
    installer._no_links(app)
    manifest = Path(sys._MEIPASS) / "app-manifest.json"
    expected = json.loads(manifest.read_text("utf-8-sig"))["sha256"]
    with app.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError("Use Prepare this PC from the same ZIP as your NN VLA app.")
    return app


# COM permits a normal user to read the rules. Only the elevated setup process
# writes them. Pass paths as data so apostrophes and spaces are harmless.
_FIREWALL = r"""
$ErrorActionPreference = 'Stop'
$request = [Console]::In.ReadToEnd() | ConvertFrom-Json
$policy = New-Object -ComObject HNetCfg.FwPolicy2
$rules = @($policy.Rules)
$programs = @($request.rules | ForEach-Object { $_.program })
$blocks = @($rules | Where-Object {
    $_.Enabled -and $_.Action -eq 0 -and $_.ApplicationName -in $programs -and
    ($_.Profiles -band $policy.CurrentProfileTypes)
})
$missing = @()
foreach ($spec in $request.rules) {
    $matches = @($rules | Where-Object {
        $_.Name -eq $spec.name -and $_.ApplicationName -eq $spec.program -and
        $_.Enabled -and $_.Direction -eq $spec.direction -and $_.Action -eq 1 -and
        $_.Profiles -eq 2147483647 -and $_.Protocol -eq $spec.protocol -and
        $_.LocalPorts -eq $spec.local -and $_.RemotePorts -eq $spec.destination -and
        ($_.RemoteAddresses -replace '/255\.255\.0\.0','/16') -eq $spec.remote
    })
    if ($matches.Count) { continue }
    $missing += $spec.name
    if (!$request.apply) { continue }
    $rule = New-Object -ComObject HNetCfg.FWRule
    $rule.Name = $spec.name
    $rule.ApplicationName = $spec.program
    $rule.Direction = $spec.direction
    $rule.Action = 1
    $rule.Profiles = 2147483647
    $rule.Protocol = $spec.protocol
    $rule.LocalPorts = $spec.local
    $rule.RemotePorts = $spec.destination
    $rule.RemoteAddresses = $spec.remote
    $rule.Enabled = $true
    if ($spec.name -like 'NN VLA *') {
        $rule.Grouping = 'NN VLA'
        $old = @($rules | Where-Object Name -eq $spec.name)
        if ($old | Where-Object Grouping -ne 'NN VLA') { throw 'Conflicting firewall rule name.' }
        if ($old.Count -eq 1) {
            $old[0].ApplicationName = $spec.program
            $old[0].Direction = $spec.direction
            $old[0].Action = 1
            $old[0].Profiles = 2147483647
            $old[0].Protocol = $spec.protocol
            $old[0].LocalPorts = $spec.local
            $old[0].RemotePorts = $spec.destination
            $old[0].RemoteAddresses = $spec.remote
            $old[0].Enabled = $true
            continue
        }
        if ($old.Count -gt 1) { throw 'Duplicate NN VLA rules. Ask your administrator to check the firewall.' }
    }
    $policy.Rules.Add($rule)
}
ConvertTo-Json -InputObject @{missing=$missing; blocked=($blocks.Count -gt 0)} -Compress
"""


ROOM_PORTS = {"TCP": (47800, 47802, 47807, 47808), "UDP": (47801, 47806)}


def occupied_ports() -> list[str]:
    """Only used before joining. Never interrupt another application's listener."""
    busy = []
    for protocol, ports in ROOM_PORTS.items():
        kind = socket.SOCK_STREAM if protocol == "TCP" else socket.SOCK_DGRAM
        for port in ports:
            with socket.socket(socket.AF_INET, kind) as sock:
                try:
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                    sock.bind(("0.0.0.0", port))
                except OSError:
                    busy.append(f"{protocol} {port}")
    return busy


def firewall_status(app: Path | None, *, apply=False) -> dict:
    service = backend.install_home() / backend.SERVICE_EXECUTABLE
    rules = [dict(name=name, program=str(service), protocol=17, direction=direction,
                  local="*", destination="*", remote="*")
             for name, direction in (("LanLauncherVLA-Transport-In", 1), ("NN VLA Transport Out", 2))]
    if app:
        for protocol, ports in ROOM_PORTS.items():
            numbers = ",".join(map(str, ports))
            for direction, suffix in ((1, "In"), (2, "Out")):
                rules.append(dict(name=f"NN VLA Room {protocol} {suffix}", program=str(app),
                                  protocol=6 if protocol == "TCP" else 17, direction=direction,
                                  local=numbers if direction == 1 else "*",
                                  destination=numbers if direction == 2 and protocol == "TCP" else "*",
                                  remote="LocalSubnet,10.147.0.0/16"))
    powershell = installer._system_tool(r"WindowsPowerShell\v1.0\powershell.exe")
    result = subprocess.run([powershell, "-NoProfile", "-NonInteractive", "-Command", _FIREWALL],
                            input=json.dumps({"rules": rules, "apply": apply}).encode("ascii"),
                            capture_output=True, timeout=25, creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise RuntimeError("Windows could not update the firewall rules." if apply else
                           "Windows could not check the firewall rules.")
    return json.loads(result.stdout)


def installed() -> bool:
    return installer.is_installed() and not installer.installation_pending()


def prepare(payload: dict) -> None:
    """Only the dedicated setup tool dispatches this operation after consent."""
    if payload.get("action") == "set_vla_profile":
        from lantool.netcore.adapter import room_profile
        verified_app(payload["app"])
        installer._require_owned_service()
        room_profile(payload["network_id"], payload["address"], payload["target"])
        return
    if payload.get("action") != "prepare_vla":
        raise ValueError("Unknown setup operation.")
    app = verified_app(payload["app"]) if payload.get("app") else None
    if not installed():
        package = installer.bundled_package_path()
        if package is None:
            raise RuntimeError("Extract the full ZIP, including the Prepare this PC folder.")
        installer.install_native_package(package, payload["user_sid"])
    else:
        installer.start_service()
        if payload.get("grant_access"):
            installer._grant_vla_token_access(payload["user_sid"])
    firewall_status(app, apply=True)


@dataclass
class PCReport:
    rows: list[dict]
    needs_setup: bool = False
    needs_attention: bool = False


def check_pc(app: Path | None) -> PCReport:
    rows = []
    if not installed():
        return PCReport([{"title": "VLA setup needed", "detail": "Install or finish the VLA service and signed driver."}],
                        needs_setup=True)
    rows.append({"title": "Service and driver", "detail": "Verified"})
    client = LocalClient(timeout=3)
    try:
        service = client.status()
        if not service.get("address"):
            raise ServiceError("The service has no device address yet.")
    except ServiceError as exc:
        rows.append({"title": "VLA service", "detail": str(exc)})
        return PCReport(rows, needs_setup=True)
    report = PCReport(rows)
    if not service.get("online"):
        rows.insert(0, {"title": "VLA offline", "detail": "Check your internet connection."})
        report.needs_attention = True
    elif service.get("tcpFallbackActive"):
        rows.insert(0, {"title": "TCP fallback active", "detail": "Check outbound UDP on this network."})
        report.needs_attention = True
    else:
        rows.append({"title": "VLA connection", "detail": "Online"})
    try:
        roots = [p for p in client.peers() if p.get("role") in ("PLANET", "MOON")]
        active = sum(any(path.get("active") for path in p.get("paths", [])) for p in roots)
        detail = f"{active} of {len(roots)} with active paths" if roots else "Waiting for a connection."
        if not active:
            report.needs_attention = True
            if roots:
                detail += ". Check outbound UDP or try another network."
        rows.append({"title": "VLA root servers", "detail": detail})
    except ServiceError as exc:
        rows.append({"title": "Root server check", "detail": str(exc)})
        report.needs_attention = True
    try:
        firewall = firewall_status(app)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
        rows.append({"title": "Firewall check failed", "detail": str(exc)})
        report.needs_setup = True
        return report
    if firewall["blocked"]:
        report.needs_attention = True
        rows.insert(0, {"title": "Firewall block detected",
                        "detail": "Ask your administrator to review the block for NN VLA or vla-service.exe."})
    if firewall["missing"]:
        report.needs_setup = True
        rows.insert(0, {"title": "Firewall needs setup",
                        "detail": "Allow VLA and this copy of the room app. Run setup again after moving the EXE."})
    else:
        rows.append({"title": "Windows Firewall", "detail": "Rules match this copy." if app else "VLA service allowed."})
    return report
