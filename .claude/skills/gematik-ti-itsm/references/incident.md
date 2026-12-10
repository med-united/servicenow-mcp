# Incident Management im TI-ITSM (ZIS 2.0)

Quellen: On-Demand-Dokumentation Incident Management, gemKPT_Betr 3.69.0, gemRL_Betr_TI 2.23.0 (Kap. 3).
Organisationseigene Abläufe (Rufbereitschaft, interne Tickets, Gruppen): `config.local.md`.
Tabelle: `incident`, Aufgaben: `incident_task`.

## 1. Wann ein Incident an die gematik geht

Ein Incident ist eine ungeplante Unterbrechung oder Qualitätsminderung eines Services. Über das TI-ITSM
wird gemeldet, wenn

- die Verfügbarkeit eines an die TI angeschlossenen Dienstes betroffen ist,
- die Interoperabilität mit anderen TI-Teilnehmern beeinträchtigt ist,
- ein Sicherheitsvorfall TI-Komponenten betrifft,
- die gematik oder ein anderer Teilnehmer den Vorfall bereits gemeldet hat oder teilnehmerübergreifende
  Koordination nötig ist.

Normativ (gemRL_Betr_TI 3.1.1, GS-A_3876): Jeder Incident ist darauf zu prüfen, ob er **übergreifend** ist.
Das ist er, wenn

- zur Bewältigung mehrere TI-ITSM-Teilnehmer nötig sind, oder
- er lokal die Kriterien für Priorität 1 oder 2 erfüllt (Tabellen in Abschnitt 3), oder
- der eigene Service nicht oder nicht innerhalb der SLAs nach gemSpec_Perf erbracht werden kann, oder
- der eigene Service als Unterstützungsservice den Service eines anderen Teilnehmers beeinträchtigt, oder
- eine geforderte Redundanz so gestört ist, dass eine weitere Störung die Service Level verletzen würde.

Übergreifende Incidents **müssen** im TI-ITSM erfasst werden (GS-A_3886-01); alles andere bleibt lokal.
Fällt das TI-ITSM aus, wird direkt kommuniziert und im System nachdokumentiert (GS-A_5402).

Abgrenzung: Fehlerhaft oder unvollständig umgesetzte **Anforderungen** sind in der Anforderung zu
beanstanden – das ist kein Incident.

A_24981 (gemKPT_Betr 4.2.1): Auf ausdrückliche Aufforderung des GTI muss der Teilnehmer unverzüglich,
spätestens nach **10 Minuten**, eine erste Einschätzung geben können, ob sein Service beeinträchtigt ist.

### Vor der Meldung (intern)

1. Vorfall intern verifizieren und die Auswirkung auf TI-Services einschätzen.
2. Internes Incident-Ticket im lokalen Ticketsystem anlegen bzw. sicherstellen und Befunde dokumentieren.
3. Erst dann im TI-ITSM melden; das interne Ticket in der Beschreibung und der lokalen Referenz nennen.

### V-ID

Bevor vertrauliche Incident-Details mit gematik-Vertretern besprochen werden, ist die Identität des
Gegenübers per **V-ID-Verfahren** zu prüfen (interne Anleitung: siehe `config.local.md`).

## 2. Rollen

| Rolle | Aufgabe |
|---|---|
| Störungsmelder | erstellt und weist den Incident zu; verifiziert nach der Bearbeitung die Lösung |
| Störungsverursacher | pflegt alle Incident-Informationen, untersucht, identifiziert, setzt um und dokumentiert die Lösung |
| gematik | hat jederzeit Einblick und verantwortet die finale Validierung |

## 3. Checkliste: Pflichtangaben

Anlegen: „Alle" → Filter `Incident` → „Neu erstellen". Zuerst die eigene Zuweisungsgruppe als Basis
wählen (die eigenen Gruppen stehen in `config.local.md`).

