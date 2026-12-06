import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from cad_model_build.model_probe import AssemblyState, NativeModelProbe, single_body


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

    def test_single_body_rejects_missing_extra_or_open_geometry(self):
        self.assertEqual(single_body(self.measured, object(), 1e-4).size, (2, 3, 4))
        for measured in ([], self.measured * 2, [{**self.measured[0], "closed": False}]):
            with self.assertRaisesRegex(RuntimeError, "exactly one closed body"):
                single_body(measured, object(), 1e-4)

    @patch("cad_model_build.model_probe.query")
    def test_single_body_checks_actual_planar_coordinates(self, query):
        body = single_body(self.measured, object(), 1e-4)
        expected = [{"axis": "x", "interval_mm": [-1, 3], "coordinates_mm": [1]}]
        query.return_value = {"faces": [{"plane_normal": [1, 0, 0], "point": [1, 0, 0]}]}
        body.require_planar_faces(expected)
        query.return_value["faces"][0]["point"][0] = 1.5
        with self.assertRaisesRegex(RuntimeError, "Expected internal x face coordinates"):
            body.require_planar_faces(expected)

    @patch("cad_model_build.model_probe._verify_cylindrical_walls")
    def test_single_body_cylinder_contract_uses_observed_body(self, verify):
        backend = object()
        body = single_body(self.measured, backend, 1e-4)
        walls = [{"center_mm": [1, 2], "radius_mm": 0.5,
                  "z_interval_mm": [0, 4], "through": True}]
        body.require_cylindrical_walls(walls)
        verify.assert_called_once_with(backend, self.measured, walls, 1e-4)
        verify.side_effect = RuntimeError("blocked through bore")
        with self.assertRaisesRegex(RuntimeError, "blocked through bore"):
            body.require_cylindrical_walls(walls)

    @patch("cad_model_build.model_probe._parameter_table")
    @patch("cad_model_build.model_probe.query")
    @patch("cad_model_build.model_probe.reset_document")
    def test_single_body_edit_rejects_missing_native_recompute_or_restore(self, reset, query, table):
        baseline = {"size_mm": {"value": 50, "unit": "mm"}}
        table.return_value = {"user": baseline, "all": baseline}
        query.side_effect = [{}, {"errors": [], "recomputed": 0, "restored": 0}]
        engine = Mock()
        probe = NativeModelProbe(Path("model.sc"), engine, object(),
                                 {"parameters": baseline}, None)
        with self.assertRaisesRegex(RuntimeError, "Native parameter edit failed"):
            probe.edit("size_mm", 60)
        engine.measure.assert_not_called()
