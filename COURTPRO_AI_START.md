# CourtPro AI – Entwicklungsgrundlage

CourtPro AI wird als Kombination aus eigener Tennislogik und frei verfügbaren Modellen entwickelt. Die Entwicklung bleibt zunächst auf diesem Branch und verändert weder `main` noch die laufende Streamlit-App.

## Aktueller Stand

- `courtpro_ai/knowledge_base.py`: erste Wissensstruktur für fünf Phasen des Aufschlags.
- `courtpro_ai/serve_analysis.py`: Datenstruktur für Messwerte, 2D-Winkelberechnung und vorsichtige Beobachtungsausgabe.
- `courtpro_ai/serve_rules.py`: kriteriumsbasierte Hinweise mit Konfidenzprüfung. Es gibt absichtlich keine erfundenen Idealwerte oder pauschale Techniknote.
- `courtpro_ai/pose_adapter.py`: wandelt die üblichen 33 Pose-Landmarks in vorsichtige linke/rechte 2D-Ellbogenwinkel um.
- `courtpro_ai/video_pose_runner.py`: optionale lokale Videoverarbeitung mit MediaPipe Pose Landmarker und OpenCV; ordnet Frames über eine erste Heuristik groben Aufschlagphasen zu.
- `courtpro_ai/serve_comparison.py`: vergleicht die Analyseergebnisse zweier Aufschlagvideos nach gleicher Phase und Messgröße, ohne pauschale Techniknote.
- `courtpro_ai/serve_phase_detector.py`: erste heuristische zeitliche Groberkennung von Vorbereitung, Ausholbewegung, Schlagphase und Ausschwung anhand der vertikalen Handgelenkposition relativ zur Schulter. Kein Ballkontakt- oder Schlägertracking.
- `tests/`: Tests für Kriterienlogik, Pose-Adapter und Frame-Auswahl.

## Noch nicht fertig

- Die Streamlit-Oberfläche zum Hochladen eines Videos ist noch nicht eingebaut.
- MediaPipe, OpenCV und die passende lokale `.task`-Modelldatei müssen für einen echten Video-Test noch eingerichtet werden.
- Die Phasenerkennung und der Videovergleich sind erste Heuristiken. Sie sind noch nicht mit echten Tennisvideos validiert und dürfen nicht als zuverlässige Technikdiagnose verstanden werden.
- Die Messung betrachtet aktuell nur 2D-Ellbogenwinkel. Sie ist keine vollständige biomechanische Analyse und kein Beweis für einen Technikfehler.
- Es wurde noch nichts in den Hauptbranch übernommen.

## Geplante nächste Schritte

1. MediaPipe-Modell und optionale Laufzeitabhängigkeiten kontrolliert einrichten.
2. Einen kurzen Testclip lokal verarbeiten und Erkennung/Qualität prüfen.
3. Die Phasenerkennung und den Vergleich mit kontrollierten Beispielvideos prüfen und verbessern.
4. Fachlich geprüfte Tennis-Hinweise ergänzen.
5. Video-Markierungen und Erklärungen entwickeln.
6. Erst nach Tests kontrolliert in CourtPro integrieren.

## Kosten, Datenschutz und Qualität

- Es sind keine kostenpflichtigen KI-API-Aufrufe eingebaut.
- Videoverarbeitung benötigt Rechenleistung; kostenloser Code bedeutet nicht automatisch kostenloses Hosting.
- Der Video-Runner verarbeitet einen lokalen Dateipfad und sendet Videos nicht selbst an einen externen Dienst.
- Vor einer App-Integration müssen Speicherort, Zugriff, Löschung und Einwilligung für Spielervideos geklärt werden.
- Ein einzelnes 2D-Video kann räumliche Bewegungen und Winkel verfälschen. Kameraperspektive und Bildqualität werden deshalb ausdrücklich berücksichtigt.
- CourtPro AI gibt Hilfestellungen, keine medizinische Diagnose oder Garantie für die richtige Technik.
