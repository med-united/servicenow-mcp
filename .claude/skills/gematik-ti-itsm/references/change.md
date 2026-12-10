# Change Management im TI-ITSM (ZIS 2.0)

Quellen: Change Management Handbuch TI-ITSM Teilnehmer (Rev. 1.1.0), Fragenkatalog Changemanagement,
On-Demand-Dokumentation Change Management, gemKPT_Betr 3.69.0, gemRL_Betr_TI 2.23.0 (Kap. 7),
gemLF_ITSM_CHM 1.0.0. Tabelle: `change_request`,
Aufgaben: `change_task`.

## 1. Grundsätze

- **Jede** IT-Änderung an einer Komponente im Geltungsbereich der TI (PU, aber auch RU und TU) muss als
  Change erfasst werden. Unangemeldete Änderungen gelten als nicht autorisiert; an zulassungsrelevanten
  Softwareversionen sind sie kritisch und können eskaliert werden.
- Der **Change Bedarfsträger** (der Anbieter) verantwortet Beschreibung, Vollständigkeit, Umsetzung,
  Verifikation und Rollback. Das Change Management der gematik prüft formal (Vollständigkeit,
  Konsistenz, Nachvollziehbarkeit), koordiniert die fachliche Bewertung der Fachabteilungen und
  autorisiert auf deren Freigaben. Es setzt nichts um.
- Die durchgeführte Änderung muss **genau** der Dokumentation im Change entsprechen.
- A_23664 (gemKPT_Betr 5.2.2, für die dort genannten Anbieterrollen): Aus einem genehmigten Change darf
  innerhalb von 24 Stunden nach Ende des Wartungsfensters kein Incident der Priorität 1 zum eigenen CI
  entstehen.
- A_13575: Der RfC muss in Umfang und Bedarf **in sich vollständig** sein, sodass der GTI ihn ohne weitere
  Dokumente bewerten kann. Bei unzureichender Qualifizierung kann der GTI jederzeit mit Begründung
  zurückweisen (gemLF_ITSM_CHM 2.2, 2.3).
- GS-A_4398-02: Jeden Änderungsbedarf vorprüfen – genehmigungspflichtig ist er, sobald er die
  Außenschnittstelle des Produkts beeinflusst **oder** von Produkttypvorgaben abweicht.
- GS-A_5611: Umsetzung erst nach Autorisierung durch den GTI; einzige Ausnahme ist der Emergency Change.
- A_20221-01: Bei einem Change sind die Konfigurationen der geänderten Produktinstanzen zu versionieren
  und rückspielbar abzulegen; dem GTI ist auf Anfrage Auskunft zu geben.

## 2. Change-Art und Konstrukt wählen

| Art (`type`) | Wann | Genehmigung |
|---|---|---|
| Standard (`standard`) = „Pre-approved-Change" im Leitfaden | Wiederkehrende, risikoarme (Risiko höchstens „1 – Geringes Risiko"), **ausfallfreie** Änderung nach einer vorab mit der gematik abgestimmten Vorlage (eine je Use Case). Fast alle Felder sind vorbelegt. | automatisch **nach 24 Stunden zur Hauptzeit**; bis dahin kann die gematik ablehnen. Die gematik kann Vorlagen bei Störungen, Regelverstößen oder Missbrauch deaktivieren |
| Normal (`normal`) | Alle geplanten Änderungen, die weder Standard noch Emergency sind, z. B. Deployments an einem Fachdienst, Netzwerkänderungen. | kompletter Bewertungs- und Genehmigungsprozess, CAB gemäß Scope |
| Emergency (`emergency`) | Kurzfristige Änderung in der **PU** zur Behebung einer Notsituation: Nichtverfügbarkeit eines Dienstes, fehlgeschlagenes Deployment ohne Rollback-Möglichkeit, kritische Sicherheitslücke. Voraussetzung ist ein entsprechend klassifizierter **Incident**. | **innerhalb** der Servicezeiten der gematik Genehmigung erforderlich (ggf. TI-eCAB); **außerhalb** ohne Genehmigung, aber mit Vorab-Information; Dokumentation darf nachgezogen werden |

Hinweise:

- Begriffe: Was die Richtlinie „Standard-Change" nennt, heißt bei der gematik „Normal Change" in einer
  konkreten Betriebsumgebung; der ITIL-Standard-Change heißt im Leitfaden „Pre-approved-Change".
  „Master/Sub" in Richtlinie und Leitfaden = „Parent/Child" im System.
