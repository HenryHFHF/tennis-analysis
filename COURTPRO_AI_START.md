# CourtPro AI – Entwicklungsgrundlage

CourtPro AI wird als Kombination aus eigener Tennislogik und frei verfügbaren Modellen entwickelt. Diese erste Grundlage ist bewusst von app.py getrennt und verändert die laufende Streamlit-App nicht.

## Aktueller Stand

- `courtpro_ai/knowledge_base.py`: erste redaktionelle Wissensstruktur für fünf Phasen des Aufschlags.
- `courtpro_ai/serve_analysis.py`: Datenstruktur für spätere Messwerte, geometrische 2D-Winkelberechnung und vorsichtige, regelbasierte Ausgabe.
- Noch keine Videoverarbeitung, kein KI-Modell und keine automatische Technikbewertung.
- Keine neuen Abhängigkeiten und keine kostenpflichtigen API-Aufrufe.

## Geplante nächste Schritte

1. Modul lokal mit Beispieldaten testen.
2. Geeignete Open-Source-Pose-Erkennung samt Lizenz und Hardwarebedarf prüfen.
3. Pose-Ergebnisse in klar definierte Messwerte umwandeln.
4. Tennis-Fachregeln mit nachvollziehbaren Quellen und Grenzen ergänzen.
5. Erst nach Tests kontrolliert in CourtPro integrieren.

## Sicherheits- und Qualitätsprinzipien

- Videoanalyse ist eine Hilfestellung, keine medizinische oder trainerliche Diagnose.
- Ein einzelnes 2D-Video kann räumliche Bewegungen und Gelenkstellungen falsch darstellen.
- Unsichere Messwerte werden als unsicher gekennzeichnet.
- Keine personenbezogenen Videos an externe Dienste senden, ohne dass Datenschutz, Einwilligung und Speicherort geklärt sind.
- Keine kostenpflichtigen Dienste ohne ausdrückliche Entscheidung.
