import unittest

from courtpro_ai.serve_analysis import ServeObservation
from courtpro_ai.serve_rules import ServeCriterion, evaluate_serve_observations


class ServeRulesTests(unittest.TestCase):
    def criterion(self, **overrides):
        values = {
            "criterion_id": "test-arm-angle",
            "phase": "ausholbewegung",
            "metric": "ellenbogenwinkel",
            "title": "Beispielkriterium",
            "explanation": "Nur ein Testkriterium.",
            "source_note": "Testdaten, kein Coaching-Standard.",
            "unit": "Grad",
            "lower_bound": 80.0,
            "upper_bound": 110.0,
            "confidence_required": 0.6,
            "next_step": "Messung mit stabiler Seitenansicht prüfen.",
        }
        values.update(overrides)
        return ServeCriterion(**values)

    def test_value_inside_documented_range(self):
        result = evaluate_serve_observations(
            [ServeObservation("ausholbewegung", "ellenbogenwinkel", 95.0, "Grad", 0.9)],
            [self.criterion()],
        )
        self.assertEqual(result["results"][0]["status"], "im_kriteriumsbereich")

    def test_value_outside_range_is_not_called_a_technical_error(self):
        result = evaluate_serve_observations(
            [ServeObservation("ausholbewegung", "ellenbogenwinkel", 125.0, "Grad", 0.9)],
            [self.criterion()],
        )
        item = result["results"][0]
        self.assertEqual(item["status"], "außerhalb_kriterium")
        self.assertIn("beweist keinen Technikfehler", item["message"])

    def test_low_confidence_is_uncertain(self):
        result = evaluate_serve_observations(
            [ServeObservation("ausholbewegung", "ellenbogenwinkel", 95.0, "Grad", 0.2)],
            [self.criterion()],
        )
        self.assertEqual(result["results"][0]["status"], "unsicher")

    def test_no_threshold_means_not_assessable(self):
        result = evaluate_serve_observations(
            [ServeObservation("ausholbewegung", "ellenbogenwinkel", 95.0, "Grad", 0.99)],
            [self.criterion(lower_bound=None, upper_bound=None)],
        )
        self.assertEqual(result["results"][0]["status"], "nicht_beurteilbar")

    def test_missing_measurement_is_not_assessable(self):
        result = evaluate_serve_observations(
            [],
            [self.criterion()],
        )
        self.assertEqual(result["results"][0]["status"], "nicht_beurteilbar")

    def test_invalid_bounds_are_rejected(self):
        with self.assertRaises(ValueError):
            self.criterion(lower_bound=120.0, upper_bound=80.0)


if __name__ == "__main__":
    unittest.main()
