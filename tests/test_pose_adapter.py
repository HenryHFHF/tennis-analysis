import unittest

from courtpro_ai.pose_adapter import observations_from_pose_landmarks


def make_landmarks():
    # 33 einfache Landmark-Dicts; nur linker und rechter Arm werden gesetzt.
    points = [{"x": 0.0, "y": 0.0, "visibility": 1.0} for _ in range(33)]
    points[11] = {"x": 0.0, "y": 0.0, "visibility": 0.95}
    points[13] = {"x": 1.0, "y": 0.0, "visibility": 0.90}
    points[15] = {"x": 1.0, "y": 1.0, "visibility": 0.92}
    points[12] = {"x": 0.0, "y": 0.0, "visibility": 0.95}
    points[14] = {"x": -1.0, "y": 0.0, "visibility": 0.90}
    points[16] = {"x": -1.0, "y": 1.0, "visibility": 0.92}
    return points


class PoseAdapterTests(unittest.TestCase):
    def test_extracts_both_elbow_angles(self):
        observations = observations_from_pose_landmarks(make_landmarks())
        self.assertEqual(len(observations), 2)
        self.assertAlmostEqual(observations[0].value, 90.0)
        self.assertAlmostEqual(observations[1].value, 90.0)

    def test_low_visibility_does_not_create_angle(self):
        points = make_landmarks()
        points[13]["visibility"] = 0.1
        observations = observations_from_pose_landmarks(points)
        left = next(item for item in observations if item.metric.startswith("left_"))
        self.assertIsNone(left.value)
        self.assertLess(left.confidence, 0.35)

    def test_missing_landmark_skips_that_side(self):
        points = make_landmarks()
        points[15] = None
        observations = observations_from_pose_landmarks(points)
        self.assertEqual(len(observations), 1)
        self.assertEqual(observations[0].metric, "right_elbow_angle_2d")

    def test_invalid_visibility_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            observations_from_pose_landmarks(make_landmarks(), min_visibility=1.5)

    def test_phase_is_not_guessed(self):
        observations = observations_from_pose_landmarks(make_landmarks())
        self.assertEqual(observations[0].phase, "nicht_zugeordnet")


if __name__ == "__main__":
    unittest.main()
