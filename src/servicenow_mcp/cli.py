"""Einstiegspunkt: ohne Argument MCP-Server (stdio), `login` für die SSO-Anmeldung, `check` als Selbsttest."""

from __future__ import annotations

import argparse
import asyncio
import sys

from .auth import AuthError, browser_login
from .client import ServiceNowClient, ServiceNowError
from .config import load_config


async def _check(cfg) -> None:
    sn = ServiceNowClient(cfg)
    rows, _ = await sn.list(
        "sys_user", sysparm_query="sys_id=javascript:gs.getUserID()", sysparm_fields="user_name,name", sysparm_limit=1
    )
    _, total = await sn.list("change_request", sysparm_fields="sys_id", sysparm_limit=1)
    print(f"OK — angemeldet als {rows[0]['user_name'] if rows else '?'}, {total} Change Requests lesbar.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="servicenow-mcp")
    sub = parser.add_subparsers(dest="command")
    login = sub.add_parser("login", help="Browserfenster öffnen und per SSO anmelden")
    login.add_argument("--timeout", type=float, default=300, help="Sekunden bis zum Abbruch (Standard 300)")
    sub.add_parser("check", help="Verbindung und Anmeldung prüfen")
    args = parser.parse_args()
    cfg = load_config()

    try:
        if args.command == "login":
            session = browser_login(cfg, headless=False, timeout_s=args.timeout)
            print(f"Angemeldet als {session.user}. Session gespeichert in {cfg.session_file}")
        elif args.command == "check":
            asyncio.run(_check(cfg))
        else:
            from .server import build_server

            build_server(cfg).run()
    except (AuthError, ServiceNowError) as e:
        sys.exit(f"Fehler: {e}")


if __name__ == "__main__":
    main()
