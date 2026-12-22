# Blindtest im Produktlabor: Feldstart & Datenübergabe
**INTERN · Vertraulich · Keine Rezepturen, Namen oder Schlüssel weitergeben**

Für zwei Hafer-Riegelprototypen und eine Referenz. Dieses Blatt ergänzt den freigegebenen Testplan; Feldnamen, Antwortskalen und Entscheidungsschwellen kommen verbindlich aus dessen Version und der Importvorlage.

## Vor dem ersten Termin: 10 Minuten Trockenlauf

- **Testleitung:** Planversion einfrieren. Die Testleitung nutzt die neutralen, dreistelligen Probencodes aus der Vorbereitung und hält deren Zuordnung zu den Produktrollen getrennt und zugriffsbeschränkt. Nur freigegebene Proben einsetzen. Zutaten-/Allergeninformationen und Teilnahmevoraussetzungen vor der Probe nach internem Verfahren prüfen; wenn sich Eignung nicht ohne nötige Offenlegung klären lässt, nicht servieren.
- **Ausgabe:** Portion, Behälter, Temperatur und Ablauf gleich halten. Pro Person die vorgesehene Reihenfolge prüfen und erfassen. Nicht verraten, welche Probe Referenz ist, keine Produktversprechen und keine Reaktion auf Bewertungen. Wasser und kurze Pause entsprechend Testplan. Unbewertet bedeutet unbewertet.
- **Ansage an Teilnehmende:** „Sie testen drei codierte Hafer-Riegelproben. Bitte probieren Sie sie in der vorgesehenen Reihenfolge und bewerten Sie jede Probe für sich, bevor Sie weitergehen. Es gibt keine richtigen oder falschen Antworten. Bitte sprechen Sie erst nach Abschluss der Verkostung mit anderen über die Proben. Wenn Sie eine Probe nicht bewerten können oder möchten, lassen Sie das Feld leer. Sie können jederzeit aufhören.“
- **Trockenlauf:** Eine Testperson erfasst eine vollständig ausgefüllte Zeile, eine fehlende Antwort und eine ID mit Nullen (z. B. P037). Import und Fehlerhinweise prüfen. Trockenlaufdaten anschließend getrennt verwerfen; nie zusammen mit Echtfällen auswerten.

## Excel/CSV: die vier häufigsten Fehler

| Fehlerbild | Was die Testleitung tut |
| --- | --- |
| Excel zeigt alle Daten in einer Spalte. | Nicht durch Doppelklick öffnen. **Daten → Aus Text/CSV** nutzen; UTF-8 und das tatsächliche Trennzeichen in der Vorschau prüfen. Deutsche Excel-Exporte verwenden oft Semikolon. Für den Import exakt das vom Auswertungstool unterstützte Format verwenden. System-Trennzeichen nicht umstellen. |
| Aus einer textlichen ID wird eine Zahl oder ein Text wird zum Datum. | IDs und Probencodes **vor dem Laden als Text** definieren. Falsch konvertierte Werte gegen den Erhebungsbogen abgleichen, nicht raten oder Nullen blind ergänzen. |
| Leere Zelle, Strich oder „keine Angabe“. | Fehlende Bewertungen leer lassen, nicht mit 0, Mittelwert, „keiner“ oder einem Strich auffüllen. Die zulässigen Kategorien exakt aus der Vorlage übernehmen. |
| Doppelzeilen oder Werte wie `=...`, `+...`, `-...`, `@...` in Freitext. | Dieselbe Person/Probe nicht doppelt zählen. Kollision mit Originalbogen und Rücksprache klären, weder überschreiben noch „erste gewinnt“ annehmen. Freitext aus externen Quellen als Text behandeln; keine Formeln ausführen bzw. keine Kommentare in Auswertungs-CSV übernehmen, wenn diese dafür kein Feld hat. |

