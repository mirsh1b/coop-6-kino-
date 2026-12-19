"""Discover shareable host links without a probe to the Internet or a configured address."""
from __future__ import annotations

import ipaddress
import json
import os
import socket
import subprocess
from collections.abc import Iterable


def ranked_links(records: Iterable[tuple[str, str]], port: int) -> list[dict]:
    """Prefer a named Radmin adapter; a guessed address is never labelled verified."""
    if not 0 < port < 65536:
        raise ValueError("port")
    unique: dict[str, tuple[int, str]] = {}
    local_ranges = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))
    for name, value in records:
        try:
            ip = ipaddress.IPv4Address(value)
        except (ValueError, TypeError):
            continue
        if ip.is_loopback or ip.is_unspecified or ip.is_multicast or ip.is_link_local or ip.is_reserved:
            continue
        # The verified adapter name outranks all guesses. Avoid listing public and
        # tunnel interfaces indiscriminately when no Radmin adapter was found.
        is_radmin = "radmin" in str(name).casefold()
        is_old_vpn_range = ip in ipaddress.IPv4Network("26.0.0.0/8")
        if not is_radmin and not (is_old_vpn_range or any(ip in r for r in local_ranges)):
            continue
        rank = 0 if is_radmin else 1 if is_old_vpn_range else 2
        label = "Radmin VPN" if is_radmin else "Возможный адрес VPN" if rank == 1 else "Локальная сеть"
        k = str(ip)
        if k not in unique or rank < unique[k][0]:
            unique[k] = (rank, label)
    rows = sorted(unique.items(), key=lambda row: (row[1][0], int(ipaddress.IPv4Address(row[0]))))
    return [{"label": label, "url": f"http://{ip}:{port}/", "preferred": i == 0}
            for i, (ip, (_, label)) in enumerate(rows)]


def _windows_records() -> list[tuple[str, str]]:
    # No elevated permissions, DNS query or firewall change. UTF-8 output even on
    # systems whose active Windows console code page is not UTF-8.
    script = (
        "[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"
        "@(Get-NetIPAddress -AddressFamily IPv4 -ErrorAction Stop | "
        "Where-Object {$_.AddressState -eq 'Preferred'} | "
        "Select-Object InterfaceAlias,IPAddress) | ConvertTo-Json -Compress"
    )
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, timeout=4, check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        parsed = json.loads(res.stdout.decode("utf-8-sig"))
        rows = [parsed] if isinstance(parsed, dict) else parsed
        if not isinstance(rows, list):
            return []
        return [(r["InterfaceAlias"], r["IPAddress"]) for r in rows if isinstance(r, dict)
                and isinstance(r.get("InterfaceAlias"), str) and isinstance(r.get("IPAddress"), str)]
    except (OSError, ValueError, subprocess.SubprocessError):
        return []


def discover_links(port: int) -> list[dict]:
    records = _windows_records() if os.name == "nt" else []
    if records:
        known = ranked_links(records, port)
        if known:
            return known  # no hostname/DNS query for an available Windows adapter
    try:
        for entry in socket.getaddrinfo(socket.gethostname(), 0, socket.AF_INET, socket.SOCK_STREAM):
            records.append(("", entry[4][0]))
    except OSError:
        pass
    return ranked_links(records, port)
