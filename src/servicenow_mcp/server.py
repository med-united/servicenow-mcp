"""MCP-Werkzeuge für ServiceNow-Datensätze (Changes, Incidents, Tasks, ...)."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from .client import ServiceNowClient
from .config import Config

INSTRUCTIONS = """\
Zugriff auf ServiceNow-Datensätze über die Table API, mit den Rechten des angemeldeten Nutzers.

- Datensätze werden per Nummer (z. B. CHG0036225, INC…, RITM…) oder per sys_id + table angesprochen.
- Vor einem update_record erst get_record aufrufen und bei Auswahl-/Referenzfeldern mit
  describe_table(table, field) die erlaubten Rohwerte ermitteln. Geschrieben werden Rohwerte
  (Choice-Value, sys_id, Datum als UTC `YYYY-MM-DD HH:MM:SS`), nicht Anzeigewerte.
- Suchen nutzen ServiceNow Encoded Queries, z. B.
  `active=true^assigned_to=javascript:gs.getUserID()^ORDERBYDESCsys_updated_on`.
- Es gibt bewusst kein Löschwerkzeug.
- ServiceNow ignoriert Felder stillschweigend, die per ACL oder Business Rule gesperrt sind;
  update_record meldet solche Felder unter `not_applied`.
- Meldet ein Werkzeug eine abgelaufene Session, muss der Nutzer `uv run servicenow-mcp login`
  im Projektverzeichnis ausführen.
