import unittest

from courtpro_ai.serve_phase_detector import (
    ServePhaseFrame,
    classify_serve_phases,
)


class ServePhaseDetectorTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(classify_serve_phases([]), [])

    def test_detects_coarse_phases_from_clear_vertical_sequence(self):
        # y gets smaller while the hand rises, then larger while it descends.
        ys = [0.10, 0.10, 0.08, 0.04, -0.02, -0.08, -0.04, 0.02, 0.10, 0.16]
        frames = [
            ServePhaseFrame(i * 40, wrist_y=y, shoulder_y=0.0, confidence=0.95)
            for i, y in enumerate(ys)
        ]
        labels = classify_serve_phases(frames)
        phases = {item.phase for item in labels}
        self.assertIn("ausholbewegung", phases)
        self.assertIn("beschleunigungsphase", phases)
        self.assertIn("ausschwung", phases)

    def test_low_visibility_is_not_assessed(self):
        frames = [
            ServePhaseFrame(i * 40, 0.1 - i * 0.03, 0.0, 0.1)
            for i in range(5)
        ]
        labels = classify_serve_phases(frames)
        self.assertTrue(all(x.phase == "nicht_beurteilbar" for x in labels))

    def test_insufficient_motion_is_not_assessed(self):
        frames = [
            ServePhaseFrame(i * 40, 0.1, 0.0, 0.9)
            for i in range(6)
        ]
        labels = classify_serve_phases(frames)
        self.assertTrue(all(x.phase == "nicht_beurteilbar" for x in labels))

    def test_invalid_visibility_raises(self):
        with self.assertRaises(ValueError):
            classify_serve_phases(
                [ServePhaseFrame(0, 0.1, 0.0)],
                min_visibility=1.5,
            )

    def test_invalid_negative_timestamp_raises(self):
        with self.assertRaises(ValueError):
            classify_serve_phases([ServePhaseFrame(-1, 0.1, 0.0)])


if __name__ == "__main__":
    unittest.main()
