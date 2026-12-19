"""Which addresses a server on 0.0.0.0 can be reached at, so the warning can list them."""

from __future__ import annotations

import socket


def is_public(host: str) -> bool:
    return host not in ("127.0.0.1", "localhost", "::1")


def addresses() -> list[str]:
    """This machine's IPv4 addresses (LAN, VPN such as Tailscale), best effort, no dependencies."""
    found: set[str] = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            found.add(str(info[4][0]))
    except OSError:
        pass
    for probe in ("10.255.255.255", "100.100.100.100"):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect((probe, 1))
                found.add(s.getsockname()[0])
        except OSError:
            continue
    found.discard("0.0.0.0")
    return sorted(found, key=lambda a: (a.startswith("127."), a))
