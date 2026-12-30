"""Einfache zeitliche Groberkennung von Aufschlagphasen aus Pose-Messwerten.

Die Erkennung nutzt nur die vertikale Handgelenkposition relativ zur Schulter.
Sie ist eine Heuristik für einen ersten Prototyp, keine validierte
Tennis-Bewegungserkennung. Insbesondere wird kein Ballkontakt erkannt.
"""

from dataclasses import dataclass
from typing import List, Optional, Sequence


@dataclass(frozen=True)
class ServePhaseFrame:
    """Normalisierte Handgelenk-/Schulterposition eines Videoframes.

    x/y sind MediaPipe-normalisierte Bildkoordinaten. Kleinere y-Werte
    liegen weiter oben im Bild. confidence beschreibt die Sichtbarkeit
    der verwendeten Pose-Punkte.
    """

    timestamp_ms: int
    wrist_y: Optional[float]
    shoulder_y: Optional[float]
    confidence: float = 1.0


@dataclass(frozen=True)
class ServePhaseLabel:
    timestamp_ms: int
    phase: str
    confidence: float
    explanation: str


VALID_PHASES = {
    "vorbereitung",
    "ausholbewegung",
    "beschleunigungsphase",
    "ausschwung",
    "nicht_beurteilbar",
}


def classify_serve_phases(
    frames: Sequence[ServePhaseFrame],
    min_visibility: float = 0.5,
    min_vertical_change: float = 0.025,
) -> List[ServePhaseLabel]:
    """Ordnet Frames vorsichtig vier groben Phasen zu.

    Ablauf:
    - Vorbereitung: vor dem erkannten Aufwärtsweg
    - Ausholbewegung: Handgelenk bewegt sich deutlich nach oben
    - Beschleunigungsphase: Handgelenk bewegt sich nach dem höchsten Punkt abwärts
    - Ausschwung: nach dem Abwärtsweg unter Schulterhöhe

    Die Regeln hängen stark von Kamerawinkel und Armwahl ab. Ein einzelnes
    2D-Video kann diese Phasen falsch abbilden. Bei unzureichenden Daten
    wird 'nicht_beurteilbar' ausgegeben.
    """
    if not 0.0 <= min_visibility <= 1.0:
        raise ValueError("min_visibility muss zwischen 0 und 1 liegen")
    if min_vertical_change < 0:
        raise ValueError("min_vertical_change darf nicht negativ sein")

    if not frames:
        return []

    valid = []
    for frame in frames:
        if frame.timestamp_ms < 0:
            raise ValueError("timestamp_ms darf nicht negativ sein")
        if not 0.0 <= frame.confidence <= 1.0:
            raise ValueError("confidence muss zwischen 0 und 1 liegen")
        usable = (
            frame.wrist_y is not None
            and frame.shoulder_y is not None
            and frame.confidence >= min_visibility
        )
        relative_y = (
            float(frame.wrist_y) - float(frame.shoulder_y)
            if usable else None
        )
        valid.append(relative_y)

    usable_indexes = [i for i, value in enumerate(valid) if value is not None]
    if len(usable_indexes) < 3:
        return [
            ServePhaseLabel(f.timestamp_ms, "nicht_beurteilbar", 0.0,
                            "Zu wenige sichtbare Pose-Punkte für eine zeitliche Einordnung.")
            for f in frames
        ]

    # Use a three-frame moving difference to reduce single-frame noise.
    deltas = []
    for i in range(len(frames)):
        if i < 2 or valid[i] is None or valid[i - 2] is None:
            deltas.append(None)
        else:
            deltas.append(valid[i] - valid[i - 2])

    upward = [
        i for i, delta in enumerate(deltas)
        if delta is not None and delta <= -min_vertical_change
    ]
    downward = [
        i for i, delta in enumerate(deltas)
        if delta is not None and delta >= min_vertical_change
    ]

    if not upward or not downward:
        return [
            ServePhaseLabel(f.timestamp_ms, "nicht_beurteilbar", 0.0,
                            "Keine ausreichend klare Aufwärts- und Abwärtsbewegung erkannt.")
            for f in frames
        ]

    up_start = upward[0]
    apex_candidates = [i for i in usable_indexes if i >= up_start]
    apex = min(apex_candidates, key=lambda i: valid[i])
    down_candidates = [i for i in downward if i > apex]
    if not down_candidates:
        return [
            ServePhaseLabel(f.timestamp_ms, "nicht_beurteilbar", 0.0,
                            "Der Übergang zur Abwärtsbewegung ist nicht eindeutig.")
            for f in frames
        ]
    down_start = down_candidates[0]

    labels = []
    for i, frame in enumerate(frames):
        relative_y = valid[i]
        if relative_y is None:
            phase, confidence = "nicht_beurteilbar", 0.0
            reason = "Handgelenk oder Schulter war nicht ausreichend sichtbar."
        elif i < up_start:
            phase, confidence = "vorbereitung", frame.confidence * 0.65
            reason = "Zeitlich vor der erkannten Aufwärtsbewegung."
        elif i < apex:
            phase, confidence = "ausholbewegung", frame.confidence * 0.65
            reason = "Handgelenk bewegt sich im Bild relativ zur Schulter nach oben."
        elif i < down_start:
            phase, confidence = "beschleunigungsphase", frame.confidence * 0.55
            reason = "Bereich um den höchsten erkannten Handgelenkpunkt; Übergang unsicher."
        elif relative_y < 0:
            phase, confidence = "beschleunigungsphase", frame.confidence * 0.6
            reason = "Handgelenk bewegt sich abwärts und liegt noch oberhalb der Schulter."
        else:
            phase, confidence = "ausschwung", frame.confidence * 0.65
            reason = "Handgelenk ist nach der Abwärtsbewegung auf/unter Schulterhöhe."

        labels.append(ServePhaseLabel(
            timestamp_ms=frame.timestamp_ms,
            phase=phase,
            confidence=round(max(0.0, min(1.0, confidence)), 2),
            explanation=reason,
        ))

    return labels
