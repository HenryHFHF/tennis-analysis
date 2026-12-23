"""Kleines Beispiel: CourtPro AI mit bereits vorhandenen Messwerten starten.

Ausführen aus dem Repository-Hauptordner:
    python examples/serve_analysis_demo.py
"""

import json

from courtpro_ai import ServeObservation, analyze_serve_observations


observations = [
    ServeObservation(
        phase="ausholbewegung",
        metric="beispiel_ellenbogenwinkel",
        value=94.6,
        unit="Grad",
        confidence=0.82,
    ),
    ServeObservation(
        phase="schlagphase",
        metric="beispiel_schulterwinkel",
        value=137.2,
        unit="Grad",
        confidence=0.48,
    ),
]

report = analyze_serve_observations(observations)
print(json.dumps(report, ensure_ascii=False, indent=2))
