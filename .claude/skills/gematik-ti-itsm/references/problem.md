# Problem Management und RCA im TI-ITSM (ZIS 2.0)

Quellen: On-Demand-Dokumentation Problem Management (Stand 08.12.2026), RCA-Formular V2.0,
gemKPT_Betr 3.69.0, gemRL_Betr_TI 2.23.0 (Kap. 3.2.3 und 4). Tabelle: `problem`, Aufgaben: `problem_task`.

## 1. Grundsätze

- Ein Problem ist die (bekannte oder unbekannte) **Ursache** eines oder mehrerer Incidents, nicht die
  akute Störung. Ziel: Ursache finden, dauerhaft beseitigen, Wiederholung verhindern; bis dahin einen
  Workaround dokumentieren.
- **RCA-Pflicht (normativ, gemRL_Betr_TI):** Bei Incidents der **Priorität 1 oder 2** ist die Root Cause
  Analysis **unaufgefordert** innerhalb der Service Level zu erstellen und an den GTI zu übermitteln
  (A_24983); bei Priorität 3 oder 4 auf Anfrage (A_24984). Der GTI kann vorab einen Draft verlangen;
  auch beteiligte Teilnehmer müssen auf Anfrage eine RCA liefern (A_18405) und Rückfragen beantworten
  (A_18406). Die On-Demand-Dokumentation nennt die Pflicht nur für Priorität 1 und „auf Anforderung" für
  Priorität 2 – maßgeblich ist die Richtlinie. Fordert die gematik eine RCA an, ist sie der Melder des
  Problems.
- **Übergreifend** und damit im TI-ITSM zu erfassen ist ein Problem, wenn mehrere Teilnehmer für Analyse
  und Lösung nötig sind, es lokal Priorität 1 oder 2 hätte oder der GTI Koordinationsbedarf feststellt
  (gemRL_Betr_TI 4.1.1, GS-A_3959).
- Das Kennzeichen **AFO-RCA** (`u_afo_rca`, schreibgeschützt) markiert solche Problems; daran wird
  (künftig) das zugehörige SLA gemessen. Dazu gehören `u_draft_rca_geschlossen` und
  `u_final_rca_geschlossen`.
- Unabhängig davon ist die Ursachenanalyse in ServiceNow für **alle** Prioritäten nötig, um von
  „Ursachenanalyse" nach „Korrektur in Bearbeitung" zu kommen.

## 2. Rollen

| Rolle | Aufgabe |
|---|---|
| Melder | meldet das Problem als Betroffener und verifiziert das Ergebnis |
| Verursacher | pflegt alle Problem-Informationen, untersucht, identifiziert, setzt um und dokumentiert die Lösung |
| gematik | hat jederzeit Einblick, bewertet angeforderte RCAs inhaltlich (manuell) und validiert final |

## 3. Checkliste: Angaben im Problem

Anlegen: „Alle" → Filter `Problem` → „Neu erstellen", oder aus einem Incident über das Kontextmenü
„Problem erstellen" (verknüpft automatisch).

| Formularfeld | API-Feld | Hinweis |
|---|---|---|
| Problemstellung | `short_description` | Pflicht; kurze Zusammenfassung |
| Beschreibung | `description` | ausführliche, aussagekräftige Darstellung |
| Meldergruppe | `u_caller_group` | Pflicht |
| Störungsbeginn | `work_start` | Pflicht (UTC) |
| Produkttyp | `business_service` | technischer Bereich der TI; höchste Ebene, auf der das Problem auftritt |
| Verursachende Produktinstanz | `cmdb_ci` | konkrete auslösende Komponente; füllt die Zuweisungsgruppe automatisch (über die hinterlegte Supportgruppe) und bestimmt die SLA-Schwellwerte. **Beim Abschluss prüfen**, ob die tatsächlich verursachende Instanz eingetragen ist |
| Zuweisungsgruppe / Zugewiesen an | `assignment_group` / `assigned_to` | bei Bedarf manuell änderbar; Wechsel der Gruppe leert „Zugewiesen an" |
| Auswirkung / Dringlichkeit | `impact` / `urgency` | bestimmen Priorität und Service Level – Auswahl sorgfältig prüfen |
| Kategorie / Unterkategorie | `category` / `subcategory` | erst Kategorie |
| Betriebsumgebung | `u_environment` | |
| Sicherheitsrelevant / Datenschutzrelevant | `u_sicherheitsrelevant` / `u_datenschutzrelevant` | erzeugen bei der gematik die Problemaufgabe „Sicherheitsvorfall" bzw. „Datenschutzvorfall" |
| Beobachtergruppen | `u_watch_groups` | Leserecht nur für dieses Ticket, nicht für Aufgaben |
| Hinweise zur Ursache / zur Korrektur / Workaround | `cause_notes` / `fix_notes` / `workaround` | Analyseinformationen (auch in der Problemaufgabe) |

