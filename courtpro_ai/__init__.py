"""CourtPro AI: unabhängige, zunächst regelbasierte Tennis-Analyse."""

from .serve_analysis import (
    ServeObservation,
    angle_degrees,
    analyze_serve_observations,
)

__all__ = [
    "ServeObservation",
    "angle_degrees",
    "analyze_serve_observations",
]
