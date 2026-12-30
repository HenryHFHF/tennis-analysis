"""Vorsichtige, kriteriumsbasierte Hinweise für die Aufschlaganalyse.

Es werden keine universellen Idealwinkel oder Techniknoten eingebaut.
Ein Kriterium darf nur verwendet werden, wenn es bewusst festgelegt und
mit einer nachvollziehbaren Quelle/Begründung dokumentiert wurde.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from .serve_analysis import ServeObservation


@dataclass(frozen=True)
class ServeCriterion:
    """Ein optionales, dokumentiertes Vergleichskriterium.

    lower_bound/upper_bound bleiben None, bis ein Wert fachlich begründet
    und für die jeweilige Messmethode validiert wurde.
    """

    criterion_id: str
    phase: str
    metric: str
    title: str
    explanation: str
    source_note: str
    unit: str
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    confidence_required: float = 0.6
    next_step: str = ""

    def __post_init__(self):
        if not self.criterion_id.strip():
            raise ValueError("criterion_id darf nicht leer sein")
        if not self.phase.strip() or not self.metric.strip():
            raise ValueError("phase und metric dürfen nicht leer sein")
        if self.lower_bound is None and self.upper_bound is None:
            # Ein Kriterium ohne Grenzwert ist erlaubt und bleibt informativ.
            return
        if (
            self.lower_bound is not None
            and self.upper_bound is not None
            and self.lower_bound > self.upper_bound
        ):
            raise ValueError("lower_bound darf nicht größer als upper_bound sein")
        if not 0.0 <= self.confidence_required <= 1.0:
            raise ValueError("confidence_required muss zwischen 0 und 1 liegen")


def evaluate_serve_observations(
    observations: List[ServeObservation],
    criteria: List[ServeCriterion],
) -> Dict[str, object]:
    """Ordnet Beobachtungen dokumentierten Kriterien zu, ohne Techniknoten.

    Mögliche Statuswerte:
    - nicht_beurteilbar: kein passendes Kriterium oder kein Grenzwert
    - unsicher: Messkonfidenz reicht nicht aus
    - im_kriteriumsbereich: Messwert liegt im dokumentierten Bereich
    - außerhalb_kriterium: Messwert liegt außerhalb; das ist kein
      automatischer Beweis für einen Technikfehler.
    """
    results = []

    for criterion in criteria:
        matches = [
            item for item in observations
            if item.phase == criterion.phase and item.metric == criterion.metric
        ]

        if not matches:
            results.append({
                "criterion_id": criterion.criterion_id,
                "title": criterion.title,
                "phase": criterion.phase,
                "metric": criterion.metric,
                "status": "nicht_beurteilbar",
                "message": "Für dieses Kriterium liegt keine passende Messung vor.",
                "source_note": criterion.source_note,
            })
            continue

        # Bei mehreren Messungen wird jede einzeln bewertet, damit keine
        # unterschiedlichen Versuche unbemerkt zusammengefasst werden.
        for item in matches:
            confidence = max(0.0, min(1.0, float(item.confidence)))
            result = {
                "criterion_id": criterion.criterion_id,
                "title": criterion.title,
                "phase": criterion.phase,
                "metric": criterion.metric,
                "value": None if item.value is None else round(float(item.value), 1),
                "unit": item.unit,
                "confidence": round(confidence, 2),
                "explanation": criterion.explanation,
                "source_note": criterion.source_note,
                "next_step": criterion.next_step,
            }

            if item.value is None or (
                criterion.lower_bound is None and criterion.upper_bound is None
            ):
                result["status"] = "nicht_beurteilbar"
                result["message"] = (
                    "Noch kein fachlich festgelegter Vergleichsbereich vorhanden. "
                    "Der Messwert wird deshalb nicht als gut oder schlecht bewertet."
                )
            elif confidence < criterion.confidence_required:
                result["status"] = "unsicher"
                result["message"] = (
                    "Die Messsicherheit reicht für einen Vergleich nicht aus. "
                    "Bitte Kameraperspektive und Bildqualität prüfen."
                )
            else:
                below = (
                    criterion.lower_bound is not None
                    and item.value < criterion.lower_bound
                )
                above = (
                    criterion.upper_bound is not None
                    and item.value > criterion.upper_bound
                )
                if below or above:
                    result["status"] = "außerhalb_kriterium"
                    result["message"] = (
                        "Der Messwert liegt außerhalb des dokumentierten "
                        "Vergleichsbereichs. Das allein beweist keinen Technikfehler."
                    )
                else:
                    result["status"] = "im_kriteriumsbereich"
                    result["message"] = (
                        "Der Messwert liegt innerhalb des dokumentierten "
                        "Vergleichsbereichs. Das ist keine Gesamtbewertung der Technik."
                    )

            results.append(result)

    return {
        "analysis_type": "criteria_based_serve_review",
        "title": "CourtPro AI – vorsichtige Kriterienprüfung",
        "results": results,
        "notice": (
            "Die Hinweise hängen von Messqualität, Kameraperspektive und "
            "fachlich geprüften Kriterien ab. Es wird keine pauschale "
            "Techniknote vergeben."
        ),
    }