## 4. Lebenszyklus

| Status (`state`) | Bedeutung | Zu tun |
|---|---|---|
| Neu (`101`) | Anfangszustand | Pflichtfelder füllen, Problem vollständig beschreiben, zuständiger Gruppe zuweisen |
| Bewerten (`102`) | Relevanz, Umfang, Priorisierung, Planung | Vollständigkeit prüfen, Kategorie und Priorität festlegen, Problemaufgabe „Ursachenanalyse" erstellen |
| Ursachenanalyse (`103`, „Analyse der zugrunde liegenden Ursache") | Untersuchung über Hypothesen und Tests | RCA durchführen, Ergebnisse dokumentieren, Workarounds und nötige Changes identifizieren |
| Korrektur in Bearbeitung (`104`) | Lösung bzw. Change wird umgesetzt | dauerhafte Lösung umsetzen, ggf. Change erstellen, Maßnahmen dokumentieren |
| Gelöst (`106`) | Ursache behoben, Wirksamkeit verifiziert | Verifikation durch den Melder, Ticket aktualisieren |
| Geschlossen (`107`) | endgültig, Dokumentation vollständig | Datenvollständigkeit prüfen, Review |

`state` ist per API schreibgeschützt – die Phasenwechsel entstehen durch Aktionen und Problemaufgaben.

### Problemaufgaben

Ein neues Problem kann erst auf „Bewerten" gesetzt werden, wenn die Pflichtfelder gefüllt sind **und**
eine Problemaufgabe existiert. „Zugehörige Links" → „Problemaufgaben" → „Neu" → Modell wählen:

| Modell bzw. Aufgabentyp | Zweck |
|---|---|
| Ursachenanalyse | Ermittlung und Dokumentation der Hauptursache; wenn nachhaltige Lösung und Prävention nötig sind |
| Allgemein | einfache oder einmalige Probleme ohne komplexe Analyse |
| Maßnahme | je **terminierter** Lösung eine Aufgabe; das Fälligkeitsdatum ist Grundlage des Maßnahmentrackings, sprechender Titel. Mit gesetzter „Jira Referenz" wird die Maßnahme gematik-intern geteilt (Änderungen außer Notizen werden übertragen). Abschluss verlangt eine kurze Notiz |
| Verifikation | der Melder verifiziert die Lösung: Abschlusscode wählen; bei „Nicht erfolgreich" die Prüfungserkenntnisse in den Abschlussinformationen hinterlegen – der Vorgang geht in Phase „Neu" an die Zuweisungsgruppe zurück |

Ursachenanalyse-Aufgabe:

1. Inhalte des Problems übernehmen; Pflichtfelder **Kurzbeschreibung** und **Zuweisungsgruppe**
   (wer das Ticket selbst erstellt hat, weist sich die Aufgabe zu).
2. Registerkarte „Analyseinformationen": **Hinweis zur Ursache** (identifizierte oder vermutete
   Hauptursache und warum das Problem auftrat), **Hinweis zur vorgeschlagenen Korrektur** (geplante
   Maßnahme, wie nachhaltig gelöst wird), **Workaround** (temporäre Lösung und wie die Verfügbarkeit
   sichergestellt wird). Fehlende Angaben sind vor dem Schließen der Aufgabe nachzutragen.
3. „Absenden" → das Problem wechselt nach „Ursachenanalyse".
4. Die Phase „Ursachenanalyse" wird erst verlassen, wenn **alle** Aufgaben vom Typ Ursachenanalyse
   abgeschlossen sind. Mit „Erneut bewerten" lässt sich eine Analyse wieder öffnen; alte Werte bleiben.

Bearbeitbar sind Aufgaben nur im Reiter „Problemaufgaben"; „Zugehörige Datensätze" zeigt alle Aufgaben
mit Gruppe, Status und Abschlussnotiz zur Übersicht.

## 5. RCA-Dokument (Formular V2.0)

Wird eine RCA angefordert, das gematik-Formular „Root Cause Analyse (RCA)" ausfüllen und am Problem
anhängen. Inhalt:

1. **Allgemeine Daten:** Datum der Anforderung und der Bereitstellung; TI-ITSM-Incident-Nummer(n) (bei
   gleicher Ursache mehrere), TI-ITSM-Problem-Nummer, Titel; Start der Störung, Start von Analyse &
   Entstörung, Ende der Störung (jeweils TT.MM.JJJJ hh:mm CET); RCA-Anforderer (gematik), Service
   Provider, technischer Ansprechpartner (Ersteller), verantwortliche Person (Prüfer/Freigeber).
