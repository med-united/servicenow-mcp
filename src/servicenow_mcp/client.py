"""Dünner asynchroner Client für die ServiceNow Table API."""

from __future__ import annotations

import asyncio
import re
from typing import Any, Callable

import httpx

from .auth import AuthError, Session, browser_login
from .config import Config

SYS_ID = re.compile(r"^[0-9a-f]{32}$")
TABLE = re.compile(r"^[a-z][a-z0-9_]*$")

# Nummernpräfix -> Tabelle; alles andere wird über die Basistabelle `task` aufgelöst.
PREFIX_TABLES = {
    "CHG": "change_request",
    "CTASK": "change_task",
    "INC": "incident",
    "PRB": "problem",
    "PTASK": "problem_task",
    "REQ": "sc_request",
    "RITM": "sc_req_item",
    "SCTASK": "sc_task",
}


class ServiceNowError(Exception):
    pass


def check_table(table: str) -> str:
    if not TABLE.match(table):
        raise ServiceNowError(f"Ungültiger Tabellenname: {table!r}")
    return table


class ServiceNowClient:
    def __init__(
        self,
        cfg: Config,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        relogin: Callable[[], Session] | None = None,
    ):
        self.cfg = cfg
        auth = httpx.BasicAuth(cfg.username, cfg.password) if cfg.auth == "basic" else None
        headers = {"Accept": "application/json"}
        if cfg.auth == "bearer":
            headers["Authorization"] = f"Bearer {cfg.token}"
        self._http = httpx.AsyncClient(
            base_url=cfg.instance_url, timeout=90, headers=headers, auth=auth, transport=transport
        )
        self._relogin = relogin or (lambda: browser_login(cfg, headless=True, timeout_s=45))
        self._lock = asyncio.Lock()
        self._session: Session | None = None
        self._token = ""
        if cfg.auth == "session":
            session = Session.load(cfg)
            if session:
                self._apply(session)

    def _apply(self, session: Session) -> None:
        self._session = session
        self._token = session.token
        self._http.cookies.clear()
        for name, value in session.cookies.items():
            self._http.cookies.set(name, value)

    async def _refresh(self, stale: Session | None) -> None:
        async with self._lock:
            if self._session is not stale:
                return  # ein paralleler Aufruf hat bereits erneuert
            on_disk = Session.load(self.cfg)  # z. B. frisch durch `servicenow-mcp login`
            if on_disk and (stale is None or on_disk.saved_at > stale.saved_at):
                self._apply(on_disk)
                return
            if not self.cfg.profile_dir.exists():
                raise AuthError(
                    "Noch nicht angemeldet. Bitte im Projektverzeichnis `uv run servicenow-mcp login` "
                    "ausführen und im Browserfenster per SSO anmelden."
                )
            self._apply(await asyncio.to_thread(self._relogin))

    async def request(self, method: str, path: str, *, params: dict | None = None, json: Any = None) -> httpx.Response:
        for attempt in range(3):
            headers = {"X-UserToken": self._token} if self._token else {}
            r = await self._http.request(method, path, params=params, json=json, headers=headers)
            unauthenticated = r.status_code in (301, 302, 401) or "text/html" in r.headers.get("content-type", "")
            if not unauthenticated:
                break
            if self.cfg.auth != "session":
                raise AuthError(f"Anmeldung abgelehnt (HTTP {r.status_code}) — Zugangsdaten in .env prüfen.")
            fresh_token = r.headers.get("X-UserToken-Response")
            if fresh_token and fresh_token != self._token:
                self._token = fresh_token
            elif attempt < 2:
                await self._refresh(self._session)
        else:
            raise AuthError(
                "ServiceNow-Session ungültig und nicht automatisch erneuerbar. Bitte im Projektverzeichnis "
                "`uv run servicenow-mcp login` ausführen."
            )
        if r.status_code >= 400:
            try:
                err = r.json().get("error", {})
                msg = f"{err.get('message', '')} {err.get('detail') or ''}".strip()
            except ValueError:
                msg = r.text[:300]
            raise ServiceNowError(f"ServiceNow HTTP {r.status_code}: {msg}")
        return r

    async def list(self, table: str, **params: Any) -> tuple[list[dict], int | None]:
        r = await self.request("GET", f"/api/now/table/{check_table(table)}", params=params)
        total = r.headers.get("X-Total-Count")
        return r.json()["result"], int(total) if total and total.isdigit() else None

    async def resolve(self, record: str, table: str | None) -> tuple[str, str]:
        """Nummer (CHG0036225) oder sys_id -> (Tabelle, sys_id)."""
        record = record.strip()
        if SYS_ID.match(record):
            if not table:
                raise ServiceNowError("Bei einer sys_id muss `table` angegeben werden.")
            return check_table(table), record
        lookup = table or PREFIX_TABLES.get(re.match(r"[A-Za-z]*", record).group(0).upper(), "task")
        rows, _ = await self.list(
            lookup, sysparm_query=f"number={record}", sysparm_fields="sys_id,sys_class_name", sysparm_limit=1
        )
        if not rows:
            raise ServiceNowError(f"Kein Datensatz {record!r} in Tabelle {lookup!r} gefunden (oder kein Lesezugriff).")
        return table or rows[0].get("sys_class_name") or lookup, rows[0]["sys_id"]

    async def get(self, table: str, sys_id: str, **params: Any) -> dict:
        r = await self.request("GET", f"/api/now/table/{check_table(table)}/{sys_id}", params=params)
        return r.json()["result"]

    async def update(self, table: str, sys_id: str, fields: dict, **params: Any) -> dict:
        r = await self.request("PATCH", f"/api/now/table/{check_table(table)}/{sys_id}", params=params, json=fields)
        return r.json()["result"]

    async def create(self, table: str, fields: dict, **params: Any) -> dict:
        r = await self.request("POST", f"/api/now/table/{check_table(table)}", params=params, json=fields)
        return r.json()["result"]

    async def meta(self, table: str) -> dict:
        r = await self.request("GET", f"/api/now/ui/meta/{check_table(table)}")
        return r.json()["result"]
