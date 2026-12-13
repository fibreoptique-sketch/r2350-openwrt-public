#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 fibreoptique-sketch
# SPDX-License-Identifier: MIT
"""Compare two native odhcpd builds in an isolated Linux network namespace."""

import argparse
from pathlib import Path
import socket
import struct
import subprocess
import tempfile
import time


ULA = "fd42:4242:4242:1::1"
ETH_IPV6 = 0x86DD


def ip(*arguments):
    subprocess.run(["ip", *arguments], check=True)


def read_advertisement(receiver):
    deadline = time.monotonic() + 10
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("No router advertisement received")
        receiver.settimeout(remaining)
        frame = receiver.recv(2048)
        if len(frame) >= 70 and frame[12:14] == b"\x86\xdd" and frame[20] == 58 and frame[54] == 134:
            break
    lifetime = struct.unpack_from("!H", frame, 60)[0]
    prefixes, dns = [], []
    offset = 70
    end = 54 + struct.unpack_from("!H", frame, 18)[0]
    if end > len(frame):
        raise ValueError("Truncated router advertisement")
    while offset + 2 <= end:
        kind, units = frame[offset:offset + 2]
        size = units * 8
        if size == 0 or offset + size > end:
            raise ValueError("Invalid router advertisement option length")
        if kind == 3 and size == 32:
            prefixes.append(struct.unpack_from("!II", frame, offset + 4))
        if kind == 25 and size >= 24:
            dns.append(struct.unpack_from("!I", frame, offset + 4)[0])
        offset += size
    return lifetime, prefixes, dns


def run_case(executable, lifetime):
    with tempfile.TemporaryDirectory(prefix="odhcpd-ra-zero-") as directory:
        config = Path(directory)
        (config / "dhcp").write_text(f"""
config odhcpd 'odhcpd'
    option piodir '{config}'
config dhcp 'lab'
    option interface 'lab'
    option ifname 'test-ra'
    option ra 'server'
    option ra_lifetime '{lifetime}'
    option ra_mininterval '3'
    option ra_maxinterval '4'
    list dns '{ULA}'
""", encoding="utf-8")
        (config / "network").touch()
        (config / "system").touch()
        with socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(ETH_IPV6)) as receiver:
            receiver.bind(("test-client", 0))
            command = [executable, "-f", "-l", "7", "-c", config]
            with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as log:
                daemon = subprocess.Popen(command, stdout=log, stderr=log)
                try:
                    advertised = read_advertisement(receiver)
                finally:
                    daemon.terminate()
                    try:
                        daemon.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        daemon.kill()
                        daemon.wait()
                    log.seek(0)
                    log_text = log.read()
                warnings = log_text.count("No default route present")
        return advertised, warnings > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="Native odhcpd executable from the base revision")
    parser.add_argument("candidate", type=Path, help="Native odhcpd executable with the candidate change")
    args = parser.parse_args()
    executables = [args.baseline.resolve(), args.candidate.resolve()]
    for executable in executables:
        if not executable.is_file():
            parser.error(f"Executable file missing: {executable}")
    if socket.if_nameindex() != [(1, "lo")]:
        parser.error("Use a fresh network namespace containing only loopback")

    ip("link", "add", "test-ra", "type", "veth", "peer", "name", "test-client")
    ip("link", "set", "test-ra", "up")
    ip("link", "set", "test-client", "up")
    ip("-6", "addr", "add", f"{ULA}/64", "dev", "test-ra", "nodad")

    for lifetime, expected_warnings in ((0, (True, False)), (2700, (True, True))):
        results, warnings = [], []
        for label, executable in zip(("baseline", "candidate"), executables):
            advertised, warned = run_case(executable, lifetime)
            results.append(advertised)
            warnings.append(warned)
            router_lifetime, prefixes, dns = advertised
            print(f"{label} configured={lifetime} router={router_lifetime} PIO={prefixes} RDNSS={dns} warning={warned}",
                  flush=True)
        router_lifetime, prefixes, dns = results[1]
        if results[0] != results[1] or router_lifetime != 0 or not prefixes or not dns:
            raise SystemExit(f"Unexpected advertised lifetimes for configured lifetime {lifetime}")
        if tuple(warnings) != expected_warnings:
            raise SystemExit(f"Unexpected warning behavior for configured lifetime {lifetime}")


if __name__ == "__main__":
    main()
