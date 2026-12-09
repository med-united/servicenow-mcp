import json
import time
from pathlib import Path

import httpx
import pytest

from servicenow_mcp.auth import AuthError, Session
from servicenow_mcp.client import ServiceNowClient, ServiceNowError
from servicenow_mcp.config import Config
from servicenow_mcp.server import build_server, compact

SYS_ID = "41de6f329cacd39082d248d33ceb97e2"


def make_cfg(tmp_path: Path, **kw) -> Config:
    base = dict(
        instance_url="https://sn.example", auth="session", username="", password="", token="",
        read_only=False, browser_channel="chrome", state_dir=tmp_path,
    )
    return Config(**{**base, **kw})


def cell(value, display=None):
    return {"value": value, "display_value": value if display is None else display}


class FakeInstance:
    """Minimale ServiceNow-Attrappe: gültig ist nur Cookie `good` + Token `tok`."""

    def __init__(self):
        self.calls: list[httpx.Request] = []
        self.record = {"sys_id": cell(SYS_ID), "number": cell("CHG0036225"), "state": cell("-1", "Implementieren"),
                       "short_description": cell("Alt"), "priority": cell("3", "3 - Moderat"), "comments": cell("")}

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(request)
        if "JSESSIONID=good" not in request.headers.get("cookie", ""):
            return httpx.Response(401, json={"error": {"message": "User is not authenticated"}})
        if request.headers.get("x-usertoken") != "tok":
            return httpx.Response(401, headers={"X-UserToken-Response": "tok"}, json={"error": {"message": "token"}})
        path = request.url.path
        if request.method == "GET" and path.endswith("/change_request"):
            hit = "number=CHG0036225" in request.url.params.get("sysparm_query", "")
            rows = [{"sys_id": SYS_ID, "sys_class_name": "change_request"}] if hit else []
            return httpx.Response(200, headers={"X-Total-Count": str(len(rows))}, json={"result": rows})
        if path.endswith(f"/change_request/{SYS_ID}"):
            if request.method == "PATCH":
                for name, value in json.loads(request.content).items():
                    if name == "priority":  # per ACL gesperrt: wird stillschweigend ignoriert
                        continue
                    if name in self.record and name != "comments":
                        self.record[name] = cell(value)
            return httpx.Response(200, json={"result": self.record})
        return httpx.Response(404, json={"error": {"message": "No Record found", "detail": "nix"}})


def make_client(tmp_path, fake, session=None, relogin=None):
    cfg = make_cfg(tmp_path)
    if session:
        session.save(cfg)
    return cfg, ServiceNowClient(cfg, transport=httpx.MockTransport(fake), relogin=relogin)


async def call(mcp, name, **args):
    result = await mcp.call_tool(name, args)
    return result[1] if isinstance(result, tuple) else json.loads(result[0].text)


def test_compact_drops_empty_and_merges_equal_display():
    rec = {"a": cell(""), "b": cell("x"), "c": cell("1", "Eins")}
    assert compact(rec) == {"b": "x", "c": {"value": "1", "display": "Eins"}}


async def test_get_record_by_number_with_valid_session(tmp_path):
    fake = FakeInstance()
    cfg, sn = make_client(tmp_path, fake, Session({"JSESSIONID": "good"}, "tok", "u", time.time()))
    out = await call(build_server(cfg, sn), "get_record", record="CHG0036225")
    assert out["table"] == "change_request" and out["sys_id"] == SYS_ID
    assert out["record"]["state"] == {"value": "-1", "display": "Implementieren"}
    assert "comments" not in out["record"]


async def test_stale_token_is_replaced_from_response_header(tmp_path):
    fake = FakeInstance()
    _, sn = make_client(tmp_path, fake, Session({"JSESSIONID": "good"}, "old", "u", time.time()))
    assert (await sn.get("change_request", SYS_ID))["number"]["value"] == "CHG0036225"
    assert len(fake.calls) == 2


async def test_expired_session_triggers_silent_relogin_once(tmp_path):
    fake = FakeInstance()
    logins = []

    def relogin():
        logins.append(1)
        return Session({"JSESSIONID": "good"}, "tok", "u", time.time())

    cfg, sn = make_client(tmp_path, fake, Session({"JSESSIONID": "expired"}, "tok", "u", 1.0), relogin)
    cfg.profile_dir.mkdir()
    await sn.get("change_request", SYS_ID)
    await sn.get("change_request", SYS_ID)
    assert logins == [1]


async def test_newer_session_file_is_used_before_opening_a_browser(tmp_path):
    fake = FakeInstance()
    cfg, sn = make_client(tmp_path, fake, Session({"JSESSIONID": "expired"}, "tok", "u", 1.0),
                          relogin=lambda: pytest.fail("Browser darf nicht starten"))
    Session({"JSESSIONID": "good"}, "tok", "u", time.time()).save(cfg)  # `servicenow-mcp login` in anderem Prozess
    await sn.get("change_request", SYS_ID)


async def test_never_logged_in_gives_login_instruction(tmp_path):
    _, sn = make_client(tmp_path, FakeInstance())
    with pytest.raises(AuthError, match="servicenow-mcp login"):
        await sn.get("change_request", SYS_ID)


async def test_update_reports_silently_ignored_fields(tmp_path):
    fake = FakeInstance()
    cfg, sn = make_client(tmp_path, fake, Session({"JSESSIONID": "good"}, "tok", "u", time.time()))
    out = await call(build_server(cfg, sn), "update_record", record="CHG0036225",
                     fields={"short_description": "Neu", "priority": "1"})
    assert out["record"]["short_description"] == "Neu"
    assert out["not_applied"] == {"priority": {"value": "3", "display": "3 - Moderat"}}


async def test_add_comment_sends_journal_field_and_reports_no_false_alarm(tmp_path):
    fake = FakeInstance()
    cfg, sn = make_client(tmp_path, fake, Session({"JSESSIONID": "good"}, "tok", "u", time.time()))
    out = await call(build_server(cfg, sn), "add_comment", record="CHG0036225", text="Hallo", work_note=True)
    assert json.loads(fake.calls[-1].content) == {"work_notes": "Hallo"}
    assert "not_applied" not in out


async def test_unknown_number_and_bad_table_are_errors(tmp_path):
    _, sn = make_client(tmp_path, FakeInstance(), Session({"JSESSIONID": "good"}, "tok", "u", time.time()))
    with pytest.raises(ServiceNowError, match="CHG999"):
        await sn.resolve("CHG999", None)
    with pytest.raises(ServiceNowError, match="Ungültiger Tabellenname"):
        await sn.list("change_request/../sys_user")


async def test_read_only_registers_no_write_tools(tmp_path):
    cfg = make_cfg(tmp_path, read_only=True)
    names = {t.name for t in await build_server(cfg, ServiceNowClient(cfg)).list_tools()}
    assert names == {"get_record", "search_records", "describe_table"}
