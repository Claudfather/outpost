"""One-use loopback OAuth client for the disposable Notion trial."""

import base64
import html
import hmac
import json
import secrets
import time
from http.client import HTTPException, HTTPSConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

ORIGIN = "http://localhost:48761"
REDIRECT = ORIGIN + "/outpost/callback"


class TrialError(Exception):
    """An operator-facing error without credentials or remote response bodies."""


def request(method, route, auth, payload=None):
    connection = HTTPSConnection("api.notion.com", timeout=20)
    try:
        connection.request(
            method,
            "/v1/" + route,
            body=json.dumps(payload) if payload is not None else None,
            headers={
                "Authorization": auth,
                "Content-Type": "application/json",
                "Notion-Version": "2026-12-01",
            },
        )
        response = connection.getresponse()
        data = response.read()
        if response.status >= 300:
            return response.status, {}
        return response.status, json.loads(data) if data else {}
    finally:
        connection.close()


def get_consent(client_id):
    state = secrets.token_urlsafe(32)
    form_token = secrets.token_urlsafe(32)
    auth = {}
    authorize_url = "https://api.notion.com/v1/oauth/authorize?" + urlencode(
        dict(client_id=client_id, response_type="code", owner="user", redirect_uri=REDIRECT, state=state)
    )

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # A callback URL contains the authorization code.

        def reply(self, status, body):
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "same-origin")
            self.send_header(
                "Content-Security-Policy", "default-src 'none'; form-action 'self'; frame-ancestors 'none'"
            )
            self.end_headers()
            self.wfile.write(body.encode())

        def do_GET(self):
            path = urlsplit(self.path)
            if self.headers.get("Host") != "localhost:48761":
                return self.reply(403, "Wrong host")
            if path.path == "/" and not auth:
                return self.reply(
                    200,
                    '<title>Outpost identity trial</title><form method="post">'
                    f'<input type="hidden" name="form" value="{form_token}">'
                    '<label>Trial client secret <input type="password" name="secret" autocomplete="off" required></label>'
                    "<button>Prepare Notion consent</button></form>",
                )
            if path.path != "/outpost/callback" or "basic" not in auth:
                return self.reply(404, "Unknown trial")
            query = parse_qs(path.query)
            if query.get("state") != [state]:
                return self.reply(403, "Unmatched consent")
            codes = query.get("code", [])
            auth["code"] = codes[0] if len(codes) == 1 and "error" not in query else ""
            self.reply(200, "Consent received. See the repo command for the result.")

        def do_POST(self):
            if (
                self.path != "/"
                or self.headers.get("Host") != "localhost:48761"
                or self.headers.get("Origin") != ORIGIN
                or auth
            ):
                return self.reply(403, "Invalid setup request")
            n = self.headers.get("Content-Length", "")
            if not n.isdigit() or len(n) > 4 or not 0 < int(n) <= 2048:
                return self.reply(400, "Invalid form")
            form = parse_qs(self.rfile.read(int(n)).decode("ascii", errors="replace"))
            secret = form.get("secret", [""])[0]
            if not secret or not hmac.compare_digest(
                form.get("form", [""])[0].encode(), form_token.encode()
            ):
                return self.reply(403, "Invalid form")
            auth["basic"] = "Basic " + base64.b64encode(f"{client_id}:{secret}".encode()).decode()
            self.reply(200, f'<a href="{html.escape(authorize_url)}">Choose disposable Notion board</a>')

    with HTTPServer(("127.0.0.1", 48761), Handler) as server:
        server.timeout = 1
        Handler.timeout = 5
        print(f"Open {ORIGIN}/ on this computer to connect the temporary app.", flush=True)
        deadline = time.monotonic() + 1800
        while "code" not in auth and time.monotonic() < deadline:
            server.handle_request()
    if not auth.get("code"):
        raise TrialError("Consent cancelled or expired")
    return auth["basic"], auth["code"]


def with_grant(client_id, board, run, record, api=request, consent=get_consent):
    basic, code = consent(client_id)
    record(grant="exchange_pending")
    status, tokens = api(
        "POST",
        "oauth/token",
        basic,
        {"grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT},
    )
    if status != 200 or not tokens.get("access_token"):
        raise TrialError("Token exchange failed. Check the temporary registration in Notion.")
    token = tokens["access_token"]
    bearer = "Bearer " + token
    try:
        record(grant="active")
        if not tokens.get("bot_id"):
            raise TrialError("Notion supplied no installation bot identity")
        run(bearer, tokens["bot_id"], tokens.get("workspace_id"))
    finally:
        # Always try remote revocation, even when a local receipt or workspace check fails.
        status = check = None
        try:
            status, _ = api("POST", "oauth/revoke", basic, {"token": token})
        except (OSError, HTTPException, ValueError):
            pass  # The endpoint may have received the request even if its response was lost.
        try:
            check, _ = api("GET", "pages/" + board, bearer)
        except (OSError, HTTPException, ValueError):
            pass
        revoked = status == 200 and check == 401
        record(
            grant="revoked" if revoked else "cleanup_required", revoke_http=status, after_revoke_http=check
        )
        if not revoked:
            raise TrialError("Grant revocation unconfirmed. Remove the temporary connection in Notion.")