| Formularfeld | API-Feld | Hinweis |
|---|---|---|
| Melder | `caller_id` | aus dem Login vorbelegt (per API schreibgeschützt) |
| Meldergruppe | `u_caller_group` | Pflicht; aus dem Melder abgeleitet |
| **Gestörte Produktinstanz** | `u_affected_ci` | Pflicht von Beginn an; steuert Zuweisungsgruppe und Produkttyp |
| Produkttyp | `business_service` | angeben, wenn bekannt |
| Verursachende Produktinstanz | `cmdb_ci` | spätestens für „Gelöst" Pflicht; sobald bekannt eintragen. Ist ihr eine Supportgruppe hinterlegt, bestimmt **sie** die Zuweisungsgruppe |
| Zuweisungsgruppe | `assignment_group` | Pflicht; wird automatisch gefüllt – prüfen |
| Betriebsumgebung | `u_environment` | Pflicht; PU = Produktiv-, RU = Referenzumgebung (erlaubte Werte per `describe_table` abfragen) |
| **Störungsbeginn** | `work_start` | Pflicht vor dem ersten Speichern (UTC schreiben) |
| Störungsende | `work_end` | vor „Gelöst" Pflicht |
| Ausfalltyp | `u_outage_type` | Pflicht: `No failure` (Kein Ausfall), `complete` (vollständig = 100 % nicht verfügbar), `partial` (teilweise = eingeschränkt). Dazu ggf. `u_outage_start_date`/`u_outage_end_date` |
| Auswirkung | `impact` | Pflicht; 1-Hoch, 2-Mittel, 3-Niedrig – Kriterien siehe unten |
| Dringlichkeit | `urgency` | Pflicht; 1-Hoch, 2-Mittel, 3-Niedrig – Kriterien siehe unten |
| Kategorie / Unterkategorie | `category` / `subcategory` | erst Kategorie, die Unterkategorie-Liste passt sich an |
| Kurzbeschreibung | `short_description` | Pflicht; knapp und aussagekräftig |
| Beschreibung | `description` | Pflicht; Kontext, beobachtete Symptome, betroffene Services/Komponenten, Nutzer, bereits ergriffene Maßnahmen, internes Ticket |
| Auswirkung für Nutzende | `u_impact_in_the_field` | Begründung der gewählten Auswirkung: Welche LEI-Funktionen sind betroffen, wie viele Mandanten/Versicherte? |
| Sicherheitsrelevant | `u_sicherheitsrelevant` | **muss** gesetzt werden, wenn Vertraulichkeit oder Integrität eines schutzbedürftigen Informationsobjekts gefährdet ist (GS-A_5449); erzeugt bei der gematik die Aufgabe „Sicherheitsvorfall" |
| Datenschutzrelevant | `u_datenschutzrelevant` | **muss** gesetzt werden, wenn personenbezogene Daten (Art. 4 Nr. 1 DSGVO) betroffen sind (GS-A_5450); erzeugt die Aufgabe „Datenschutzvorfall" |
| Lokale Referenz | `u_local_reference_caller` (Erfasser) / `u_local_reference_causer` (Verursacher) | internes Ticket |
| Beobachtergruppen | `u_watch_groups` | Leserecht für weitere Gruppen; gilt nur für dieses Ticket, nicht für Aufgaben oder Parent-/Child-Tickets |

Mindestinhalt bei der Übergabe an die gematik: betroffener TI-Service bzw. Komponente, Beschreibung des
Problems, Zeitpunkt der Erkennung, aktuelle Auswirkung, bereits durchgeführte Maßnahmen, aktueller
Betriebsstatus.

### Dringlichkeit und Auswirkung festlegen (GS-A_3884)

Die Kriterien je Stufe sind ODER-verknüpfte, nicht abschließende Beispiele.

| Stufe | Dringlichkeit | Auswirkung |
|---|---|---|
| Hoch | Leistungen stehen nicht oder nur unzumutbar eingeschränkt zur Verfügung · die Sicherheit der TI ist nicht mehr gewährleistet · keine unmittelbare Umgehungslösung | Ausfall gemäß gemSpec_Perf Kap. 2.3 · der Schaden weitet sich ohne sofortige Lösung schnell aus · Verletzung gesetzlicher Vorschriften (z. B. Datenschutz, Informationssicherheit) · hohe öffentliche Wahrnehmung, erheblicher Imageverlust der TI |
| Mittel | Leistungen erheblich eingeschränkt, Nutzung aber möglich · Ausweitung ohne Gegenmaßnahmen absehbar | Service nur mit sehr starken Einschränkungen nutzbar · Verletzung gesetzlicher Vorschriften möglich |
| Niedrig | leichte Einschränkungen · der Schaden nimmt mit der Zeit nicht oder kaum zu | Service mit Einschränkungen nutzbar · keine Verletzung gesetzlicher Vorschriften |

