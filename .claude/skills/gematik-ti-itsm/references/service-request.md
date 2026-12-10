# Servicekatalog und Request Management im TI-ITSM (ZIS 2.0)

Quelle: On-Demand-Dokumentation „Servicekatalog & Request Management" der gematik (Foliensatz ohne
Textebene, visuell transkribiert – Feldnamen aus Screenshots können im Detail abweichen), gemKPT_Betr
3.69.0, gemRL_Betr_TI 2.23.0 (Kap. 5). ServiceNow-Standardtabellen: `sc_request` (REQ), `sc_req_item` (RITM), `sc_task` (SCTASK),
`sysapproval_approver` (Genehmigungen) – Feldnamen vor der Nutzung per `describe_table` prüfen.

## 1. Wofür

Ein Request ist die Anforderung eines Standardservices, einer Information oder Ressource – nicht
dringlich und keine Störung. Typische Anlässe für einen Anbieter: Registrierungen und Änderungen im
PKI-/PMS-Umfeld, Pflege von Produktinstanzen, Test- und Prüfkarten, Zugänge (z. B. SZZP-light),
Aufnahme neuer Katalogartikel. Eine fehlerhaft oder unvollständig umgesetzte Anforderung wird **in der
Anforderung** beanstandet (Kommentar), nicht als Incident gemeldet.

Normativ (gemRL_Betr_TI Kap. 5): Service Requests sind über den im TI-ITSM veröffentlichten
Business-Servicekatalog zu erfassen, mit **allen** in der Servicebeschreibung geforderten Informationen
(GS-A_5590); der Serviceverantwortliche prüft auf Vollständigkeit und Plausibilität. Der Besteller
verifiziert den gelieferten Service nach den Angaben im Katalog und dokumentiert das Ergebnis im TI-ITSM
(GS-A_5591). Bei negativer Verifikation wird **kein neuer Request** gestellt, sondern der bestehende
weiterbearbeitet (GS-A_5592); ohne Rückmeldung bis zum Ablauf der Verifikationsfrist darf geschlossen
werden (GS-A_5593). Auch Hinweise und Reklamationen zu TI-Services laufen als Service Request an den GTI.
Für die Anbindung an RU/TU ist ein Service Request erforderlich (GS-A_3984).

## 2. Objekte

| Objekt | Bedeutung |
|---|---|
| Servicekatalog / Katalogartikel | Verzeichnis der bestellbaren Services; ein Artikel ist ein konkretes Angebot (Kennung `SR_…`) |
| Anforderung (REQ) | die Bestellung; sammelt 1–n angeforderte Elemente. Auf dieser Ebene laufen bei der gematik **keine** Freigabe- oder Umsetzungsprozesse |
| Angefordertes Element (RITM) | ein bestellter Artikel mit allen Angaben (Variablen); hier läuft die **Genehmigung** |
| Katalogaufgabe (SCTASK) | Arbeitsaufgabe der Umsetzungsgruppe; hier wird die **Umsetzung** dokumentiert. Nur für Mitglieder der Umsetzungsgruppe sichtbar |

Rollen: **Besteller** (beschreibt den Bedarf genau über den passenden Artikel), **Freigabegruppe**
(genehmigt oder lehnt ab), **Umsetzungsgruppe** (liefert termin- und qualitätsgerecht). TI-Teilnehmer sind
typischerweise Besteller, nicht Mitglied einer Umsetzungsgruppe.

## 3. Bestellen (Frontend / Serviceportal „ZIS")

Bestellt wird im Portal, nicht über die Table API – die Angaben eines Artikels sind Katalogvariablen, und
die Bestellung startet Genehmigungs- und Umsetzungsflows.

1. Startseite → Kachel „Service Katalog" (oder Burger-Menü) → „Alle Kataloge" → Katalog wählen.
   Kataloge: „gematik-TI ITSM SK" (Kategorien u. a. Katalog Management, Produktinstanz, Registrierung
   PMS/PKI), „TI-ITSM Anbieter", „TI-ITSM Hersteller", „Test- und Prüfkarten", „Anbieter AZPD".
   Jeder Teilnehmer sieht nur Kataloge und Artikel, für die er berechtigt ist.
2. Artikel öffnen und **alle Felder** füllen; Pflichtfelder tragen ein `*`, die Feldauswahl passt sich
   teils dynamisch an. Typisch: „Anforderung für", „Betriebsumgebung", „Organisation" plus
   artikelspezifische Angaben. Anhänge über die Büroklammer.
3. Menge wählen; mehrere Artikel über „In den Einkaufswagen" bündeln (je Katalog ggf. deaktiviert).
4. „Jetzt bestellen". Die Übersicht zeigt die Anforderungsnummer (`REQ…`) – in das interne Ticket übernehmen.

Die REQ-Phase lautet sofort „Anforderung genehmigt", weil Genehmigungen auf RITM-Ebene laufen. Den
echten Stand zeigt die Phase des RITM (in der Übersicht über das Dropdown-Symbol aufklappen).

