# gemKPT_Betr – was für die Arbeit im TI-ITSM zählt

Quelle: „Betriebskonzept Online-Produktivbetrieb" (gemKPT_Betr), Version 3.69.0, Stand 01.10.2026,
https://gemspec.gematik.de/docs/gemKPT/gemKPT_Betr/latest/. Das Betriebskonzept beschreibt Rollen,
Mitwirkung und Service Level; die Prozessdetails (welche Angaben ein Change oder Incident braucht) stehen
in der Richtlinie **gemRL_Betr_TI** und den ITSM-Leitfäden, auf die es verweist. Bei einer neuen Version
die Zahlen hier gegen das Original prüfen – die Service-Level-Tabellen sind dort als Bild eingebettet.

## 1. Rollen

- **Gesamtverantwortlicher TI (GTI)** – die gematik in ihrer Governance- und Integrationsrolle; ist
  TI-ITSM-Teilnehmer vor allem in Prozessen mit Steuerungs- und Entscheidungsfunktion (Service Level
  Management, Changefreigaben, Major-Incident-/Notfallmanagement). Betriebliche Akteure u. a. Service
  Delivery Manager (SDM), Service Executive Manager (erste Eskalationsinstanz), Prozessmanager je
  Prozess, Transition Manager (TRM).
- **TI-ITSM-Teilnehmer** – zugelassene und beauftragte Anbieter, Hersteller mit Mitwirkung und der GTI.
  Dienstleister vor Ort, Nutzer und Drittanbieter sind keine TI-ITSM-Teilnehmer.
- Kooperiert ein Hersteller mit einem Anbieter, vertritt der Anbieter ihn in den TI-ITSM-Prozessen
  (z. B. Change- und Configuration-Management); die Produktverantwortung bleibt beim Hersteller.

## 2. Mitwirkung (Kap. 3.5.3)

Anbieter haben das Standardprofil **PP-A-1**: volle Mitwirkung in INC, PRO, CHG, Configuration
Management, Notfallmanagement, Request Fulfillment, Service Level Management, Servicekatalog-Management,
Performance (Availability, Capacity), CSI und Knowledge Management – in TU, RU und PU.

| Prozess | Als Auslöser | Als Empfänger |
|---|---|---|
| Incident (INC) | erstellt Incidents | bekommt Incidents zugewiesen und bearbeitet sie |
| Problem (PRO) | erstellt Problems | bekommt Problems zugewiesen und bearbeitet sie |
| Change (CHG) | nimmt in allen Aktivitäten teil | |
| Configuration (CM) | sendet Reports über die Konfiguration der verwendeten Produkte | setzt Konfigurationsvorgaben um, z. B. im Zuge eines Changes |
| Notfall (NM) | arbeitet im Notfall zu und unterstützt | stellt einen Notfall-Ansprechpartner bereit |
| Request Fulfillment (RF) | ruft Services bei anderen Providern ab | stellt Services aus dem Business-Servicekatalog zum Abruf bereit |
| Service Level (SLM) | bringt Änderungen ein | nimmt an Service-Reviews teil |
| Servicekatalog (SKM) | schlägt Änderungen an Katalogen anderer vor | führt den eigenen Business-Servicekatalog |
| Knowledge (KM) | kann Artikel einstellen | kann Artikel beziehen |

## 3. Allgemeine Anforderungen (Kap. 4.2)

| Afo | Inhalt |
|---|---|
| TIP1-A_6367-02 | Alle angebotenen TI-Services und -qualitäten in einem Business-Servicekatalog dokumentieren und der gematik vorlegen |
| TIP1-A_6388-02 | Für die verantworteten Servicekomponenten ein lokales ITSM etablieren |
| TIP1-A_6390-02 | Die in gemRL_Betr_TI geforderten Anbieter-Schnittstellen bereitstellen und den Mitwirkungspflichten nachkommen |
| TIP1-A_6377-02 / TIP1-A_6415-02 | Leistungen von Herstellern und Drittanbietern koordinieren; die Serviceverantwortung bleibt auch bei Delegation beim Anbieter |
| **A_24981** | Spätestens **10 Minuten** nach ausdrücklicher Aufforderung des GTI eine erste Einschätzung abgeben, ob der eigene Service beeinträchtigt ist |
| TIP1-A_6371-02 | Einen SPOC benennen, über den der 2nd-Level-Support für andere Anbieter erreichbar ist |

## 4. Organisatorische Service Level (Kap. 5.2)

Begriffe – alle Zeiten misst das TI-ITSM-System:

- **Reaktionszeit:** vom Eingang der Meldung im TI-ITSM bis zur dort dokumentierten Rückmeldung
  (Annahme oder Ablehnung der Aufgabe).
- **Lösungszeit:** von der dokumentierten Annahme der Lösungsbereitschaft bis zum Setzen des
  entsprechenden Status. Als „Pending" gekennzeichnete Zeiträume zählen nicht.
- **Verifikationsfrist:** von der dokumentierten Bereitstellung der Lösung bis zur Schließung des Vorgangs
  oder Ablehnung der Lösung. Im Incident schließt der einstellende Teilnehmer, im Problem der Lösende
  nach Bestätigung.
- **Hauptzeit (H):** Mo–Fr 09:00–17:00 Uhr, außer an bundeseinheitlichen Feiertagen. **Nebenzeit (N):**
  alle anderen Zeiten. Ist ein Service Level nur der Hauptzeit zugeordnet, ruht die Bearbeitung in der
  Nebenzeit und wird nur in der Hauptzeit gemessen.