2. **Incident Details:** Kurzbeschreibung, fehlerauslösender Prozessschritt (unmittelbarer Auslöser),
   Entstörungsmaßnahme (kurzfristig), Auswirkungen auf den TI-Service, betroffener Dienst.
3. **Ursache & Lösung:** Ursachenkategorie, Beschreibung der Hauptursache(n) (so lange „Warum?" fragen,
   bis der nicht wie vorgesehen funktionierende Schritt/Prozess gefunden ist), Korrekturmaßnahmen/Lösung
   (systematische Vorbeugung), Wiederholungswahrscheinlichkeit (hoch/mittel/gering mit Begründung).
4. **Chronologischer Ablauf:** Zeitpunkt (hh:mm CET), Aktivität, Beschreibung – Erkennung, Erfassung,
   Kategorisierung, Priorisierung, Untersuchung & Diagnose, Lösung identifiziert, Lösung,
   Wiederherstellung, Abschluss.
5. **Folgemaßnahmen** (SMART): Maßnahme, erwartetes Ergebnis, Verantwortlicher, Fertigstellungsdatum,
   Status (geplant / in Bearbeitung / abgeschlossen). Jede terminierte Maßnahme zusätzlich als
   Problemaufgabe „Maßnahme" anlegen; nötige Änderungen als RfC.
6. **Informationsgrafiken** (optional).

Zeiten und Ursachen nur aus belegten Quellen (Monitoring, Logs, internes Ticket) übernehmen.
Service Level RCA siehe `betriebskonzept.md`.

## 6. Weitere Funktionen

- **Diskutieren** (Formkopf): fachlicher Austausch im Ticket mit ausgewählten Teilnehmern – sie müssen
  das Ticket sehen dürfen (Beobachtergruppen). Niemand ist verpflichtet, darüber zeitnah zu antworten.
- **Arbeitsnotizen** für die Bearbeiter; **Arbeitsnotizenliste**, um Nutzer über neue Notizen zu informieren.
- **SLAs überwachen:** im Problem sichtbar; die Schwellwerte beruhen auf dem CI der verursachenden
  Produktinstanz, die Werte gehen nach Abschluss ins Reporting.
- **Change aus dem Problem:** Kontextmenü → „Normal / Standard / Notfall Change erstellen" (`rfc`).
- **Incidents verknüpfen:** „Zugehörige Links" → „Incidents" → „Neu"/„Hinzufügen".
- **Stornieren** darf der Serviceverantwortliche, wenn sich Störung, Fehler oder Ursache nachvollziehbar
  und dokumentiert erledigt haben oder das Ticket irrtümlich angelegt wurde (GS-A_5377). **Abbrechen**
  nur mit Zustimmung des GTI, wenn Auswirkung und Behebungsaufwand in keinem wirtschaftlichen oder
  sicherheitsrelevanten Verhältnis stehen (GS-A_5588). Der GTI prüft beides; bei Ablehnung geht das
  Problem zurück in die Bearbeitung.
- **Pending:** Für unverschuldete, nicht planbare administrative oder organisatorische Wartezeiten kann
  beim GTI beantragt werden, einen Zeitraum als „Pending" zu markieren; er zählt dann nicht in die
  Service Level. Die Entscheidung liegt allein beim GTI (A_24968).
- Wird für die Lösung eine Änderung an der TI gebraucht: Change über das TI-ITSM **mit Verweis auf das
  Problem** (GS-A_3987). Für die Nutzung von RU/TU zur Analyse ist ein Service Request zu stellen
  (GS-A_3984).
- Verifikation: Der Melder prüft die Lösung innerhalb der Verifikationsfrist (GS-A_3988); bei Ablehnung
  läuft die Lösungszeit weiter (GS-A_3989); ohne Rückmeldung bis Fristablauf kann geschlossen werden
  (GS-A_3971). Nach der Behebung die Wissensdatenbank der TI um die Lösungsinformationen ergänzen
  (GS-A_3991).
- Listenansicht „Risiko akzeptiert": Problem wird akzeptiert, keine weiteren Maßnahmen geplant.

## 7. Benachrichtigungen (nur Produktivinstanz)

Zuweisung eines Problems → Zuweisungsgruppe · Zuweisung zur Bewertung und Lösung → Zuweisungs- bzw.
Supportgruppe · Abschluss/Schließung → Ersteller und Zuweisungsgruppe · neuer Kommentar → zugewiesene
Person bzw. Gruppe · Zuweisung einer Problemaufgabe → Person bzw. Gruppe der Aufgabe.
