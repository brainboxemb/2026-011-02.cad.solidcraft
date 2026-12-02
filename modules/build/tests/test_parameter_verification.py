import unittest

from cad_model_build.parameter_verification import verify_table


class ParameterVerificationTests(unittest.TestCase):
    def setUp(self):
        self.row = {"unit": "mm", "value": 50, "error": None}
        self.expected = {"size_mm": {"unit": "mm", "value": 50}}
        self.table = {"user": {"size_mm": self.row},
                      "all": {"size_mm": self.row, "Box.length": self.row}}

    def test_feature_inputs_are_not_user_parameters(self):
        verify_table(self.table, self.expected, ["radius_mm"])

    def test_extra_user_parameter_rejected(self):
        self.table["user"]["radius_mm"] = self.row
        with self.assertRaisesRegex(RuntimeError, "Expected user parameters"):
            verify_table(self.table, self.expected, ["radius_mm"])

    def test_hidden_alias_rejected(self):
        self.table["all"]["radius_mm"] = self.row
        with self.assertRaisesRegex(RuntimeError, "Unexpected named"):
            verify_table(self.table, self.expected, ["radius_mm"])

    def test_wrong_unit_rejected(self):
        self.row["unit"] = "cm"
        with self.assertRaisesRegex(RuntimeError, "Incorrect native parameter"):
            verify_table(self.table, self.expected, [])
