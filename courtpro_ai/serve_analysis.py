"""Erste, videounabhängige Grundlage für die Aufschlaganalyse.

Dieses Modul wertet ausdrücklich nur Messwerte/Beobachtungen aus, die ihm
übergeben werden. Es behauptet nicht, selbst Videos oder Posen zu erkennen.
"""

from dataclasses import dataclass
from math import acos, degrees
from typing import Dict, List, Optional, Tuple


Point2D = Tuple[float, float]


@dataclass(frozen=True)
class ServeObservation:
    """Einzelne, aus einer späteren Pose-Erkennung abgeleitete Beobachtung."""

    phase: str
    metric: str
    value: Optional[float]
    unit: str
    confidence: float = 1.0


def angle_degrees(a: Point2D, vertex: Point2D, c: Point2D) -> Optional[float]:
    """Berechnet den 2D-Winkel ABC in Grad; None bei ungültiger Geometrie."""
    ab = (a[0] - vertex[0], a[1] - vertex[1])
    cb = (c[0] - vertex[0], c[1] - vertex[1])
    ab_len = (ab[0] ** 2 + ab[1] ** 2) ** 0.5
    cb_len = (cb[0] ** 2 + cb[1] ** 2) ** 0.5
    if ab_len == 0 or cb_len == 0:
        return None

    cosine = (ab[0] * cb[0] + ab[1] * cb[1]) / (ab_len * cb_len)
    cosine = max(-1.0, min(1.0, cosine))
    return degrees(acos(cosine))


def analyze_serve_observations(
    observations: List[ServeObservation],
) -> Dict[str, object]:
    """Erstellt vorsichtige Hinweise aus vorhandenen Messwerten.

    Es gibt absichtlich noch keine pauschale Techniknote: Perspektive,
    Kameraposition, individuelle Beweglichkeit und Messfehler beeinflussen
    die Interpretation. Niedrige Konfidenz wird als unsicher markiert.
    """
    results = []
    for item in observations:
        if item.value is None:
            continue

        confidence = max(0.0, min(1.0, item.confidence))
        results.append(
            {
                "phase": item.phase,
                "metric": item.metric,
                "value": round(float(item.value), 1),
                "unit": item.unit,
                "confidence": round(confidence, 2),
                "status": "prüfenswert" if confidence >= 0.6 else "unsicher",
            }
        )

    return {
        "analysis_type": "rule_based_observation",
        "title": "CourtPro AI – Aufschlaganalyse",
        "observations": results,
        "notice": (
            "Vorläufige Bewegungsbeobachtungen, keine abschließende "
            "Bewertung der Aufschlagtechnik. Kamerawinkel und Videoqualität "
            "können Messwerte beeinflussen."
        ),
    }
