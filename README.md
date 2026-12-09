# servicenow-mcp

MCP-Server zum Lesen und Ändern von ServiceNow-Datensätzen (Change Requests, Incidents,
Tasks, …) über die Table API — mit den Rechten des angemeldeten Nutzers.

Besonderheit: Anmeldung per **SSO über eine Browser-Session**. Damit funktioniert der Server
auch für Konten ohne lokales Passwort und ohne dass der Instanz-Betreiber einen OAuth-Client
oder Integrationsnutzer einrichten muss.

## Einrichtung

```bash
cp .env.example .env          # SERVICENOW_INSTANCE_URL setzen
uv sync
uv run servicenow-mcp login   # öffnet Chrome, dort per SSO anmelden
uv run servicenow-mcp check   # Selbsttest

claude mcp add --scope user servicenow -- uv --directory "$PWD" run servicenow-mcp
```

## Werkzeuge

| Werkzeug | Zweck |
|---|---|
| `get_record` | Datensatz per Nummer (`CHG0036225`) oder `sys_id` lesen |
| `search_records` | Suche per Encoded Query, mit Blättern |
| `describe_table` | Felder einer Tabelle, erlaubte Auswahlwerte eines Feldes |
| `update_record` | Felder ändern; meldet stillschweigend ignorierte Felder als `not_applied` |
| `add_comment` | Kommentar oder Arbeitsnotiz anhängen |
| `create_record` | Datensatz anlegen |

Es gibt bewusst kein Löschwerkzeug. Mit `SERVICENOW_READ_ONLY=true` entfallen auch die drei
Schreibwerkzeuge.

## Anmeldung

- `servicenow-mcp login` startet Chrome mit einem eigenen Profil unter
  `~/.local/share/servicenow-mcp/profile` und speichert Session-Cookies und CSRF-Token in
  `session.json` daneben (Rechte 0600). Passwörter sieht der Server nie.
- Läuft die ServiceNow-Session ab, meldet sich der Server mit demselben Profil unsichtbar
  (headless) neu an. Das gelingt, solange die Sitzung beim Identity Provider noch gültig ist.
  Andernfalls meldet das Werkzeug, dass `servicenow-mcp login` erneut nötig ist.
- Alternativ `SERVICENOW_AUTH=basic` (Integrationsnutzer) oder `bearer` (OAuth-Token), siehe
  `.env.example`.

## Tests

```bash
uv run pytest
```

## Lizenz

Apache License 2.0, siehe [LICENSE](LICENSE). Copyright 2026 service health erx GmbH.
