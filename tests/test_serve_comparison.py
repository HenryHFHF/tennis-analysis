import unittest

from courtpro_ai.serve_analysis import ServeObservation
from courtpro_ai.serve_comparison import compare_serve_observations


class ServeComparisonTests(unittest.TestCase):
    def test_compares_matching_phase_and_metric(self):
        own = [ServeObservation("ausholbewegung", "right_elbow_angle_2d", 100, "Grad")]
        ref = [ServeObservation("ausholbewegung", "right_elbow_angle_2d", 120, "Grad")]
        result = compare_serve_observations(own, ref)
        item = result["results"][0]
        self.assertEqual(item["status"], "vergleichbar")
        self.assertEqual(item["difference"], -20.0)

    def test_missing_phase_is_not_comparable(self):
        own = [ServeObservation("ausholbewegung", "right_elbow_angle_2d", 100, "Grad")]
        ref = [ServeObservation("schlagphase", "right_elbow_angle_2d", 120, "Grad")]
        result = compare_serve_observations(own, ref)
        self.assertTrue(all(x["status"] == "nicht_vergleichbar" for x in result["results"]))

    def test_ignores_missing_values_and_unassessed_phases(self):
        own = [
            ServeObservation("nicht_beurteilbar", "m", 40, "Grad"),
            ServeObservation("ausschwung", "m", None, "Grad"),
        ]
        ref = [ServeObservation("ausschwung", "m", 90, "Grad")]
        result = compare_serve_observations(own, ref)
        self.assertEqual(result["results"], [])


if __name__ == "__main__":
    unittest.main()
