import unittest

from cad_model_build.measurements import verify_measurements


class MeasurementTests(unittest.TestCase):
    def setUp(self):
        self.body = {"closed": True, "minimum": [-20, -15, 0],
                     "maximum": [20, 15, 10], "volume_mm3": 12000}
        self.expected = {"bodies": [self.body], "tolerance_mm": 0.0001,
                         "tolerance_mm3": 0.01}

    def test_exact_native_box(self):
        verify_measurements([dict(self.body)], self.expected)

    def test_wrong_anchor(self):
        with self.assertRaisesRegex(RuntimeError, "minimum"):
            verify_measurements([dict(self.body, minimum=[-20, -15, -5])], self.expected)

    def test_wrong_volume(self):
        with self.assertRaisesRegex(RuntimeError, "volume"):
            verify_measurements([dict(self.body, volume_mm3=11999)], self.expected)

    def test_missing_body(self):
        with self.assertRaisesRegex(RuntimeError, "Expected 1 bodies"):
            verify_measurements([], self.expected)

    def test_unordered_mismatch_reports_expected_and_closest_body(self):
        actual = dict(self.body, name="Shifted", minimum=[-20, -15, -5])
        with self.assertRaisesRegex(RuntimeError, r"wanted=.*closest=.*Shifted"):
            verify_measurements([actual], dict(self.expected, unordered_bodies=True))
