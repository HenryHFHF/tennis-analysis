import unittest

from courtpro_ai import (
    ServeObservation,
    angle_degrees,
    analyze_serve_observations,
)
from courtpro_ai.knowledge_base import get_serve_phase


class ServeAnalysisTests(unittest.TestCase):
    def test_right_angle_is_90_degrees(self):
        result = angle_degrees((1.0, 0.0), (0.0, 0.0), (0.0, 1.0))
        self.assertAlmostEqual(result, 90.0, places=6)

    def test_zero_length_arm_returns_none(self):
        self.assertIsNone(angle_degrees((0.0, 0.0), (0.0, 0.0), (1.0, 0.0)))

    def test_observation_is_rounded_and_marked(self):
        result = analyze_serve_observations([
            ServeObservation(
                phase="ausholbewegung",
                metric="ellenbogenwinkel",
                value=91.26,
                unit="Grad",
                confidence=0.85,
            )
        ])
        observation = result["observations"][0]
        self.assertEqual(observation["value"], 91.3)
        self.assertEqual(observation["status"], "prüfenswert")

    def test_low_confidence_is_marked_uncertain(self):
        result = analyze_serve_observations([
            ServeObservation(
                phase="schlagphase",
                metric="schulterwinkel",
                value=120.0,
                unit="Grad",
                confidence=0.35,
            )
        ])
        self.assertEqual(result["observations"][0]["status"], "unsicher")

    def test_missing_measurement_is_skipped(self):
        result = analyze_serve_observations([
            ServeObservation(
                phase="vorbereitung",
                metric="kniewinkel",
                value=None,
                unit="Grad",
            )
        ])
        self.assertEqual(result["observations"], [])

    def test_confidence_is_clamped(self):
        result = analyze_serve_observations([
            ServeObservation(
                phase="vorbereitung",
                metric="kniewinkel",
                value=150.0,
                unit="Grad",
                confidence=1.5,
            )
        ])
        self.assertEqual(result["observations"][0]["confidence"], 1.0)

    def test_knowledge_base_has_all_five_phases(self):
        keys = [
            "ausgangsposition",
            "vorbereitung",
            "ausholbewegung",
            "schlagphase",
            "ausschwung",
        ]
        for key in keys:
            self.assertIsNotNone(get_serve_phase(key))
        self.assertIsNone(get_serve_phase("unbekannt"))


if __name__ == "__main__":
    unittest.main()
