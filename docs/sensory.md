# Privater Blindtest: Hafer-Riegel gegen Referenz

Für die Vorbereitung: [Feldstart und CSV-Import](sensory/field-guide-de.md) und
[Probenbogen zum Ausdrucken](sensory/participant-sheet-de.pdf).

## Trockenlauf, ohne Teilnehmende

Im Projektordner (Python 3.11+, Bash auf Linux oder macOS):

```bash
python -m pip install -e '.[sensory]'
market-swarm sensory prepare --plan examples/sensory/plan-demo.json --output demo-kit
python examples/sensory/fill-demo.py demo-kit
market-swarm sensory analyze --frozen demo-kit/staff-only/frozen.json \
  --receipt "$(cat demo-kit/receipt.txt)" --responses demo-kit/synthetic-responses.csv \
  --output demo-report.json --summary demo-report.md
```

Der Bericht bleibt ausdrücklich synthetisch und gibt keine Feldempfehlung ab. Das Beispiel
liest die Quittung aus der Datei nur zum Üben. Im Feld Inhalt und Zeitpunkt **vor**
der ersten Antwort getrennt und unabhängig dokumentieren. Eine Prüfsumme entdeckt
abweichende Dateien, beweist aber weder Zeitpunkt noch Durchführung. Vorlage, Code,
Version und Quittung archivieren. Neue Änderungen erfordern eine neue Studie.

## Vor der Verkostung

- Wähle eine Referenz, zwei weitere Produktvarianten und ein oder zwei Vergleiche
  mit der Referenz. Nur diese Vergleiche gelten als primär. Keine direkte Rangfolge
  zwischen den beiden Kandidaten. Drei Proben werden stets gereicht.
- Schreibe Zielgruppe, Ein-/Ausschlussregeln, einheitliche Portionen, Ablauf,
  Umgang mit Allergenen, sichere Teilnahme und Einwilligung in ein separates Protokoll.
  Keine minderjährigen Teilnehmenden oder Aufzeichnung identifizierender Daten ohne
  eigene geeignete Freigaben. Informationen zu Allergenen vorab und korrekt geben;
  die Software kann weder Allergensicherheit noch wirksame Verblindung prüfen.
- Vorab Ziel und praktisch relevante Differenz in Punkten festlegen:
  `superiority`: untere Grenze streng größer als +Marge.
  `noninferiority`: untere Grenze streng größer als −Marge, nicht Gleichwertigkeit
  oder Überlegenheit. Eine obere Grenze streng unter −Marge zeigt relevante
  Unterlegenheit. Berührung einer jeweiligen Entscheidungsschwelle reicht nicht.
- Fallzahl anhand der erwarteten Streuung **gepaarter Differenzen**, der Marge und
  Ausfälle planen. Beispiel: zwei Vergleiche, wahre mittlere Differenz null,
  angenommene gepaarte SD 1,6 und Marge 0,5: ungefähr 102 vollständig gepaarte
  Personen für 80 % Power je Einzelvergleich, nicht für beide gemeinsam
  (auf Sechserblöcke gerundet). Die Mindestgrenze 30 ist ein Rechenschutz,
  keine ausreichende Power-Zusage. Kleine Tests sind Prozesspiloten.
- Eine Kopie des JSON-Plans mit eigenen Daten erstellen, `data_kind: field` und neue
  Studien-ID setzen. Nach dem Freeze nichts ändern und nicht vorzeitig
  abbrechen oder erweitern, weil das Zwischenresultat gefällt. Abbruchregeln
  und Zielzahl vorher dokumentieren. Es wird keine automatische Rekrutierung ausgelöst.

## Dateihandhabung

- **Staff-only**: Schlüssel, Freeze und privat aufgezeichnete Quittung ausschließlich
  bei der für die Codierung zuständigen Person. Verkostungsleitung braucht die tatsächlichen
  Neutralcodes und Reihenfolge, nicht Produktidentitäten. Neutrale Gefäße, gleiche
  Bedingungen und keine sichtbaren Produktnamen. Physische Unterschiede können
  dennoch etwas über die Rezeptur verraten.
- **Field**: Nur `questionnaire.md` und je Platz die zugewiesene Codes-Reihenfolge
  herausgeben. Der gesamte Plan, Modellbefunde und Code-Schlüssel gehen nicht
  an Teilnehmende. Plätze fortlaufend vergeben, nicht aufgrund der Reihenfolge
  auswählen. Jede Sechsergruppe enthält alle sechs Anordnungen einmal; ihre
  Reihenfolge ist zufällig.
- In `responses.csv` (UTF-8, Komma als Trennzeichen) eine Zeile pro Platz.
  Keine Namen oder Kontaktdaten. Quittung und ID stehen schon fest. Für Verkostete
  `tasted`, alle drei **tatsächlich** gereichten Codes in Reihenfolge und Ganzzahl 1–9
  pro bewerteter Position eintragen. Fehlende Bewertung bleibt leer. Für
  `absent`, `withdrawn` oder `ineligible` keine Codes/Punktwerte speichern.
  Nicht zurückgemeldete Plätze: Status leer. Nicht besetzte Plätze nicht ersetzen
  oder verschieben. Pflichttechnische Daten plattformlokal prüfen;
  CSV und Markdown getestet, kein XLSForm-Import versprochen.
- Nach Abschluss den CSV-Stand mit der unabhängigen Quittung auswerten. Falsche
  Zuordnungsreihenfolge bleibt als tatsächliche Reihenfolge sichtbar, wird aber
  aus Primärvergleichen ausgeschlossen. Unbekannte Codes, doppelte IDs, falsche
  Quittung und ungültige Zeilen werden abgelehnt. Eine unvollständige Bewertung
  kann für den jeweils anderen Vergleich genügen.

## Auswertung

Abzug Kandidat minus Referenz innerhalb derselben Person. Ungepaarte Antworten
werden nicht als null gewertet. Je Vergleich ein zweiseitiges simultanes
95%-Intervall (Bonferroni über alle vorab festgelegten Vergleiche) mit SciPys
t-Quantil. Das nutzt eine übliche Approximation ohne eigenen Quantilalgorithmus.
Es setzt unabhängige Personen und bei kleiner Stichprobe hinreichend gutartige
Verteilung der gepaarten Differenzen voraus. Auffällige Cluster oder Ausfälle
müssen gesondert beurteilt werden. Keine Schätzung einer Kaufquote.

Ohne Mindestpaare, 80 % gültige Paare unter allen geplanten Plätzen, mindestens zwei Drittel gültige Paare
je vorgesehener Reihenfolge oder bei
konstanten Differenzen wird keine Entscheidung berechnet. Die
Schwellen sind interne Heuristiken, keine Branchenstandards. Keine Reserveplätze
im Plan; alle Plätze gehen in den Nenner ein. Selbst diese Regel beseitigt keine Selektivität; aufgeführte Plätze und Ausfälle prüfen.
Bestehen mehrere Kandidaten das Kriterium, können sie weiter geprüft werden:
das ist kein direkter Vergleich und keine Sieger-Rangliste. Bei zu breitem
Intervall lautet das Ergebnis offen, nicht „kein Unterschied“. Besorgniserregend
viele nicht erschienene Personen können die Übertragbarkeit einschränken.
