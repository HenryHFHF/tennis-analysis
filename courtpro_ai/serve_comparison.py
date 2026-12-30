"""Vergleicht zwei Aufschlagvideos anhand vorhandener Pose-Messwerte.

Die Ausgabe ist ein deskriptiver Messwertvergleich, keine Techniknote.
Videos sollten möglichst aus ähnlicher Perspektive und mit vergleichbarer
Bildqualität aufgenommen sein. Unterschiede in Körpermaßen, Beweglichkeit
und individueller Technik müssen bei der Interpretation berücksichtigt werden.
"""

from collections import defaultdict
from statistics import mean
from typing import Dict, List

from .serve_analysis import ServeObservation


def compare_serve_observations(
    player_observations: List[ServeObservation],
    reference_observations: List[ServeObservation],
) -> Dict[str, object]:
    """Vergleicht Mittelwerte je gleicher Phase und Messgröße."""
    def grouped(items):
        values = defaultdict(list)
        for item in items:
            if item.value is None or item.phase == "nicht_beurteilbar":
                continue
            values[(item.phase, item.metric, item.unit)].append(float(item.value))
        return values

    player = grouped(player_observations)
    reference = grouped(reference_observations)
    keys = sorted(set(player) | set(reference))
    results = []

    for phase, metric, unit in keys:
        own_values = player.get((phase, metric, unit), [])
        ref_values = reference.get((phase, metric, unit), [])
        if not own_values or not ref_values:
            results.append({
                "phase": phase,
                "metric": metric,
                "unit": unit,
                "status": "nicht_vergleichbar",
                "message": "Für diese Phase und Messgröße fehlt in einem Video ein auswertbarer Wert.",
                "player_samples": len(own_values),
                "reference_samples": len(ref_values),
            })
            continue

        own_mean = mean(own_values)
        ref_mean = mean(ref_values)
        results.append({
            "phase": phase,
            "metric": metric,
            "unit": unit,
            "status": "vergleichbar",
            "player_mean": round(own_mean, 1),
            "reference_mean": round(ref_mean, 1),
            "difference": round(own_mean - ref_mean, 1),
            "player_samples": len(own_values),
            "reference_samples": len(ref_values),
            "message": (
                "Deskriptiver Unterschied der gemessenen Werte; "
                "kein Beweis für einen Technikfehler oder eine bessere Technik."
            ),
        })

    return {
        "analysis_type": "descriptive_serve_video_comparison",
        "title": "CourtPro AI – Aufschlagvergleich",
        "results": results,
        "notice": (
            "Ein fairer Vergleich benötigt möglichst ähnliche Kameraperspektive, "
            "Abstand, Bildrate und Sichtbarkeit. 2D-Messwerte können durch "
            "Perspektive und individuelle Körperproportionen beeinflusst werden. "
            "Der Vergleich bewertet keine Person und vergibt keine Techniknote."
        ),
    }



def compare_serve_videos(player_frames, reference_frames) -> Dict[str, object]:
    """Vergleicht direkt zwei Ergebnislisten aus analyze_video_file()."""
    player_observations = [
        observation
        for frame in player_frames
        for observation in frame.observations
    ]
    reference_observations = [
        observation
        for frame in reference_frames
        for observation in frame.observations
    ]
    return compare_serve_observations(player_observations, reference_observations)
