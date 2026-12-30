import unittest

from courtpro_ai.video_pose_runner import sample_frame_indices


class VideoPoseRunnerTests(unittest.TestCase):
    def test_samples_every_nth_frame(self):
        self.assertEqual(sample_frame_indices(12, 3, 10), [0, 3, 6, 9])

    def test_respects_maximum_frame_count(self):
        self.assertEqual(sample_frame_indices(100, 2, 4), [0, 2, 4, 6])

    def test_empty_video_has_no_frames(self):
        self.assertEqual(sample_frame_indices(0, 5, 10), [])

    def test_invalid_frame_step_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_frame_indices(20, 0, 5)

    def test_invalid_maximum_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_frame_indices(20, 1, 0)


if __name__ == "__main__":
    unittest.main()
