"""Response headers for a public page: a content security policy and friends.

The pages use two small inline scripts (the colour theme), inline styles and inline
SVG, load nothing from elsewhere and submit only to themselves. The policy says so:
scripts run only with the request's nonce (``csp_nonce(request)`` in a template),
so injected markup cannot run any. Cloudflare reads the nonce from the header for
the scripts it adds itself. Strict-Transport-Security is left to Cloudflare: the
same app also serves the home network's names, where it would outlive a test.
"""

from __future__ import annotations

import secrets

HEADERS = {
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "strict-origin-when-cross-origin",
    "permissions-policy": "camera=(), geolocation=(), microphone=()",
}


def policy(nonce: str) -> str:
    return "; ".join((
        "default-src 'none'",
        f"script-src 'nonce-{nonce}'",
        "style-src 'unsafe-inline'",      # style attributes in matplotlib's SVG
        "img-src 'self' data:",
        "form-action 'self'",
        "base-uri 'none'",
        "frame-ancestors 'none'",
    ))


def csp_nonce(request) -> str:
    return request.scope["mugs_csp_nonce"]


class SecurityHeaders:
    """ASGI middleware: adds HEADERS and the policy to every HTTP response."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        nonce = secrets.token_urlsafe(16)
        scope["mugs_csp_nonce"] = nonce
        extra = [(k.encode(), v.encode()) for k, v in
                 {**HEADERS, "content-security-policy": policy(nonce)}.items()]

        async def send_headers(message):
            if message["type"] == "http.response.start":
                message = {**message, "headers": [*message.get("headers", []), *extra]}
            await send(message)

        await self.app(scope, receive, send_headers)