- Emergency: Der auslösende Incident **muss** unter „Verbundene Datensätze" verknüpft sein
  (gemLF_ITSM_CHM 2.2.6). Außerhalb der Servicezeiten ist der GTI **vor** der Durchführung zu
  informieren, und zwar an sdm@gematik.de, change_management@gematik.de, Incident_Management@gematik.de
  und Rufbereitschaft-TI@gematik.de. Ist der GTI nicht erreichbar, darf nach eigenem Ermessen umgesetzt
  werden, wenn (1) fachlich fundiert eine Notsituation vorliegt, die nur der Emergency Change löst,
  (2) die Dokumentation unverzüglich danach im TI-ITSM erstellt wird und (3) erkennbar keine finanziellen
  Auswirkungen für den GTI entstehen (GS-A_5361). Anweisungen des GTI ist zu folgen (GS-A_5378). In RU/TU gibt es keine Notfälle –
  dringende Änderungen dort als Normal Change mit „DRINGEND" im Titel und Anmeldung beim Change
  Management. SDM, Change Management und Beteiligte werden vom Bedarfsträger umgehend per E-Mail
  informiert. Die TI-Verifikation durch die gematik ist beim Emergency Change verpflichtend.
- Eigene Standard-Change-Vorlage vorschlagen: gespeicherten Change öffnen → Burger-Menü →
  „Standard-Change-Vorlage vorschlagen" → „Genehmigung anfordern". Die gematik bewertet und stellt die
  Vorlage bereit.
- Ein Change wird über „Alle" → Filter `Change` → „Neu erstellen" angelegt oder aus dem Kontextmenü eines
  Incidents/Problems (dann sind die Tickets automatisch verknüpft).

### Parent/Child (früher Master/Sub) – Staging

| | Parent Change | Child Change |
|---|---|---|
| Zweck | Rahmen und zentrale Planung über alle Umgebungen: *was* wird geändert | konkrete Umsetzung in *einer* Umgebung: *wo* und auf welchen Instanzen |
| Betriebsumgebung (`u_environment`) | `parent` | `RU`, `TU` oder `PU` |
| Betroffene TI-CIs | **Produkttypen** (zugehörige Liste „Betroffene Produkttypen", je Typ optional „Neue Produktversion") | **logische Produktinstanzen** der Umgebung (zugehörige Liste „Betroffene Produktinstanzen", optional „Neues Patchlevel") |
| Anlage | Kategorie „Deployment", Betriebsumgebung „Parent"; Produkttypen lassen sich erst **nach dem ersten Speichern** hinzufügen | aus dem Parent heraus über „Child Change erstellen" (Formkopfzeile); wesentliche Felder werden übernommen |
| Freigabe | Bewertungstask durch SDM/TRM | je Umgebung; ein Child kann erst zur Bewertung gesendet werden, **wenn der Parent freigegeben ist** |

- Bei einem Deployment Change ist **zwingend mindestens ein Produkttyp** aufzunehmen, sonst wird der
  Change abgelehnt. Bei der Auswahl der Produktversion werden nur **zugelassene** Produktversionen
  angezeigt – fehlt die Zielversion in der Liste, ist zuerst die Zulassung bzw. das Configuration
  Management zu klären (Service Request), nicht der Change zu „überreden".
- Im Child müssen die richtigen Produktinstanzen gewählt sein, damit die neuen Versionsstände in die
  Datenbank geschrieben werden.
- Nach der Freigabe sind die Inhalte fixiert und nicht mehr änderbar.
- Normal Changes können auch ohne Parent für eine einzelne Umgebung angelegt werden. Der
  Parent/Child-Prozess ist anzuwenden, sobald eine Änderung **mindestens zwei** Betriebsumgebungen betrifft
  (gemRL_Betr_TI 7.1.1.1).
- Ein Parent **ohne** verknüpfte Children ist nicht zulässig. Ein genehmigter Parent ist **keine**
  Genehmigung für die Umgebungen – jedes Child wird separat genehmigt (gemLF_ITSM_CHM 2.2.4, GS-A_5597-01).
- Reihenfolge grundsätzlich sequenziell **RU → TU → PU**. Ausnahmen (z. B. keine TU) müssen im Parent
  mit der gematik vereinbart und dort dokumentiert sein (gemRL_Betr_TI 7.2.6). Die Belegung von RU/TU
  ist mit dem GTI abzustimmen (GS-A_4419).