Potenzielle **TI-Notfälle** werden als Incident der Priorität 1 mit Kennzeichnung „TI-Notfall" gemeldet
(GS-A_4125); danach greift das Notfallmanagement (gemRL_Betr_TI Kap. 12).

### Priorität und Service Level

Die Priorität (`priority`, schreibgeschützt) ergibt sich aus Auswirkung × Dringlichkeit und bestimmt das SLA
(Reaktionszeit / Lösungszeit in Stunden):

| | Auswirkung 1-Hoch | Auswirkung 2-Mittel | Auswirkung 3-Niedrig |
|---|---|---|---|
| **Dringlichkeit 1-Hoch** | 1-Kritisch · 1 h / 2 h | 2-Hoch · 1 h / 4 h | 3-Mittel · 2 h / 8 h |
| **Dringlichkeit 2-Mittel** | 2-Hoch · 1 h / 4 h | 3-Mittel · 2 h / 8 h | 4-Niedrig · 2 h / 40 h |
| **Dringlichkeit 3-Niedrig** | 3-Mittel · 2 h / 8 h | 4-Niedrig · 2 h / 40 h | 4-Niedrig · 2 h / 40 h |

Servicezeiten und Erfüllungsquoten siehe `betriebskonzept.md`. Auswirkung und Dringlichkeit sorgfältig
wählen und begründen – die Service Level hängen daran.

## 4. Lebenszyklus

| Status (`state`) | Bedeutung | Zu tun |
|---|---|---|
| Neu (`1`) | Anfangszustand | Pflichtfelder füllen, speichern (Registerkarten „Notizen", „Zugehörige Datensätze" erscheinen erst nach dem ersten Speichern) |
| In Bearbeitung (`2`) | alle Pflichtfelder gefüllt, Status manuell gesetzt | **Übergabepunkt an die gematik:** ab hier hat sie vollen Lesezugriff und die koordinierte Bearbeitung beginnt. Analysieren, Arbeitsnotizen pflegen, verursachende Produktinstanz setzen, ggf. Problem zuordnen |
| Gelöst (`6`) | Service wiederhergestellt, Bestätigung der Meldergruppe steht aus | Störungsende, verursachende Produktinstanz, Lösungsdetails |
| Abgeschlossen (`7`) | endgültig; kein Wiederöffnen, kein Bearbeiten | gematik validiert und schließt |
| Storniert (`8`) | irrtümlich oder Duplikat | Grund dokumentieren; möglich, solange der Incident nicht geschlossen ist |

Vor der Übergabe muss der Incident **vollständig dokumentiert und auf „In Bearbeitung" gesetzt** sein.

Pflichten des Empfängers (gemRL_Betr_TI 3.2.2–3.2.4): jeden zugewiesenen Incident auf eigene
Serviceverantwortung prüfen und bei Verantwortung annehmen; eine **Ablehnung** – auch einer Anfrage zur
Lösungsunterstützung – braucht eine qualifizierte, nachvollziehbare Begründung (GS-A_3905, GS-A_5587).
Nach Annahme unverzüglich bearbeiten und innerhalb der Lösungszeit beheben (GS-A_3907); Lösung und
Aktivitäten nachvollziehbar im Ticket dokumentieren. Bei Streit über Verantwortung oder Unterstützung:
hierarchische Eskalation an den GTI (GS-A_3920-01). Bei Priorität 1 oder 2 kann der GTI eine Taskforce
einberufen; die Teilnahme ist Pflicht (GS-A_3922).

### Notizen

- **Arbeitsnotizen** (`work_notes`): technische Fortschrittsdokumentation für die Bearbeiter; jeder mit
  Leserecht am Incident kann sie lesen.
- **Zusätzliche Kommentare (sichtbar für Kunden/Melder)** (`comments`): Aktualisierungen, die im
  Aktivitätsprotokoll für alle Beteiligten einschließlich der gematik erscheinen sollen.
