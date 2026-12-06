import unittest
import json
from pathlib import Path
import tempfile
from unittest.mock import Mock, patch

from cad_model_build.model_probe import (
    AssemblyState, NativeModelProbe, single_body, verify_model_checks,
)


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

    @patch("cad_model_build.model_probe._parameter_table")
    @patch("cad_model_build.model_probe.query")
    @patch("cad_model_build.model_probe.reset_document")
    def test_cumulative_sequence_opens_once_and_retains_changes(self, reset, query, table):
        def rows(a, b):
            values = {"a": {"value": a, "unit": "mm"},
                      "b": {"value": b, "unit": "mm"}}
            return {"user": values, "all": values}
        table.side_effect = [rows(1, 2), rows(3, 2), rows(3, 4)]
        response = {"errors": [], "recomputed": 1, "restored": 0}
        query.side_effect = [{}, response, response]
        engine = Mock()
        engine.measure.return_value = self.measured
        probe = NativeModelProbe(Path("model.sc"), engine, object(),
                                 {"parameters": rows(1, 2)["user"], "tolerance_mm": 1e-4},
                                 None)
        with patch("cad_model_build.model_probe.asdict", side_effect=lambda row: row):
            states = list(probe.edit_sequence((("a", 3), ("b", 4))))
        self.assertEqual(len(states), 2)
        reset.assert_called_once()
        self.assertEqual([c.args[1] for c in query.call_args_list],
                         ["doc.open", "parameters.change", "parameters.change"])
        self.assertEqual(probe.edits[1]["parameters"]["user"], rows(3, 4)["user"])
        self.assertEqual(probe.edits[0]["geometry"], self.measured)
        self.assertIs(states[1].observations, probe.edits[1]["checks"])

    @patch("cad_model_build.model_probe._verify_presentation")
    @patch("cad_model_build.model_probe._verify_cylindrical_walls")
    def test_native_checks_retain_observed_evidence(self, walls, presentation):
        body = single_body(self.measured, object(), 1e-4)
        walls.return_value = [{"radius_mm": 2}]
        presentation.return_value = {"body": {"material": "MDF"}}
        body.require_cylindrical_walls([])
        body.require_presentation({"material": "MDF"})
        self.assertEqual(body.observations, [
            {"kind": "cylindrical_walls", "body": "B", "observed": [{"radius_mm": 2}]},
            {"kind": "presentation", "body": "B",
             "observed": {"body": {"material": "MDF"}}},
        ])

    def test_model_test_without_native_edit_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "model.py"
            source.with_suffix(".verify.py").write_text("def test_empty(model): pass\n")
            batch = Mock()
            batch.session.return_value = (Mock(), Mock())
            evidence = root / "model-checks.json"
            with self.assertRaisesRegex(RuntimeError, "at least one native edit"):
                verify_model_checks(saved=root / "model.sc", source=source,
                                    batch=batch, contract={"parameters": {}, "bodies": [{}]},
                                    assembly_before=None, evidence=evidence)
            report = json.loads(evidence.read_text())
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["tests"][0]["error"]["type"], "RuntimeError")
            self.assertIn("at least one native edit", report["tests"][0]["error"]["message"])

    @patch("cad_model_build.model_probe._verify_cylindrical_walls")
    @patch("cad_model_build.model_probe.query")
    def test_exact_hole_inventory_shares_face_query_and_rejects_extra_hole(self, query, verify):
        body = single_body(self.measured, object(), 1e-4)
        faces = [{"cylinder": {"radius": 1, "origin": [1, 2, 0]}}]
        query.return_value = {"faces": faces}
        verify.return_value = []
        holes = {"radius_mm": 1, "centers": [[1, 2]]}
        body.require_cylindrical_walls([], holes=holes)
        query.assert_called_once_with(body.backend, "model.faces", {"body": "B"})
        verify.assert_called_once_with(body.backend, self.measured, [], 1e-4, faces=faces)
        self.assertEqual(body.observations[0]["observed"], [[1, 2]])
        faces.append({"cylinder": {"radius": 1, "origin": [2, 2, 0]}})
        with self.assertRaisesRegex(RuntimeError, "Expected bore centers"):
            body.require_cylindrical_walls([], holes=holes)

    @patch("cad_model_build.model_probe._verify_cylindrical_walls")
    @patch("cad_model_build.model_probe.query")
    def test_countersinks_share_native_faces_and_reject_wrong_signed_axis(self, query, verify):
        body = single_body(self.measured, object(), 1e-4)
        faces = [{"cone": {"apex": [1, 2, 0], "axis": [0, 0, 1],
                          "half_angle_deg": 45}, "area": 10}]
        query.return_value = {"faces": faces}
        verify.return_value = []
        cones = [{"apex_mm": [1, 2, 0], "axis": [0, 0, 1],
                  "half_angle_deg": 45, "area_mm2": 10}]
        body.require_cylindrical_walls([], cones=cones)
        query.assert_called_once_with(body.backend, "model.faces", {"body": "B"})
        verify.assert_called_once_with(body.backend, self.measured, [], 1e-4, faces=faces)
        self.assertEqual(body.observations[0]["kind"], "conical_faces")
        faces[0]["cone"]["axis"] = [0, 0, -1]
        with self.assertRaisesRegex(RuntimeError, "Expected conical surface"):
            body.require_cylindrical_walls([], cones=cones)

    @patch("cad_model_build.model_probe._verify_appearance")
    def test_appearance_only_records_actual_color_and_propagates_mismatch(self, verify):
        body = single_body(self.measured, object(), 1e-4)
        verify.return_value = {"color": "#FFD21A"}
        expected = {"color": "#FFD21A"}
        body.require_appearance(expected)
        verify.assert_called_once_with(body.backend, self.measured, expected)
        self.assertEqual(body.observations[0]["observed"], expected)
        verify.side_effect = RuntimeError("Native appearance mismatch")
        with self.assertRaisesRegex(RuntimeError, "Native appearance mismatch"):
            body.require_appearance(expected)

    @patch("cad_model_build.model_probe._parameter_table")
    @patch("cad_model_build.model_probe.query")
    @patch("cad_model_build.model_probe.reset_document")
    def test_atomic_edit_and_restore_are_single_transactions(self, reset, query, table):
        def rows(a, b):
            values = {"a": {"value": a, "unit": "mm"},
                      "b": {"value": b, "unit": "mm"}}
            return {"user": values, "all": values}
        table.side_effect = [rows(1, 2), rows(3, 4), rows(1, 2)]
        query.side_effect = [{}, {"errors": [], "recomputed": 2, "restored": 0},
                             {"errors": [], "recomputed": 0, "restored": 2}]
        engine = Mock()
        engine.measure.return_value = self.measured
        probe = NativeModelProbe(Path("model.sc"), engine, object(),
                                 {"parameters": rows(1, 2)["user"], "tolerance_mm": 1e-4},
                                 None)
        with patch("cad_model_build.model_probe.asdict", side_effect=lambda row: row):
            states = list(probe.edit_sequence(({"a": 3, "b": 4}, {"a": 1, "b": 2})))
        self.assertEqual(len(states), 2)
        reset.assert_called_once()
        self.assertEqual([c.args[2] for c in query.call_args_list[1:]],
                         [{"changes": {"a": 3, "b": 4}}, {"changes": {"a": 1, "b": 2}}])
        self.assertEqual(probe.edits[1]["changes"], {"a": 1, "b": 2})
        self.assertEqual(probe.edits[1]["parameters"]["user"], rows(1, 2)["user"])

    @patch("cad_model_build.model_probe._parameter_table")
    @patch("cad_model_build.model_probe.query")
    @patch("cad_model_build.model_probe.reset_document")
    def test_atomic_edit_rejects_empty_unknown_and_noop_maps(self, reset, query, table):
        baseline = {"a": {"value": 1, "unit": "mm"}}
        table.return_value = {"user": baseline, "all": baseline}
        for change in ({}, {"missing": 2}, {"a": 1}):
            query.reset_mock()
            probe = NativeModelProbe(Path("model.sc"), Mock(), object(),
                                     {"parameters": baseline}, None)
            with self.assertRaises(RuntimeError):
                list(probe.edit_sequence((change,)))
            self.assertEqual([c.args[1] for c in query.call_args_list], ["doc.open"])