"""

DEFAULT_LIST_FIELDS = "number,short_description,state,assigned_to,assignment_group,sys_updated_on"
JOURNAL_FIELDS = {"comments", "work_notes"}
QUERY_OPTS = {"sysparm_display_value": "all", "sysparm_exclude_reference_link": "true"}


def compact(record: dict, only: set[str] | None = None) -> dict:
    """Antwort mit display_value=all eindampfen: leere Felder weg, Anzeige nur wenn abweichend."""
    out: dict[str, Any] = {}
    for name, cell in record.items():
        if only is not None and name not in only:
            continue
        value, display = cell.get("value"), cell.get("display_value")
        if value in ("", None) and display in ("", None):
            continue
        out[name] = value if display in (value, "", None) else {"value": value, "display": display}
    return out


def build_server(cfg: Config, client: ServiceNowClient | None = None) -> FastMCP:
    mcp = FastMCP("servicenow", instructions=INSTRUCTIONS)
    sn = client or ServiceNowClient(cfg)

    @mcp.tool()
    async def get_record(record: str, table: str | None = None, fields: list[str] | None = None) -> dict:
        """Einen Datensatz lesen.

        record: Nummer (z. B. CHG0036225) oder sys_id (dann table angeben).
        fields: optionale Feldliste; ohne Angabe alle nicht-leeren Felder.
        Felder mit abweichendem Anzeigewert kommen als {"value": Rohwert, "display": Anzeige}.
        Kommentare und Arbeitsnotizen stehen im Feld comments_and_work_notes.
        """
        table, sys_id = await sn.resolve(record, table)
        params = dict(QUERY_OPTS)
        if fields:
            params["sysparm_fields"] = ",".join(fields)
        return {"table": table, "sys_id": sys_id, "record": compact(await sn.get(table, sys_id, **params))}

    @mcp.tool()
    async def search_records(
        query: str = "",
        table: str = "change_request",
        fields: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        """Datensätze einer Tabelle per Encoded Query suchen (Anzeigewerte).

        query: z. B. `active=true^short_descriptionLIKEKonnektor^ORDERBYDESCsys_updated_on`.
        fields: Standard ist number, short_description, state, assigned_to, assignment_group, sys_updated_on.
        `total` ist die Gesamttrefferzahl; mit offset weiterblättern.
        """
        rows, total = await sn.list(
            table,
            sysparm_query=query,
            sysparm_fields="sys_id," + (",".join(fields) if fields else DEFAULT_LIST_FIELDS),
            sysparm_limit=max(1, min(limit, 200)),
            sysparm_offset=max(0, offset),
            sysparm_display_value="true",
            sysparm_exclude_reference_link="true",
        )
        return {"table": table, "total": total, "offset": offset, "records": rows}

    @mcp.tool()
    async def describe_table(table: str = "change_request", field: str | None = None) -> dict:
        """Felder einer Tabelle beschreiben.

        Ohne field: Übersicht aller Felder (Label, Typ, Pflicht, schreibgeschützt).
        Mit field: Details dieses Feldes inklusive der erlaubten Auswahlwerte (value/label).
        """
        columns = (await sn.meta(table)).get("columns", {})
        keys = ("label", "type", "mandatory", "read_only", "reference")
        if field:
            if field not in columns:
                raise ValueError(f"Feld {field!r} gibt es in {table!r} nicht.")
            col = columns[field]
            out = {k: col[k] for k in (*keys, "max_length", "default", "hint") if col.get(k) not in (None, "")}
            if col.get("choices"):
                out["choices"] = [{"value": c.get("value"), "label": c.get("label")} for c in col["choices"]]
            return {"table": table, "field": field, **out}
        return {
            "table": table,
            "fields": {n: {k: c[k] for k in keys if c.get(k) not in (None, "", False)} for n, c in sorted(columns.items())},
        }

    if cfg.read_only:
        return mcp

    async def write_result(table: str, sys_id: str, sent: dict, result: dict) -> dict:
        not_applied = {
            name: compact(result, {name}).get(name)
            for name, value in sent.items()
            if name not in JOURNAL_FIELDS
            and str(value) not in (result.get(name, {}).get("value"), result.get(name, {}).get("display_value"))
        }
        out = {
            "table": table,
            "sys_id": sys_id,
            "record": compact(result, {"number", "state", "sys_updated_on", *sent} - JOURNAL_FIELDS),
        }
        if not_applied:
            out["not_applied"] = not_applied
            out["hint"] = (
                "Diese Felder haben nach dem Schreiben einen anderen Wert als gesendet (gezeigt ist der "
                "aktuelle Wert) — gesperrt per ACL/Business Rule, unbekannter Feldname oder von ServiceNow normalisiert."
            )
        return out

    @mcp.tool()
    async def update_record(record: str, fields: dict[str, Any], table: str | None = None) -> dict:
        """Felder eines Datensatzes ändern (z. B. Status, Zuweisung, Beschreibung, Termine).

        record: Nummer oder sys_id (dann table angeben).
        fields: {Feldname: Rohwert}. Auswahlfelder mit Choice-Value, Referenzen mit sys_id,
        Datumswerte als UTC `YYYY-MM-DD HH:MM:SS`. Nicht übernommene Felder stehen in `not_applied`.
        """
        table, sys_id = await sn.resolve(record, table)
        return await write_result(table, sys_id, fields, await sn.update(table, sys_id, fields, **QUERY_OPTS))

    @mcp.tool()
    async def add_comment(record: str, text: str, work_note: bool = False, table: str | None = None) -> dict:
        """Kommentar an einen Datensatz anhängen.

        work_note=False: Kommentar (für den Anfragenden sichtbar). work_note=True: interne Arbeitsnotiz.
        """
        table, sys_id = await sn.resolve(record, table)
        fields = {"work_notes" if work_note else "comments": text}
        return await write_result(table, sys_id, fields, await sn.update(table, sys_id, fields, **QUERY_OPTS))

    @mcp.tool()
    async def create_record(fields: dict[str, Any], table: str = "change_request") -> dict:
        """Neuen Datensatz anlegen. fields wie bei update_record (Rohwerte)."""
        result = await sn.create(table, fields, **QUERY_OPTS)
        return await write_result(table, result["sys_id"]["value"], fields, result)

    return mcp