- Nach Abschluss des letzten Childs schließt der Teilnehmer auch den Parent ab; der GTI schließt den
  Gesamtvorgang, ggf. nach einem Post Implementation Review.
- TU und PU müssen denselben, in der TU getesteten Versionsstand (inkl. Patchlevel) haben.
- „Change kopieren" (Kontextmenü) übernimmt alles außer den betroffenen TI-CIs und dem Zeitplan.

### Versionierung und Zulassungsrelevanz

- Versionen bis einschließlich der **dritten Stelle** (Haupt-, Neben-, Revisionsnummer) sind
  zulassungsrelevant und gelten als fachapplikative Änderung. Reine Fehlerkorrekturen laufen über die
  vierte Stelle (Co-Revisionsnummer / Patchlevel) und sind nicht zulassungsrelevant.
- Anzugeben sind immer die **vor** dem Change betriebene (alte) und die **nach** Umsetzung anvisierte
  (neue) Version von Produkt, Produkttyp und logischer Produktinstanz. Fehlen diese Angaben, wird der
  Change abgelehnt.
- Die Zulassungsprüfung selbst läuft außerhalb des Change Managements; das Ergebnis kommt als
  Bewertungstask zurück.

## 3. Checkliste: Was ein Change enthalten muss

„Alle durch einen * gekennzeichneten Felder der Change-Eingabemaske sind detailliert zu befüllen."
Die Table API erzwingt diese Felder **nicht** – deshalb diese Liste abarbeiten und am Ende gegen den
gelesenen Datensatz prüfen. Ein Feld gilt nur als erfüllt, wenn es inhaltlich aussagekräftig ist.

