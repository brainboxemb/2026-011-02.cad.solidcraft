import copy
import unittest

from cad_model_build.assembly_verification import verify_assembly
from cad_model_build.measurements import verify_measurements


def frame(x):
    return {"origin": [x, 0, 0], "x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}


class AssemblyVerificationTests(unittest.TestCase):
    def setUp(self):
        self.bodies = [
            {"name": name, "closed": True, "volume_mm3": 8,
             "minimum": [x-1, -1, 0], "maximum": [x+1, 1, 2]}
            for name, x in (("seed", -5), ("copy", 5))
        ]
        self.tree = {"components": [
            {"id": 0, "name": "root", "bodies": []},
            {"id": 1, "name": "Part", "bodies": ["seed"]},
        ]}
        self.mass = {"occurrences": [
            {"component": 1, "occurrence": i, "path": [i], "frame": frame(x),
             "bodies": [{"name": name, "closed": True, "volume_mm3": 8}]}
            for i, x, name in ((2, -5, "seed"), (3, 5, "copy"))
        ]}
        self.interference = {"unchecked": [], "budget_exceeded": False,
                             "checked": 2, "interferences": []}
        self.contract = {"placements": [
            {"definition": "Part", "frame": frame(x), "volume_mm3": 8}
            for x in (-5, 5)
        ], "contacts": []}

    def verify(self):
        return verify_assembly(self.bodies, self.tree, self.mass, self.interference,
                               self.contract, tolerance_mm=0.0001, tolerance_mm3=0.05)

    def test_linked_placements(self):
        identities, _ = self.verify()
        self.assertEqual(identities, [(1, 2, (2,)), (1, 3, (3,))])

    def test_wrong_owner_rejected(self):
        self.tree["components"][0]["bodies"] = ["stray"]
        with self.assertRaisesRegex(RuntimeError, "ownership"):
            self.verify()

    def test_wrong_pose_rejected(self):
        self.mass["occurrences"][1]["frame"] = frame(-5)
        with self.assertRaisesRegex(RuntimeError, "native placement"):
            self.verify()

    def test_unchecked_interference_rejected(self):
        self.interference["unchecked"] = ["unknown"]
        with self.assertRaisesRegex(RuntimeError, "Incomplete"):
            self.verify()

    def test_unexpected_interference_rejected(self):
        self.interference["interferences"] = [{"a": "seed", "b": "copy", "volume_mm3": 1}]
        with self.assertRaisesRegex(RuntimeError, "Unexpected assembly interferences"):
            self.verify()

    def test_unordered_measurement_retains_strict_geometry(self):
        contract = {"bodies": self.bodies, "unordered_bodies": True,
                    "tolerance_mm": 0.0001, "tolerance_mm3": 0.05}
        verify_measurements(list(reversed(self.bodies)), contract)
        wrong = copy.deepcopy(self.bodies)
        wrong[0]["volume_mm3"] = 10
        with self.assertRaisesRegex(RuntimeError, "geometric match"):
            verify_measurements(wrong, contract)
