"""Visit log: one JSON line per request, for the "MUGS visitors" Grafana dashboard.

The line goes to stdout (logger `mugs_web.visit`), then journald and Loki on the
EliteDesk, which keep it 30 days. Fields:

  event     "visit"
  host      Host header: mugs.n8k.org (public, through Cloudflare) or mugs.production /
            mugs.testing (the LAN, through the Pi's nginx)
  method, path, status, ms
  tube      the ?tube= of a form or run page, if any
  country   Cloudflare's CF-IPCountry (public requests only)
  ip        the visitor's address cut to its /24 (IPv4) or /48 (IPv6) network:
            CF-Connecting-IP when Cloudflare sent one, else X-Real-IP from the Pi's
            nginx, else the socket peer
  ua        User-Agent, at most 300 characters
  referrer  Referer, at most 300 characters

/healthz (probes, the image's health check) is not logged. Nothing else about a
visitor is stored (no cookies, no accounts).
"""

from __future__ import annotations

import ipaddress
import json
import logging
import time
from urllib.parse import parse_qs

log = logging.getLogger("mugs_web.visit")

SKIP = frozenset({"/healthz"})
MAX_TEXT = 300


def network(addr: str | None) -> str:
    """The /24 (IPv4) or /48 (IPv6) network of an address; "" when it is not one."""
    if not addr:
        return ""
    try:
        ip = ipaddress.ip_address(addr.strip())
    except ValueError:
        return ""
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    prefix = 24 if ip.version == 4 else 48
    return str(ipaddress.ip_network(f"{ip}/{prefix}", strict=False))


def _text(value: str) -> str:
    return value[:MAX_TEXT]


def visit_record(scope: dict, status: int, ms: float) -> dict:
    headers = {k.decode("latin-1").lower(): v.decode("latin-1")
               for k, v in scope.get("headers", [])}
    peer = (scope.get("client") or (None,))[0]
    addr = headers.get("cf-connecting-ip") or headers.get("x-real-ip") or peer
    query = parse_qs(scope.get("query_string", b"").decode("latin-1"))
    return dict(
        event="visit",
        host=headers.get("host", "").split(":")[0],
        method=scope.get("method", ""),
        path=scope.get("path", ""),
        status=status,
        ms=round(ms),
        tube=_text((query.get("tube") or [""])[0]),
        country=headers.get("cf-ipcountry", ""),
        ip=network(addr),
        ua=_text(headers.get("user-agent", "")),
        referrer=_text(headers.get("referer", "")),
    )


class VisitLog:
    """ASGI middleware: logs each HTTP request once its response has started."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("path") in SKIP:
            await self.app(scope, receive, send)
            return
        t0 = time.perf_counter()
        status = 500

        async def send_status(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_status)
        finally:
            ms = (time.perf_counter() - t0) * 1000
            log.info(json.dumps(visit_record(scope, status, ms)))