Pflichtfelder laut Formular (Normal Change im Status „Neu", ausgelesen am 10.12.2026): Angefordert von
(`requested_by`), Kategorie, Unterkategorie, Auswirkung, Dringlichkeit, Risiko, Betriebsumgebung,
Kurzbeschreibung, Beschreibung, Auswirkung bei Nicht-Implementierung, Beschreibung der Auswirkung, der
Dringlichkeit und des Risikos, Implementierungsplan, Rollback-Plan, Testplan, Geplantes Start- und
Enddatum. Dazu kommt mindestens ein betroffenes TI-CI.

### Kopf und Klassifizierung

| Formularfeld | API-Feld | Hinweis |
|---|---|---|
| Typ / Modell | `type`, `chg_model` | `standard`, `normal`, `emergency` |
| Meldergruppe | `u_caller_group` | einziges von der API erzwungenes Pflichtfeld; eigene Zuweisungsgruppe |
| Zuweisungsgruppe | `assignment_group` | folgt aus dem TI-CI; nur in Ausnahmefällen manuell |
| Zugewiesen an | `assigned_to` | Mitglied der Zuweisungsgruppe |
| Kategorie (Änderungsgrund) | `category` | `Deployment` (inhaltliche/funktionale Änderung, die Versionsnummer und/oder Patchlevel ändert), `Product/service change` (kleinere Änderung, z. B. Konfiguration), `Incident/problem solution` (Korrekturmaßnahme; Incident/Problem **muss** verknüpft sein), `Maintenance` (Wartung, z. B. Sicherheitsupdates an Infrastruktur). Der Leitfaden nennt zusätzlich „Servicerequest" (abgestimmte, genehmigungspflichtige Service Requests) – Rohwert per `describe_table` prüfen. Die korrekte Wahl ist maßgeblich |
| Betriebsumgebung | `u_environment` | `RU`, `TU`, `PU`, `parent` – **vor** der Unterkategorie setzen, die Unterkategorie-Liste hängt davon ab |
| **Unterkategorie** | `u_subcategory` | **Die erlaubten Werte hängen von der Betriebsumgebung ab** (im Formular geprüft am 10.12.2026): bei `parent` nur `Erweiterung` und `Korrektur/Fehlerbehebung`; bei `PU` und `RU` (TU nicht geprüft, vermutlich gleich) nur `Produktive CIs mit geplantem Ausfall` und `Produktive CIs ohne geplanten Ausfall`. Die Table API nimmt auch einen unpassenden Wert an – das Formular zeigt das Pflichtfeld dann **leer**, und der Change wird abgelehnt. `describe_table` listet alle vier Werte ohne diese Abhängigkeit. „mit geplantem Ausfall" nur, wenn aus **Anwendersicht** eine Downtime des Dienstes entsteht. Alle Werte: `Produktive CIs mit geplantem Ausfall`, `Produktive CIs ohne geplanten Ausfall`, `Erweiterung`, `Korrektur/Fehlerbehebung` |
| Betroffene TI-CIs | Parent: Liste „Betroffene Produkttypen" / `business_service`; Child oder Einzel-Change: `cmdb_ci` (Produktinstanz) | `u_affected_cis` ist nur die schreibgeschützte Anzeige. Ohne TI-CI kann der Change nicht prozessiert werden. |
| Neue Produktversion / Neues Patchlevel | Spalten der zugehörigen Listen | im Formular per Doppelklick; ob das per Table API geht, vorher prüfen (siehe Abschnitt 6) |
| Auswirkung | `impact` | `1` Hoch, `2` Mittel, `3` Niedrig – Einfluss auf Dienst und Nutzende |
| Dringlichkeit | `urgency` | `1`–`3`; Priorität (`priority`) wird daraus berechnet und ist schreibgeschützt |
| **Risiko** | `risk` | **Rohwert ≠ Label:** `6` = 0 Kein Risiko, `5` = 1 Geringes, `4` = 2 Gewisses, `3` = 3 Mäßiges, `2` = 4 Hohes, `1` = 5 Sehr hohes Risiko. Leer = unvollständig. |
| Sicherheitsrelevant | `u_security_relevant` / `u_sicherheitsrelevant` | setzen, wenn ein Sicherheitsbezug bestehen könnte; benachrichtigt bei Umsetzung die Gruppe „GMTIK:GEM SI". Die Tabelle hat zwei gleich beschriftete Felder – nach dem Schreiben im Formular bzw. per `get_record` prüfen, welches das Häkchen trägt |
| Lokale Referenz | `u_local_reference` | Schlüssel des internen Tickets im lokalen Ticketsystem |
| Zu genehmigen bis | `u_to_be_approved_by` | optional; Deadline für die Genehmigung bei zeitkritischen Changes |
| Beobachtergruppen | `u_watch_groups` | optional; Leserecht für weitere Teilnehmergruppen, gilt nur für dieses Ticket, nicht für Aufgaben |

Risikostufen: Kein Risiko = keine Auswirkungen, keine erkennbaren Risiken · Niedrig = minimale
Auswirkungen, mit geringem Aufwand rückgängig zu machen · Gewiss = überschaubar, durch
Standardmaßnahmen kontrollierbar · Mäßig = spürbare Auswirkungen möglich, zusätzliche Tests oder
Genehmigungen · Hoch = erhebliche Auswirkungen auf kritische Systeme, umfassende Planung und
Notfallmaßnahmen · Sehr hoch = gravierende Auswirkungen, höchste Aufmerksamkeit und
Management-Genehmigung.

### Beschreibung

| Formularfeld | API-Feld | Muss beantworten (Fragenkatalog) |
|---|---|---|
| Kurzbeschreibung | `short_description` | Zweck des Changes in wenigen Worten; bei dringenden RU/TU-Changes „DRINGEND" voranstellen |
| Beschreibung | `description` | **Warum** wird der RfC benötigt (Kontext)? **Was** wird gemacht (grobe Tätigkeiten)? Erwarteter Nutzen, Auswirkung, alte → neue Version, Bezug zu Anforderung, Incident oder Problem |

### Registerkarte „Planung"

| Formularfeld | API-Feld | Muss beantworten |
|---|---|---|
| Auswirkung bei Nicht-Implementierung | `justification` | fachliche/technische Notwendigkeit; Konsequenzen, wenn der Change **nicht** umgesetzt wird |
| Beschreibung der Auswirkung | `u_reason_impact` | Aus Sicht des Servicenehmers/Endanwenders, mindestens an der Außenschnittstelle des Dienstes: **Was genau funktioniert wie lange und für wen nicht?** Welche Auswirkungen auf Dienst, Leistungserbringer, Krankenkassen, Versicherte? Wenn ein Ausfall möglich ist: wie lange etwa im angegebenen Fenster? |
| Beschreibung der Dringlichkeit | `u_reason_urgency` | Gibt es eine Deadline? Bis wann muss umgesetzt sein? Hohe Dringlichkeit immer begründen. |
| Beschreibung des Risikos | `risk_impact_analysis` | Welche Risiken/Szenarien **bei** der Umsetzung? Welche **in der Folge**? Sind Servicebeeinträchtigungen möglich, welche? **Wie werden die Risiken mitigiert?** |
| Implementierungsplan | `implementation_plan` | Wie wird vorgegangen – die wesentlichen Schritte |
| Rollback-Plan | `backout_plan` | Wie wird der vorherige Zustand wiederhergestellt? Aussagekräftig, nicht nur „Rollback möglich" |
| Testplan („Plan für das Erstellen und Testen") | `test_plan` | Aussagekräftige Testszenarien, möglichst **Ende-zu-Ende aus Sicht des Servicenehmers/Endanwenders**: Nachweis, dass der Change wie geplant wirkt und der Dienst verfügbar und funktional bleibt (GS-A_5599-01), auch in der Auswirkung auf andere TI-Services (GS-A_5600-01). Bei Staging: Bezug zum Testlauf in der vorgelagerten Umgebung. Genau diese Szenarien werden nach der Umsetzung verifiziert |

„Nicht erforderlich" ist nur mit Begründung akzeptabel (z. B. rein administrative Änderung ohne
technischen Eingriff) und sollte trotzdem sagen, woran der Erfolg geprüft wird.

### Registerkarte „Zeitplan"

| Formularfeld | API-Feld | Hinweis |
|---|---|---|
| **Geplantes Startdatum** | `start_date` | Beginn der Implementierung (UTC schreiben). Im Parent: Zeitraum der übergeordneten Umsetzung (gesamtes Staging). |
| **Geplantes Enddatum** | `end_date` | Ende der Implementierung. Im Parent empfiehlt die gematik den Releasezeitpunkt des PU-Childs. |
| Geplanter Ausfallbeginn | `u_outage_planned_start_date` | nur bei Unterkategorie „Produktive CIs mit geplantem Ausfall" bearbeitbar; wichtig für Grace Periods |
| Geplantes Ausfallende | `u_outage_planned_end_date` | muss wie der Beginn **innerhalb** von Start-/Enddatum (Wartungsfenster) liegen |
| Details zur Ausfalldauer | `u_outage_duration_details` | bei geplantem Ausfall Pflicht: **wie lange und wie häufig** der Ausfall im Ausfallzeitraum auftritt; realistisch und auf ein Minimum geschätzt |

Regeln für das Fenster (gemLF_ITSM_CHM 2.2.2, 2.2.3, 2.3.1, 2.3.4):

- **Vorlaufzeit (GS-A_5610-03):** mindestens **24 Stunden zur Hauptzeit** zwischen Senden zur Validierung
  und Umsetzungsbeginn – beim Parent bis zum Beginn des ersten Childs, bei jedem Child bzw. Einzel-Change
  bis zu seinem Beginn. Hauptzeit ist Mo–Fr 09–17 Uhr ohne bundeseinheitliche Feiertage, also **3
  Arbeitstage**. Wird die Frist unterschritten, kann der GTI die Bewertung ablehnen (Stornierung oder
  Neuplanung). Vor dem Senden nachrechnen.
- Das Fenster umfasst die Dauer des Wartungsfensters einschließlich eines möglichen Rollbacks.
- Änderungen in der **PU** grundsätzlich in der Nebenzeit, nicht über mehrere Tage; im selben Zeitfenster
  nicht mehrere PU-Deployments. Ausnahmen mit der gematik abstimmen.
- Wiederkehrende **Change-Freezes in der PU:** jeden Sonntag 18:00 bis Montag 06:00 Uhr · der Werktag vor
  dem Quartalswechsel ab 18:00 bis zum Folgetag 06:00 Uhr · die Zeit zwischen Weihnachten und Neujahr ·
  für Anbieter VSDM zusätzlich samstags 08:00–20:00 Uhr. Der GTI kann jederzeit weitere Freezes ausrufen
  oder eine Umplanung verlangen.
- **TI-CAB** (wöchentlich): In-Scope sind PU-Änderungen an den im Leitfaden gelisteten Diensten mit
  geplanter Downtime, als Deployment (mindestens Patchlevel) oder mit erhöhtem Risiko. Solche Changes
  müssen **2 Tage vor dem CAB** im TI-ITSM erfasst sein und werden erst nach Besprechung freigegeben;
  die Teilnahme ist dann verpflichtend. Ob der eigene Dienst gelistet ist: Leitfaden Kap. 2.3.2.

Die Registerkarte „Konflikte" (`conflict_status`) prüft automatisch Überschneidungen mit anderen
Deployment-Changes, Wartungsfenstern und Change Freezes – nach dem Setzen der Termine ansehen.

### Zusätzlich im Parent (Rahmen)

- Bedarf der Änderung grob, aber nachvollziehbar dokumentiert oder referenziert
- Bezug zur übergeordneten fachlich-technischen Änderung an der TI-Komponente
- aktuell betriebene und anvisierte Version von Produkt, Produkttyp und logischer Produktinstanz
- Zeitraum der übergeordneten operativen Umsetzung

### Zusätzlich in jedem Child (je Zielumgebung)

- Referenz auf den Parent (`parent`)
- Referenz auf den Testlauf (und ggf. festgestellte Abweichungen)
- Einschätzung der Abhängigkeiten zu anderen Komponenten/Systemen
- Risikobewertung, Fallback-Mechanismus, Details der konkreten Umsetzung
- aktuell betriebene und anvisierte Version
- Implementierungszeitraum in dieser Umgebung

### Verbundene Datensätze

Bestehende Incidents, Problems und Changes verknüpfen. Pflicht bei Kategorie Incident-/Problemlösung und
beim Emergency Change (Incident); ein Change zur Problemlösung verweist auf das Problem (GS-A_3987).

### Anhänge

Zusatzinformationen (Releasenotes, Testprotokolle, Ablaufpläne, Service-Interaktionsbogen) als Anhang
über die Büroklammer in der Formkopfzeile. Verweise auf Anforderungstickets und Spezifikationen sind
bei Softwarebereitstellungen ausdrücklich empfohlen.

## 4. Lebenszyklus

| Status (`state`) | Bedeutung | Wer handelt |
|---|---|---|
| Neu (`-5`) | erstellt, jederzeit bearbeitbar | Teilnehmer füllt alle Pflichtangaben und sendet |
| Bewerten (`-4`) | formale Validierung durch das Change Management der gematik | gematik; bei Lücken Rückgabe in „Neu" oder Ablehnung/Annullierung |
| Autorisieren (`-3`, in der Doku „Genehmigen") | fachliche Bewertung und Entscheidung der Fachabteilungen, ggf. CAB | gematik |
| Geplant (`-2`) | genehmigt; Termine und Schritte stehen fest | Teilnehmer wartet auf das Fenster |
| Implementieren (`-1`) | Umsetzung und Verifikation; zwei Change-Aufgaben entstehen automatisch | Teilnehmer |
| Prüfen (`0`) | gematik prüft, ob der Change erfolgreich war | gematik |
| Geschlossen (`3`) | abgeschlossen; Abschlussinformationen pflegt die gematik | – |
| Abgebrochen (`4`) | annulliert oder nicht weiterverfolgt; Grund in den Arbeitsnotizen | – |

Zeitverhalten (Handbuch): Bearbeitung je nach Umfang mindestens etwa **5–10 Tage** einplanen;
größere und kritische Änderungen sowie Parent/Child mindestens **10 Werktage**. Validierung etwa ein
Arbeitstag, Autorisierung nach Vorliegen aller Freigaben höchstens ein Arbeitstag. Die fachliche
Bewertung ist die längste Phase. Service Level laut gemKPT_Betr: Reaktionszeit CHG 40 h zur Hauptzeit.
Dringende Changes beim Change Management anmelden. Normatives Minimum ist die Vorlaufzeit von 24 Stunden
zur Hauptzeit (siehe Abschnitt 3, „Zeitplan").

Das Feld `approval` zeigt den Genehmigungsstand (`rejected` = Abgelehnt, „Noch nicht beantragt" usw.).
Beobachtet (12/2026): Ein abgelehnter Change steht mit `approval=rejected` wieder in `state=-5`
(Neu), ist also an den Ersteller zurückgegeben und kann ergänzt werden.

### Umsetzung und Abschluss

1. Im Status „Implementieren" unter „Zugehörige Listen" → „Change-Aufgaben" zwei Aufgaben bearbeiten:
   **Implementierung** und **Testing**. Beide müssen zwingend abgeschlossen werden.
2. Je Aufgabe: Status „Abgeschlossen", **Abschlusscode** (`close_code`) und **Abschlussnotizen**
   (`close_notes`, aussagekräftig: Ergebnis und Abweichungen).

   | Abschlusscode | Rohwert | Wann |
   |---|---|---|
   | Erfolgreich | `successful` | Änderung erfolgreich umgesetzt |
   | Erfolgreich mit Problemen | `successful_issues` | umgesetzt, aber unerwartete Probleme – in den Notizen beschreiben |
   | Nicht erfolgreich | `unsuccessful` | nicht oder fehlerhaft durchgeführt – Abweichungen beschreiben |
   | Fehlgeschlagen mit Rollback | `fehlgeschlagen_mit_rollback` | nicht erfolgreich und zurückgerollt – Abweichungen beschreiben |

3. **Verifikation:** Unmittelbar mit der Umsetzung den Dienst auf Verfügbarkeit und Funktion testen –
   mindestens die Szenarien aus dem Testplan, Ende-zu-Ende beim Client (A_24799, GS-A_5601-01). Das
   Ergebnis gehört in das Feld „Build- und Testergebnis" bzw. die Abschlussnotizen der Aufgabe „Testing"
   und muss dem GTI **spätestens 16 Stunden zur Hauptzeit** (2 Arbeitstage) nach der Umsetzung
   vorliegen. Nachweise auch als Anhang, z. B. erfolgreicher Login in einer Versicherten-App, Protokoll
   eines Friendly-User-Tests, Auszug einer Loganalyse, Screenshot eines Monitoring-Dashboards direkt
   nach der Umsetzung. Ist die Verifikation **nicht** erfolgreich: umgehend einen Incident anlegen.
   Umsetzung und Verifikation im Vier-Augen-Prinzip; betroffene Teilnehmer und Kunden vorab selbst
   informieren (gemLF_ITSM_CHM 2.4).
3a. Arbeitsschritte, Tests und Abweichungen während der Umsetzung in den Arbeitsnotizen dokumentieren.
   Abweichungen von der Planung (Zeit, Inhalt, Auswirkung) **unverzüglich** dem GTI melden
   (GS-A_4418-01); den Change-Datensatz laufend aktuell halten (GS-A_4417-01).
   Tatsächliche Zeiten: `work_start`/`work_end`, bei Ausfall `u_outage_actual_start_date`/`_end_date`.
4. Der Status des TI-CI ist nach erfolgreicher Umsetzung durch den Bedarfsträger von „geplant" auf
   „implementiert" zu setzen; die gematik setzt danach „validiert".
5. Schlägt die Umsetzung fehl oder lassen sich Probleme im Wartungsfenster nicht lösen: **umgehend**
   Rollback nach dem dokumentierten Plan (Entscheidung beim Bedarfsträger; der GTI kann ihn anweisen,
   GS-A_4424-01) und im Ticket dokumentieren,
   Version des TI-CI zurücksetzen, ggf. Incident mit Bezug zum Change anlegen (aus dem Change heraus:
   „Zugehörige Listen" → „Durch Change verursachte Incidents" → „Neu"). Für einen neuen Versuch ist ein
   **neuer RfC** nötig. IDs von Change, Incident und Folge-Change gegenseitig referenzieren.
6. Wird der Change nicht umgesetzt: sofort annullieren und den Grund dokumentieren.
7. Nach Abschluss oder Abbruch den Change bewerten und erkannte Optimierungsmöglichkeiten dem GTI
   mitteilen (GS-A_4425-01). Die Konfigurationsdaten der CMDB werden nach Abschluss aktualisiert
   (GS-A_4399-01) – prüfen, ob die Versionsstände stimmen.

## 5. Abgelehnten oder zurückgegebenen Change reparieren

1. Wortlaut der Ablehnung beschaffen (Benachrichtigungsmail an Antragsteller/Zuweisungsgruppe, Notizen
   im Ticket). Liefert die API die Notizen nicht, den Nutzer fragen.
2. Datensatz und alle Children lesen und **Feld für Feld** gegen Abschnitt 3 prüfen. Typische Lücken:
   - `u_subcategory` passt nicht zur Betriebsumgebung und erscheint im Formular deshalb leer (so
     geschehen bei einem per API angelegten Parent mit „Produktive CIs ohne geplanten Ausfall")
   - `risk` leer (per API angelegte Changes haben oft kein Risiko)
   - `start_date` / `end_date` leer, vor allem im Parent
   - Vorlaufzeit von 24 Stunden zur Hauptzeit (3 Arbeitstage) unterschritten, Fenster in einem
     Change-Freeze oder PU-Änderung in der Hauptzeit
   - Parent ohne Children; Staging nicht RU → TU → PU und die Ausnahme nicht im Parent dokumentiert
   - Risikobeschreibung ohne Mitigation; Testplan nicht Ende-zu-Ende aus Anwendersicht
   - Incident/Problem nicht verknüpft (Incident-/Problemlösung, Emergency)
   - kein TI-CI bzw. im Parent kein Produkttyp oder keine „Neue Produktversion"
   - alte und neue Version nicht nachvollziehbar angegeben
   - Unterkategorie „mit geplantem Ausfall", aber Ausfallfelder leer oder außerhalb des Fensters
   - Planungsfelder nur mit Floskeln gefüllt, Rollback nicht aussagekräftig
   - Children gesendet, bevor der Parent freigegeben war; Children mit denselben Lücken wie der Parent
   - Zielversion nicht zugelassen bzw. nicht in der Auswahlliste
3. Fehlende Angaben gesammelt beim Nutzer erfragen, eintragen, neu lesen, Checkliste abhaken.
4. Erst nach Freigabe des Nutzers erneut zur Bewertung senden. Ist der Change bereits abgeschlossen
   abgelehnt/annulliert, über „Change kopieren" einen neuen anlegen (TI-CIs und Zeitplan neu setzen).

## 6. Arbeiten über das servicenow-MCP

- `create_record`/`update_record` auf `change_request` schreiben die Felder aus Abschnitt 3. Reihenfolge:
  erst `u_environment`, `category`, dann `u_subcategory` und TI-CI.
- Datumsfelder in UTC: 11.12.2026 10:00 MEZ → `2026-12-11 09:00:00`.
- `u_affected_cis` ist schreibgeschützt. Die Produkttypen des Parents und die Spalten „Neue
  Produktversion"/„Neues Patchlevel" liegen in zugehörigen Listen (eigene Tabellen). Vor dem Schreiben
  prüfen, ob die Table API sie erreicht; sonst den Nutzer bitten, diese Angaben im Formular zu setzen,
  und anschließend per `get_record` kontrollieren, dass `u_affected_cis` gefüllt ist.
- Child Changes möglichst über die UI-Aktion „Child Change erstellen" anlegen lassen; per API angelegte
  Children brauchen `parent` und alle übernommenen Felder ausdrücklich.
- **Vor dem Senden im Formular gegenprüfen.** Nur das Formular kennt abhängige Auswahllisten und
  Pflichtfeldregeln. Den Change im Browser öffnen (`/change_request.do?sys_id=…`) und prüfen, dass kein
  Pflichtfeld leer ist – per Skript z. B. über `g_form.isMandatory(feld)` und `g_form.getValue(feld)` –
  und dass in der zugehörigen Liste der Produkttypen die „Neue Produktversion" steht. Ein Wert, den die
  API zurückliefert, kann im Formular trotzdem leer sein.
- Gesendet wird mit der UI-Aktion **„Genehmigung anfordern"** (Formkopfzeile). Danach steht der Change
  in `state=-4` (Bewerten) mit `approval=requested`.
- Das „Senden" zur Bewertung ist eine UI-Aktion mit Pflichtfeldprüfung. Ein direkter Statuswechsel per
  API umgeht diese Prüfung – deshalb die Checkliste vorher vollständig erfüllen und den Statuswechsel
  nur auf ausdrücklichen Auftrag ausführen.
- Journal-Felder (`comments_and_work_notes`) können per ACL leer zurückkommen, obwohl Einträge
  existieren. Leer heißt dann nicht „keine Rückmeldung".

## 7. Benachrichtigungen (nur Produktivinstanz)

Zuweisung neuer Change-Aufgaben oder Change Requests → Zuweisungsgruppe/zugewiesene Person ·
Genehmigung/Ablehnung → Antragsteller/Zuweisungsgruppe · neuer Kommentar → zugewiesene Person ·
Freigabe eines Changes → TI-Teilnehmer · sicherheitsrelevanter Change in Umsetzung → „GMTIK:GEM SI" ·
vergebene Leseberechtigung → berechtigte Gruppe.