**Vor Abgabe:** Header, Zeilenzahl und mindestens drei Codes gegen Druckbogen/Export abgleichen. Nur pseudonyme IDs verwenden. Keine Zuordnung Code→Rezeptur im Antwortbogen oder in derselben Datei. Original der Erfassung intern schreibgeschützt sichern; Korrekturen und Ausschlüsse mit Grund dokumentieren.

## Entscheidung: typische Grenzfälle

- **Kein vollständiger Vergleich:** nicht auswählen; fehlende Bewertungen oder unklare Zuordnung vor Entblindung klären.
- **Grenzfall unter Mindestabstand oder widersprüchliche Ergebnisse:** kein Gewinner nur wegen höherem Mittelwert. Unsicherheit und Folgetest dokumentieren.
- **Vorsprung nach vorab festgelegten Regeln, keine Schutzkriterien verletzt:** Kandidat für den nächsten Testschritt, keine Markteinführungsfreigabe. Probenschlüssel erst öffnen, wenn Antwortdatei, Ausschlüsse und organisatorische Abweichungen eingefroren sind. Danach gemäß festgelegtem Plan auswerten.
- **Neue Verbrauchergruppe oder Rezeptur:** Ergebnisse auf genau diesen Test begrenzen; ungeplante Gruppenanalysen nur als Hinweise behandeln.

## Passend zu Market Swarm `sensory-v1`

1. **Druck:** Ein Probenbogen je Probe, drei je Teilnahme. Die Testleitung trägt auf jedem Blatt dieselbe Teilnahme-ID, jedoch die tatsächliche Position und den tatsächlich servierten Code ein. Nicht beabsichtigte und tatsächliche Ausgabe unterscheiden; nichts nachträglich passend machen.
2. **Übertrag:** Die beim Vorbereiten erzeugte `responses.csv` verwenden. Pro Teilnahme **eine Zeile**, nicht eine Zeile je Blatt. Positionen 1–3 paarweise übertragen: `served_1` gehört zu `score_1` usw. Die Bewertungszellen enthalten nur ganze Zahlen 1–9 oder bleiben leer. `receipt` und `participant_id` nicht ändern. Die Quittung vor Beginn zusätzlich separat sichern. Es gibt kein Freitextfeld. Falls separat vorgesehen, erst nach der Hauptbewertung freiwillig und neutral Diagnostik erheben (z. B. „Was ist Ihnen aufgefallen?“). Das wird nicht bewertet und nicht importiert.
3. **Status:** `tasted` benötigt alle drei tatsächlich servierten, unterschiedlichen Codes; eine nicht ausgefüllte Bewertung bleibt leer. Für `absent`, `withdrawn`, `ineligible` und leeren Status bleiben alle Code- und Bewertungszellen leer. Eine durchgeführte, aber abweichend ausgegebene Reihenfolge korrekt erfassen; sie zählt im Protokoll, wird aber nicht als vollständiger planmäßiger Vergleich ausgewertet. Für Teil-Ausgaben mit Abbruch den im Testplan festgelegten Umgang verwenden, keine Codes erfinden.
4. **Datei:** UTF-8 (BOM ist zulässig), **Kommas**. Der Kopf muss genau lauten:
   ```csv
   receipt,participant_id,status,served_1,served_2,served_3,score_1,score_2,score_3
   ```
   Bei Semikolon-Export nicht pauschal Zeichen ersetzen. In Excel mit Trennzeichen **Semikolon** als Text einlesen und bewusst als Komma-CSV exportieren bzw. mit einem lokalen CSV-Tool umwandeln. Ausgabe im Texteditor prüfen. Eine gute Spotprobe ist die ID `P037`: nie in `37` umschreiben. Die vom Tool erzeugten Probencodes liegen zwischen 100 und 999.
5. **Lock:** Datenerfassung und Ausschlüsse vor Entblindung festschreiben. Den Schlüssel nach dem Lock nur für die autorisierte Auswertung öffnen. Die Testleitung verwahrt Schlüssel und Plan mit Produktrollen getrennt von den Feldunterlagen. Korrekturbedarf nach Lock gesondert dokumentieren; keine heimliche Neuberechnung.