### Variante „Haupt- und Nebenzeit" – TIP1-A_7265-05

Gilt u. a. für: Anbieter eHealth-CardLink, TI-Messenger Pro, TI-Messenger ePA Fachdienst, ePA-Aktensystem,
E-Rezept Fachdienst, Fachdienst KIM, Fachdienst VSDM 2.0, Federation Master, Identity Provider-Dienst,
Sektoraler IDP Kostenträger, Signaturdienst, SMC-B/HSM-B, TI-Flow-Fachdienst, TI-Gateway,
VPN-Zugangsdienst, ZPD.

| Prozess | Prio | Reaktion (h) | Lösung (h) | Servicezeit PU | Servicezeit TU/RU | Erfüllungsquote |
|---|---|---|---|---|---|---|
| INC | 1 | 1 | 2 | H+N | H | 95 % |
| INC | 2 | 1 | 4 | H+N | H | 95 % |
| INC | 3 | 2 | 8 | H | H | 95 % |
| INC | 4 | 2 | 40 | H | H | 95 % |
| PRO | 1 | 4* | 176 | H | H | 95 % |
| PRO | 2 | 4* | 232 | H | H | 95 % |
| PRO | 3 | 4* | 400 | H | H | 95 % |
| PRO | 4 | 4* | 560 | H | H | 95 % |
| CHG | alle | 40 | – | H | H | 100 % |
| REP (Reporting) | alle | – | 40 | H | H | 100 % |
| SLM | alle | – | 104 | H | H | 100 % |
| RF | alle | 8 | ** | H | H | 90 % |
| RCA (Draft) | alle | – | 120 (24) | H+N | H+N | 100 % |
| Verifikationsfrist INC, PRO, CHG, RF** | | | 168 | H+N | H+N | 100 % |

\* gilt für Incident/Problem-Verantwortlichen und -Unterstützer · \*\* abhängig vom konkreten Service im
Business-Servicekatalog · Der Klammerwert bei RCA steht so in der Tabelle der Spezifikation; seine
Bedeutung dort nachlesen, nicht interpretieren.

### Variante „nur Hauptzeit" – A_13573-03

Gilt u. a. für: Anbieter TSP CVC eGK, CVC-Root-CA, KTR-AdV, Anschlusspunkt SGW/SZZP, Highspeed
Konnektor, Basis-Consumer, KTR-Consumer, HBA, X.509 TSP eGK, Hersteller Versicherten-Frontend.
Gleiche Zeiten für INC, PRO, CHG, REP, SLM, RF wie oben, aber durchgehend Servicezeit **H**;
RCA (Draft) 40 (8) h in H; Verifikationsfrist 48 h in H. Fachdienst VSDM: zusätzlich samstags
09:00–14:00 Uhr (A_23507).

### Weitere organisatorische Service Level

Für Anbieter TI-Messenger, Identity Provider-Dienst, Federation Master, Sektoraler IDP Kostenträger,
Fachdienst VSDM 2.0, PoPP-Service und TI-Flow-Fachdienst:

- **A_23664:** Wer einen Change umsetzt, darf innerhalb von 24 Stunden – gemessen vom Ende des
  definierten Wartungsfensters bis zum Beginn des Incidents – keinen Incident der Priorität 1 zum
  verantworteten CI auslösen. Ein solcher Incident wird dem Change als Ursache zugeordnet und verletzt
  den Service Level.
- **A_23665-01:** Alle Handlungen zur Aufrechterhaltung der technischen Kommunikationsbeziehungen so
  rechtzeitig und fehlerfrei durchführen, dass daraus kein Incident (Prio 1–4) entsteht – z. B.
  fristgerechte Erneuerung von Zertifikaten.

## 5. Reporting (Kap. 4.3)

- Performancedaten gemäß gemSpec_Perf müssen dem GTI bis zum **5. Arbeitstag** des Folgemonats vorliegen
  (A_26816; abweichende Lieferintervalle der jeweiligen Datenlieferung gelten vorrangig).
- Der GTI erzeugt die Service-Level-Reports in der Regel bis zum 10. Arbeitstag.
- Die Teilnehmer kommentieren und finalisieren die Reports bis zum **13. Arbeitstag** (104 Stunden zur
  Hauptzeit), damit das monatliche Service-Level-Review stattfinden kann.

## 6. Konfigurationen von Produktinstanzen (Kap. 6.2)

| Afo | Inhalt |
|---|---|
| A_20218-01 | Konfigurationsdaten über eine eindeutige Versionsbezeichnung referenzieren, sodass jederzeit detaillierte Auskunft möglich ist |
| A_20219-01 | Bei Veränderungen nachvollziehbar inklusive Historie versionieren |
| A_20220 | Auf Anforderung der gematik bestimmte Werte in die Konfiguration aufnehmen |
| A_20221-01 | Bei einem Change die Konfigurationen der zu ändernden Produktinstanzen versionieren und **rückspielbar** ablegen; dem GTI auf Anfrage Auskunft geben |

Die gematik-Vorlage „Konfigurationspaket einer Produktinstanz" (xlsx) erfasst dazu je Produktinstanz:
Anbieter, Produkttyp und -version, Produktinstanz und Produktversion, Umgebung, Version der
Konfiguration sowie je Komponente Software, Konfigurationsparameter, Wert, Version, Patchdatum,
nächstes geplantes Patchdatum und Zweck.
