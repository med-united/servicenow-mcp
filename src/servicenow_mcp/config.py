"""Konfiguration aus Umgebungsvariablen bzw. der .env im Projektverzeichnis."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Config:
    instance_url: str
    auth: str  # session | basic | bearer
    username: str
    password: str
    token: str
    read_only: bool
    browser_channel: str
    state_dir: Path

    @property
    def profile_dir(self) -> Path:
        return self.state_dir / "profile"

    @property
    def session_file(self) -> Path:
        return self.state_dir / "session.json"


def load_config() -> Config:
    load_dotenv(PROJECT_ROOT / ".env")
    url = os.environ.get("SERVICENOW_INSTANCE_URL", "").strip().rstrip("/")
    if not url.startswith("https://"):
        raise SystemExit("SERVICENOW_INSTANCE_URL fehlt oder beginnt nicht mit https:// (siehe .env.example)")
    auth = os.environ.get("SERVICENOW_AUTH", "session").strip().lower()
    if auth not in ("session", "basic", "bearer"):
        raise SystemExit(f"SERVICENOW_AUTH={auth!r} ist ungültig (session | basic | bearer)")
    state_dir = os.environ.get("SERVICENOW_STATE_DIR", "").strip()
    return Config(
        instance_url=url,
        auth=auth,
        username=os.environ.get("SERVICENOW_USERNAME", ""),
        password=os.environ.get("SERVICENOW_PASSWORD", ""),
        token=os.environ.get("SERVICENOW_TOKEN", ""),
        read_only=os.environ.get("SERVICENOW_READ_ONLY", "").strip().lower() in ("1", "true", "yes"),
        browser_channel=os.environ.get("SERVICENOW_BROWSER_CHANNEL", "chrome").strip() or "chrome",
        state_dir=Path(state_dir).expanduser() if state_dir else Path.home() / ".local/share/servicenow-mcp",
    )