- Auf Rückfragen der gematik bzw. der ZIS reagieren und Statusupdates über die Notizen liefern.

### Lösen

1. `work_end` (Störungsende) und `cmdb_ci` (verursachende Produktinstanz) füllen.
2. Status „Gelöst" (Button „Lösen" oder Statusfeld).
3. Registerkarte „Lösungsdetails": **Abschlusscode** (`close_code`) und **Wiederherstellungsaktion/Lösung**
   (`close_notes`, klar beschreiben, was getan wurde). „Gelöst von"/„Gelöst" füllt das System.

   Abschlusscodes: `Solution provided` (Bereitgestellte Lösung), `Resolved by workaround`,
   `Resolved by change`, `Resolved by problem`, `Resolved by caller`, `Known Error`,
   `No solution possible`, `Duplicate`.

### Verifikation

Weicht die Zuweisungsgruppe von der Meldergruppe ab (abweichende verursachende Produktinstanz), entsteht
automatisch die Incident-Aufgabe **„Verifikation der Incident Lösung"** für die Meldergruppe:
„Zugehörige Listen" → „Incident-Aufgaben" → Aufgabe öffnen → Status „Geschlossen", Abschlusscode
„Erfolgreich" (wenn verifiziert), optional Arbeitsnotiz. Erst danach kann der Incident geschlossen werden.
Die Verifikationsfrist ist ein gemessener Service Level (siehe `betriebskonzept.md`). Der Melder **muss**
die Lösung innerhalb der Frist prüfen und das Ergebnis im TI-ITSM mitteilen (GS-A_5400). Lehnt er die
Lösung ab, wird der bestehende Incident weiterbearbeitet und die Lösungszeit läuft weiter (GS-A_5250).
Kommt bis zum Fristablauf keine Rückmeldung, kann geschlossen werden (GS-A_3888).

## 5. Verknüpfungen

- **Problem/Change aus dem Incident:** Kontextmenü (≡) → „Problem erstellen" bzw. „Normal / Standard /
  Emergency Change erstellen". Die Verknüpfung steht danach unter „Zugehörige Datensätze"
  (`problem_id`, `rfc`; ein Incident durch einen Change: `caused_by`).
- **Parent/Child-Incidents:** Kontextmenü → „Untergeordneten Incident erstellen" oder Registerkarte
  „Untergeordnete Incidents" → „Bearbeiten"/„Neu" (`parent_incident`). Notizen und Status des Parents
  werden auf die Children übertragen; wird der Parent gelöst, werden die Children gelöst. **Geschlossen**
  wird ein Child nicht automatisch – das macht die Meldergruppe oder die Auto-Closure.
- **Kopieren:** Kontextmenü → „Incident kopieren", wenn ein neuer Vorfall dieselben Symptome zeigt.
- **RCA:** Bei Incidents der Priorität **1 oder 2** ist die RCA **unaufgefordert** fristgerecht an den GTI
  zu liefern (A_24983), bei Priorität 3 oder 4 auf Anfrage (A_24984); der GTI kann vorab einen Draft
  verlangen und Nachlieferungen anfordern (A_18406). Formular und Ablage siehe `problem.md`.

## 6. Organisationseigene Besonderheiten

- Benachrichtigungen verschickt nur die Produktivinstanz des TI-ITSM, nicht RU.
- Wie Benachrichtigungen des TI-ITSM intern weiterlaufen (Alarmierung, Rufbereitschaft, Ticket-Verknüpfung),
  steht in `config.local.md`.
- Referenzen: gematik „On Demand Dokumentation Incident Management" und Taschenkarte „TI Incident- und
  Notfallmanagement" in der Wissensdatenbank-TI.

## 7. Benachrichtigungen

Zuweisung eines Incidents → Zuweisungsgruppe · Erstellung im Namen eines Melders → Melder ·
Lösung/Abschluss → Melder · neuer Kommentar → zugewiesene Person bzw. Zuweisungsgruppe ·
Zuweisung einer Incident-Aufgabe → zugewiesene Person bzw. Gruppe der Aufgabe.
