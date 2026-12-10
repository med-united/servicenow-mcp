---
name: gematik-ti-itsm
description: Bedient das TI-ITSM der gematik (ZIS 2.0, ServiceNow unter itsm.gematik.de) als TI-ITSM-Teilnehmer – Changes (Normal/Standard/Emergency, Parent/Child-Deployment), Incidents, Problems/RCA und Service Requests vollständig und prozesskonform anlegen, prüfen und weiterführen. Verwenden bei "Change anlegen", "RfC", "CHG… wurde abgelehnt", "Pflichtfelder fehlen", "Incident an die gematik melden", "ZIS", "TI-ITSM", "RCA", "Problem-Ticket", "Service Request gematik", "Produktversion nachziehen", sowie vor jedem create_record/update_record des servicenow-MCP auf change_request, incident, problem oder deren Aufgaben.
---

# gematik TI-ITSM (ZIS 2.0) bedienen

Das TI-ITSM der gematik ist ein ServiceNow (`https://itsm.gematik.de/`), in dem TI-ITSM-Teilnehmer
(Anbieter, Hersteller mit Mitwirkung, GTI) Incidents, Problems, Changes und Service Requests führen.
Die gematik liest überall mit, bewertet und genehmigt. **Unvollständige, unklare oder widersprüchliche
Angaben führen zur Rückgabe oder Ablehnung** – ein abgelehnter Change kostet Tage. Dieser Skill sorgt
dafür, dass ein Datensatz beim ersten Einreichen vollständig ist.

## Welche Referenz wann

| Aufgabe | Lesen |
|---|---|
| Change anlegen, einreichen, umsetzen, abschließen; abgelehnten Change reparieren | `references/change.md` |
| Incident melden, an die gematik übergeben, lösen, verifizieren | `references/incident.md` |
| Problem, RCA (Root Cause Analyse), Maßnahmen | `references/problem.md` |
| Service Request (Katalogbestellung, Berechtigungen, CI-Pflege) | `references/service-request.md` |
| Fristen, Service Level, Rollen, Mitwirkungspflichten aus gemKPT_Betr | `references/betriebskonzept.md` |

Organisationseigene Angaben (eigene Zuweisungsgruppen, Produktinstanzen, lokales Ticketsystem, interne
Abläufe und Dokumentation) stehen **nicht** im Skill, sondern in `config.local.md` in diesem Ordner
(nicht versioniert; Vorlage: `config.example.md`). Die Datei zu Beginn lesen, wenn sie existiert; fehlt
sie oder eine Angabe darin, den Nutzer fragen und anbieten, sie dort festzuhalten.

Immer die passende Referenz lesen, bevor geschrieben wird. Die Referenzen nennen für jedes Feld das
Formular-Label **und** den technischen Feldnamen der Table API.

## Grundregeln (gelten für alle Prozesse)

1. **Erst lesen, dann schreiben.** `get_record` auf den Datensatz, `describe_table(table, field)` für jedes
   Auswahl- oder Referenzfeld. Geschrieben werden Rohwerte (Choice-Value, `sys_id`, Datum in UTC
   `YYYY-MM-DD HH:MM:SS`), nie Anzeigewerte. Deutsche Ortszeit vorher in UTC umrechnen.
2. **Pflichtfelder der API ≠ Pflichtfelder des Formulars.** `describe_table` markiert fast nichts als
   `mandatory`; die roten Sternchen im Formular entstehen durch UI-Regeln, die die Table API nicht
   durchsetzt. Ein per API angelegter Datensatz kann deshalb formal lückenhaft sein und wird dann von der
   gematik abgelehnt. Maßgeblich sind die Checklisten in den Referenzen, nicht das, was die API annimmt.
   Auswahllisten können außerdem von anderen Feldern abhängen (z. B. Unterkategorie von der
   Betriebsumgebung): Die API speichert auch unpassende Werte, das Formular zeigt das Feld dann leer.
   Vor dem Einreichen deshalb den Datensatz im Browser-Formular gegenprüfen.
3. **Nach jedem Schreiben verifizieren.** `update_record` meldet per ACL/Business Rule ignorierte Felder
   unter `not_applied`. Danach den Datensatz erneut lesen und die Checkliste gegen die tatsächlichen
   Werte abhaken. Leere Pflichtangaben dem Nutzer benennen, nicht stillschweigend übergehen.
4. **Nichts erfinden.** Keine Versionsnummern, Zeitfenster, Produktinstanzen, Testergebnisse oder
   Risikoeinschätzungen raten. Fehlt eine Angabe, alle offenen Punkte gesammelt beim Nutzer erfragen.
   Im Ticket muss stehen, was tatsächlich getan wird bzw. wurde – die durchgeführte IT-Änderung muss
   genau der Dokumentation im Change entsprechen.
5. **Statuswechsel und Einreichen sind Außenwirkung.** Einen Change zur Bewertung senden, einen Incident
   auf „In Bearbeitung" setzen (= Übergabe an die gematik), Aufgaben schließen, Tickets stornieren: nur auf
   ausdrücklichen Auftrag oder nach Bestätigung des Nutzers. Entwurf anlegen und Felder füllen ist unkritisch.
6. **Zuweisungsgruppe nicht frei wählen.** Sie ergibt sich aus der Produktinstanz bzw. dem Produkttyp
   (TI-CI). Wer eine Gruppe einträgt, in der er nicht Mitglied ist, kann das Ticket nach dem Speichern
   nicht mehr lesen.
7. **Lokale Referenz setzen.** Das interne Ticket (lokales Ticketsystem, siehe `config.local.md`) gehört in das Feld „Lokale Referenz" und in die
   Beschreibung; umgekehrt die TI-ITSM-Nummer ins interne Ticket.
