"""SSO-Anmeldung über ein eigenes Browser-Profil.

Der Nutzer meldet sich einmal interaktiv per SSO an (`servicenow-mcp login`). Cookies und
CSRF-Token (g_ck) der ServiceNow-Session landen in session.json. Läuft die ServiceNow-Session
ab, wird mit demselben Profil headless neu angemeldet — das klappt ohne Eingabe, solange die
Sitzung beim Identity Provider noch gilt.
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict, dataclass

from .config import Config

SSO_LINK = re.compile(r"login_with_sso\.do\?glide_sso_id=[0-9a-f]{32}")

# Läuft in jedem Frame: liefert Token + Nutzer, sobald eine echte (Nicht-Gast-)Session besteht.
PROBE_JS = """
async (origin) => {
  if (location.origin !== origin || typeof window.g_ck !== 'string' || !window.g_ck) return null;
  const r = await fetch('/api/now/table/sys_user?sysparm_query=sys_id=javascript:gs.getUserID()'
    + '&sysparm_fields=user_name&sysparm_limit=1',
    {headers: {Accept: 'application/json', 'X-UserToken': window.g_ck}});
  if (!r.ok) return null;
  const user = ((await r.json()).result || [])[0]?.user_name;
  return user && user !== 'guest' ? {token: window.g_ck, user} : null;
}
"""


class AuthError(Exception):
    pass


@dataclass
class Session:
    cookies: dict[str, str]
    token: str
    user: str
    saved_at: float

    @classmethod
    def load(cls, cfg: Config) -> "Session | None":
        try:
            return cls(**json.loads(cfg.session_file.read_text()))
        except (OSError, ValueError, TypeError):
            return None

    def save(self, cfg: Config) -> None:
        cfg.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(cfg.session_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(asdict(self), f)


def browser_login(cfg: Config, *, headless: bool, timeout_s: float) -> Session:
    """Öffnet das Profil, wartet auf eine angemeldete Session und speichert sie."""
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    cfg.profile_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    start_url = f"{cfg.instance_url}/task_list.do?sysparm_query=sys_idISEMPTY"
    channel = None if cfg.browser_channel == "chromium" else cfg.browser_channel

    with sync_playwright() as p:
        try:
            ctx = p.chromium.launch_persistent_context(str(cfg.profile_dir), channel=channel, headless=headless)
        except PlaywrightError as e:
            raise AuthError(
                f"Browser konnte nicht gestartet werden ({str(e).splitlines()[0]}). Läuft noch ein anderer Login "
                "mit demselben Profil? Sonst SERVICENOW_BROWSER_CHANNEL prüfen."
            ) from e
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(start_url, wait_until="domcontentloaded", timeout=60_000)
            followed_sso = False
            deadline = time.monotonic() + timeout_s
            while time.monotonic() < deadline:
                try:
                    for frame in page.frames:
                        found = frame.evaluate(PROBE_JS, cfg.instance_url)
                        if found:
                            cookies = {c["name"]: c["value"] for c in ctx.cookies(cfg.instance_url)}
                            session = Session(cookies, found["token"], found["user"], time.time())
                            session.save(cfg)
                            return session
                    # Login-Seite mit SSO-Verweis: einmal automatisch zum Identity Provider weiter.
                    # Der Verweis steht je nach Instanz auf der aktuellen (Portal-)Seite oder nur auf login.do.
                    if not followed_sso and page.url.startswith(cfg.instance_url):
                        followed_sso = True
                        m = SSO_LINK.search(page.content()) or SSO_LINK.search(
                            ctx.request.get(f"{cfg.instance_url}/login.do").text()
                        )
                        if m:
                            page.goto(f"{cfg.instance_url}/{m.group(0)}", wait_until="domcontentloaded")
                            continue
                except PlaywrightError:
                    pass  # Seite navigiert gerade — im nächsten Durchlauf erneut prüfen
                page.wait_for_timeout(1500)
        finally:
            ctx.close()
    raise AuthError(
        "Keine angemeldete ServiceNow-Session erhalten. Bitte im Projektverzeichnis "
        "`uv run servicenow-mcp login` ausführen und im Browserfenster per SSO anmelden."
    )
