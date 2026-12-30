"""Adapter für Körperpunkte aus einem Pose-Modell.

Das Modul ist absichtlich unabhängig von MediaPipe als Paket: Es nimmt
dessen übliche 33 Landmarks entgegen, benötigt aber keine Modellinstallation.
Es misst zunächst nur 2D-Winkel in einem einzelnen Videobild. Es erkennt
weder Aufschlagphasen noch bewertet es die Technik.
"""

from typing import Any, List, Optional, Sequence

from .serve_analysis import ServeObservation, angle_degrees


# MediaPipe Pose Landmarker: Schulter, Ellbogen und Handgelenk.
LANDMARK_INDEXES = {
    "left_shoulder": 11,
    "right_shoulder": 12,
    "left_elbow": 13,
    "right_elbow": 14,
    "left_wrist": 15,
    "right_wrist": 16,
}


def _read_value(landmark: Any, key: str, default: Optional[float] = None):
    """Liest sowohl MediaPipe-Objekte als auch einfache Dict-Testdaten."""
    if isinstance(landmark, dict):
        return landmark.get(key, default)
    return getattr(landmark, key, default)


def _point(landmarks: Sequence[Any], name: str):
    index = LANDMARK_INDEXES[name]
    if len(landmarks) <= index:
        return None

    landmark = landmarks[index]
    x = _read_value(landmark, "x")
    y = _read_value(landmark, "y")
    visibility = _read_value(landmark, "visibility", 1.0)

    if x is None or y is None or visibility is None:
        return None

    try:
        return (float(x), float(y)), max(0.0, min(1.0, float(visibility)))
    except (TypeError, ValueError):
        return None


def observations_from_pose_landmarks(
    landmarks: Sequence[Any],
    min_visibility: float = 0.35,
) -> List[ServeObservation]:
    """Erzeugt vorsichtige Ellbogenwinkel-Beobachtungen aus einem Videoframe.

    Die Phase bleibt 'nicht_zugeordnet', bis eine eigene Phasenerkennung
    entwickelt wurde. Ein niedriger Sichtbarkeitswert erzeugt keinen Winkel.
    """
    if not 0.0 <= min_visibility <= 1.0:
        raise ValueError("min_visibility muss zwischen 0 und 1 liegen")

    observations = []
    for side in ("left", "right"):
        shoulder = _point(landmarks, f"{side}_shoulder")
        elbow = _point(landmarks, f"{side}_elbow")
        wrist = _point(landmarks, f"{side}_wrist")

        parts = (shoulder, elbow, wrist)
        if any(part is None for part in parts):
            continue

        confidence = min(part[1] for part in parts)
        value = None
        if confidence >= min_visibility:
            value = angle_degrees(
                shoulder[0],
                elbow[0],
                wrist[0],
            )

        observations.append(
            ServeObservation(
                phase="nicht_zugeordnet",
                metric=f"{side}_elbow_angle_2d",
                value=value,
                unit="Grad",
                confidence=confidence,
            )
        )

    return observations
