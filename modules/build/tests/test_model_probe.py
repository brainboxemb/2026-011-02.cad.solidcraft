import unittest
from unittest.mock import patch

from cad_model_build.model_probe import AssemblyState


class ModelProbeTests(unittest.TestCase):
    def setUp(self):
        self.measured = [{"name": "B", "closed": True, "minimum": [0, 0, 0],
                          "maximum": [2, 3, 4], "volume_mm3": 24}]
        self.mass = {"occurrences": [{"path": [1], "component": 2,
                     "frame": {"origin": [0, 0, 0], "x": [1, 0, 0],
                               "y": [0, 1, 0], "z": [0, 0, 1]},
                     "bodies": [{"name": "B"}]}]}
        self.labels = {"Board": {"path": [1], "component": 2}}

    def state(self):
        return AssemblyState(self.measured, self.mass, self.labels, object(), 1e-4)

    def test_part_reads_observed_geometry(self):
        part = self.state().part("Board")
        self.assertEqual(part.size, (2, 3, 4))
        self.assertEqual(part.volume, 24)
        self.measured[0]["maximum"][0] = 9
        self.assertEqual(self.state().part("Board").size[0], 9)

    def test_wrong_ownership_or_open_geometry_rejected(self):
        self.mass["occurrences"][0]["component"] = 9
        with self.assertRaisesRegex(RuntimeError, "ownership"):
            self.state()
        self.mass["occurrences"][0]["component"] = 2
        self.measured[0]["closed"] = False
        with self.assertRaisesRegex(RuntimeError, "body invalid"):
            self.state()

    @patch("cad_model_build.model_probe.query")
    def test_local_bore_check_rejects_moved_bore_with_unchanged_volume(self, query):
        expected = [{"axis": "z", "point_mm": [1, 2, 0], "radius_mm": 0.5}]
        query.return_value = {"faces": [{"cylinder": {"axis": [0, 0, 1],
                              "origin": [1, 2, 0], "radius": 0.5}}]}
        self.state().part("Board").require_bores(expected)
        query.return_value["faces"][0]["cylinder"]["origin"][0] = 1.5
        with self.assertRaisesRegex(RuntimeError, "Expected local cylinder axis"):
            self.state().part("Board").require_bores(expected)