8. **Vertrauliches gehört nicht in Freitextfelder**, die andere Teilnehmer über Beobachtergruppen lesen
   können. Vor vertraulichen Gesprächen mit gematik-Vertretern gilt das V-ID-Verfahren (siehe
   `references/incident.md`).
9. **Benachrichtigungen** verschickt nur die ServiceNow-Produktivinstanz. Ablehnungen und Rückfragen
   kommen per Mail und stehen in den Notizen/Aktivitäten des Tickets. Kann die API die Notizen nicht
   lesen (Journal-Felder sind teils per ACL gesperrt), den Nutzer um den Wortlaut der Ablehnung bitten
   oder das Ticket im Browser öffnen – nicht raten, was die gematik bemängelt hat.
10. **Kein Löschen.** Fehlangelegte Tickets werden storniert (Incident) bzw. abgebrochen/annulliert (Change),
    immer mit dokumentiertem Grund.
11. **Deutsch schreiben.** Kommunikation und Ticketinhalte im TI-ITSM sind auf Deutsch zu führen
    (GS-A_4090).
12. **In sich vollständig.** Ein RfC muss ohne weitere Dokumente bewertbar sein (A_13575); bei Service
    Requests sind alle in der Servicebeschreibung geforderten Informationen beizufügen (GS-A_5590).
13. **Rangfolge der Quellen.** Normativ sind gemRL_Betr_TI und gemKPT_Betr; der Leitfaden gemLF_ITSM_CHM
    ergänzt operativ (bis zu quartalsweise geändert); Handbuch und On-Demand-Dokumentation beschreiben die
    Bedienung. Bei Widerspruch gilt die normative Quelle.

## Kurzablauf Change (häufigster Fall)

1. Change-Art und Konstrukt bestimmen: Standard (Vorlage aus dem Katalog), Emergency (nur PU, mit
   Incident/Problem-Bezug), sonst Normal. Deployments laufen als **Parent** (Betriebsumgebung „Parent",
   betroffene *Produkttypen* mit neuer Produktversion) plus **Child** je Umgebung RU/TU/PU (betroffene
   *Produktinstanzen*, ggf. neues Patchlevel).
2. Alle Angaben der Checkliste in `references/change.md` Abschnitt 3 beschaffen – insbesondere
   **Risiko**, **Geplantes Start-/Enddatum**, **betroffenes TI-CI mit alter und neuer Version**,
   Implementierungs-, Rollback- und Testplan, Begründung von Auswirkung und Dringlichkeit.
3. Anlegen bzw. ergänzen, danach neu lesen und die Checkliste gegen die Ist-Werte prüfen.
4. Dem Nutzer das Ergebnis mit offenen Punkten zeigen; erst nach Freigabe zur Bewertung senden.
5. Vorlauf einplanen: normatives Minimum sind **24 Stunden zur Hauptzeit** (= 3 Arbeitstage, Mo–Fr
   09–17 Uhr) zwischen Senden zur Validierung und Umsetzungsbeginn (GS-A_5610-03), sonst kann die gematik
   die Bewertung ablehnen. Das Handbuch empfiehlt mindestens 5–10 Arbeitstage, bei größeren Releases und Parent/Child mindestens
   10 Werktage. Child Changes können erst gesendet werden, wenn der Parent freigegeben ist.
6. Nach Genehmigung: Umsetzung im geplanten Fenster, Change-Aufgaben „Implementierung" und „Testing"
   mit Abschlusscode und aussagekräftigen Abschlussnotizen schließen. Der Verifikationsnachweis muss
   spätestens **16 Stunden zur Hauptzeit** nach der Umsetzung im Ticket stehen (GS-A_5601-01).

## Quellen

- gemKPT_Betr „Betriebskonzept Online-Produktivbetrieb", Version 3.69.0 (Stand 01.10.2026):
  https://gemspec.gematik.de/docs/gemKPT/gemKPT_Betr/latest/
- gemRL_Betr_TI „Übergreifende Richtlinien zum Betrieb der TI", Version 2.23.0:
  https://gemspec.gematik.de/docs/gemRL/gemRL_Betr_TI/latest/ – normative Prozessanforderungen
  (ausgewertet: Kap. 2–7; nicht ausgewertet: Kap. 8–12 Knowledge, Service Level, Performance,
  Servicekatalog, Notfall Management).
- gemLF_ITSM_CHM „IT Servicemanagement: Leitfaden Change Management", Version 1.0.0 (02.04.2025):
  https://gemspec.gematik.de/docs/gemILF/gemLF_ITSM_CHM/gemLF_ITSM_CHM_V1.0.0/ – Qualitätskriterien,
  Vorlaufzeiten, TI-CAB, Change-Freeze. Vor wichtigen Changes prüfen, ob es eine neuere Version gibt.
- gematik „Change Management Handbuch TI-ITSM Teilnehmer" (Rev. 1.1.0), „Detaillierter Fragenkatalog
  Changemanagement", On-Demand-Dokumentationen Change/Incident/Problem/Service Request Management
  (ZIS 2.0), RCA-Formular V2.0. Die Originale liegen lokal in `gematik-docs/` (nicht im Repository,
  per `.gitignore` ausgeschlossen) bzw. in der Wissensdatenbank-TI der gematik. Bei Zweifeln dort nachlesen.
- Interne Prozessdokumentation der eigenen Organisation: siehe `config.local.md`.
- Die technischen Feldnamen und Auswahlwerte wurden am 10.12.2026 per `describe_table` erhoben. Die
  gematik ändert Formulare ohne Ankündigung – Werte vor dem Schreiben immer frisch abfragen.