## 4. Status und Ablauf

| Schritt | REQ-Status | RITM-Status | RITM-Phase |
|---|---|---|---|
| Genehmigung (falls für den Artikel hinterlegt) | Genehmigt | Offen | In Genehmigung |
| Umsetzung | Genehmigt | In Arbeit | In Bearbeitung |
| Wartet auf Rückmeldung | Genehmigt | Ausstehend | In Bearbeitung |
| Erfolgreich beendet | Abgeschlossen | Abgeschlossen | Abgeschlossen |
| Abgelehnt oder nicht erfolgreich | Unvollständig geschlossen | Unvollständig geschlossen | – |

SCTASK-Status: Ausstehend, Offen, In Arbeit, Abgeschlossen, Unvollständig geschlossen.

- Hat der Artikel nur einen Umsetzungsprozess, startet dieser direkt nach der Bestellung; sonst nach der
  Genehmigung des RITM.
- **Ablehnung:** Die Freigabegruppe muss die Ablehnung kommentieren; REQ und RITM schließen mit
  „Unvollständig geschlossen".
- **Rückfragen:** Setzt die Umsetzungsgruppe einen SCTASK auf „Ausstehend", muss sie einen für den
  Besteller sichtbaren Kommentar schreiben; das RITM wird ebenfalls „Ausstehend" und der Besteller wird
  benachrichtigt. Die Antwort gehört als Kommentar in die Anforderung – solange sie fehlt, ruht die
  Bearbeitung.
- **Abschluss:** Sind alle Katalogaufgaben „Abgeschlossen", schließen RITM und REQ automatisch. Schließt
  eine Aufgabe „Unvollständig geschlossen" (mit Pflichtkommentar), entstehen keine Folgeaufgaben und RITM
  und REQ schließen ebenfalls unvollständig.

## 5. Verfolgen und kommunizieren

- **Frontend:** Burger-Menü bzw. „Meine aktiven Elemente" → „Meine Anfragen" → Ansicht „Offene" oder
  „Geschlossene Anforderungen". Auf der Produktivinstanz erscheinen dort die eigenen Anforderungen und
  die der eigenen Meldergruppe. In der Anfrage unter „Aktivität" Nachrichten veröffentlichen, Anhänge
  ergänzen und den Verlauf einschließlich Freigaben lesen.
- **Backend:** Navigator „Anforderung" → „Self-Service > Meine Anforderungen" (eigene) oder
  „Servicekatalog > Offene Bestellungen > Anforderungen" (alle les-/schreibbaren). Die REQ-Form ist nur
  für die Meldergruppe lesbar; relevante Arbeit findet auf RITM- und SCTASK-Ebene statt. Als Besteller
  reicht die Frontend-Übersicht.
- **Beobachtergruppen** am RITM geben anderen Teilnehmergruppen Leserecht auf das RITM **und** seine
  Katalogaufgaben sowie die Kommentarfunktionen; Zuweisungsgruppen von Katalogaufgaben werden
  automatisch aufgenommen. Entfernen der Gruppe entzieht das Recht.
- „Zusätzliche Kommentare (sichtbar für Kunden)" sind für die Abstimmung mit dem Besteller gedacht;
  Arbeitsnotizen sieht der Besteller nur, wenn er das RITM lesen darf.
- Lesen per MCP: `search_records` auf `sc_req_item` (z. B. nach Nummer `RITM…` oder
  `request.number=REQ…`) liefert Status (`state`), Phase (`stage`) und Zuweisungsgruppe, soweit die ACLs
  es erlauben.

## 6. Genehmigen (nur für Mitglieder einer Freigabegruppe)

Backend: Navigator „Genehmigung" → „Service Desk > Meine Genehmigungen", oder im RITM unter
„Genehmiger"/„Gruppengenehmigungen" auf „Angefordert" klicken → „Genehmigen" oder „Ablehnen"
(Ablehnung nur mit Kommentar). Frontend: „Meine Aufgaben" → „Open" → „Approve" / „Reject".
Genehmigungen sind Entscheidungen des Nutzers – nie selbstständig erteilen.

## 7. Service Level und Benachrichtigungen

Service Level Request Fulfillment (gemKPT_Betr): Reaktionszeit 8 h zur Hauptzeit, Lösungszeit abhängig
vom konkreten Service im Business-Servicekatalog, Erfüllungsquote 90 %.

Benachrichtigungen (nur Produktivinstanz): neue Anforderung, Abschluss, Genehmigung/Ablehnung →
„Angefordert für", „Geöffnet von", Erstellergruppe · Statuswechsel auf „Ausstehend" und neuer
kundensichtbarer Kommentar → „Geöffnet von", Erstellergruppe · neue Arbeitsnotiz → alle Gruppen der
Beobachtungsliste · neue Genehmigungsanfrage → Genehmigungsgruppe · neue Katalogaufgabe bzw. Kommentar
dazu → Zuweisungsgruppe der Aufgabe.
