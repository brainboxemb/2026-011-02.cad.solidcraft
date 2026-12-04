from math import pi, sqrt
import unittest
from unittest.mock import patch

from cad_model_build.parameter_verification import (
    _verify_cylindrical_walls, _verify_state_geometry, verify_cylindrical_walls, verify_conical_faces,
)


class CylindricalVerificationTests(unittest.TestCase):
    def setUp(self):
        self.wall = {"center_mm": [0, 0], "radius_mm": 12,
                     "z_interval_mm": [0, 26], "through": True}

    def face(self, low=0, high=26, x=0, axis=(0, 0, 1)):
        return {"cylinder": {"radius": 12, "origin": [x, 0, 0],
                             "axis": list(axis)},
                "area": 2 * pi * 12 * (high - low),
                "centroid": [0, 0, (low + high) / 2]}

    def test_full_depth_and_split_faces(self):
        for faces in ([self.face()], [self.face(0, 10), self.face(10, 26)]):
            actual = verify_cylindrical_walls(faces, [self.wall], 0.0001)
            self.assertAlmostEqual(actual[0]["axial_center_mm"], 13)

    def test_partial_depth_wrong_position_or_axis_rejected(self):
        for faces in ([self.face(0, 10)], [self.face(1, 27)],
                      [self.face(x=1)], [self.face(axis=(1, 0, 0))]):
            with self.subTest(faces=faces), self.assertRaises(RuntimeError):
                verify_cylindrical_walls(faces, [self.wall], 0.0001)

    @patch("cad_model_build.parameter_verification._query")
    def test_through_bore_requires_clear_rays_in_both_directions(self, query):
        body = [{"name": "Flange"}]
        query.side_effect = [{"faces": [self.face()]},
                             {"frame": "rays", "hits": [None, None]}]
        _verify_cylindrical_walls(None, body, [self.wall], 0.0001)
        self.assertEqual(query.call_args.args[2]["rays"], [
            {"origin": [0, 0, 27], "dir": [0, 0, -1]},
            {"origin": [0, 0, -1], "dir": [0, 0, 1]},
        ])
        for result in ({"frame": "rays", "hits": [None, {"face": 3}]},
                       {"frame": "rays", "hits": [None, None], "warnings": ["bad"]}):
            query.side_effect = [{"faces": [self.face()]}, result]
            with self.assertRaisesRegex(RuntimeError, "open through bore"):
                _verify_cylindrical_walls(None, body, [self.wall], 0.0001)

    def test_horizontal_bore_and_partial_corner(self):
        hole = {"axis": "y", "center_mm": [12.5, -13.5],
                "radius_mm": 4.25, "axial_interval_mm": [0, 5]}
        face = {"cylinder": {"radius": 4.25, "origin": [12.5, 0, -13.5],
                             "axis": [0, -1, 0]},
                "area": 2 * pi * 4.25 * 5, "centroid": [12.5, 2.5, -13.5]}
        verify_cylindrical_walls([face], [hole], 0.0001)
        with self.assertRaises(RuntimeError):
            verify_cylindrical_walls([face], [{**hole, "center_mm": [13, -13.5]}], 0.0001)
        corner = {"center_mm": [0, 0], "radius_mm": 18,
                  "axial_interval_mm": [-33, -27], "sweep_deg": 90,
                  "radial_direction": [-1 / sqrt(2), -1 / sqrt(2)]}
        curved = {"cylinder": {"radius": 18, "origin": [0, 0, 0], "axis": [0, 0, 1]},
                  "area": pi * 18 * 6 / 2, "centroid": [-36 / pi, -36 / pi, -30]}
        verify_cylindrical_walls([curved], [corner], 0.0001)
        # Native sampled centroids may differ radially, but not angularly.
        sampled = {**curved, "centroid": [-11.4216277923, -11.4216277923, -30]}
        verify_cylindrical_walls([sampled], [corner], 0.0001)
        with self.assertRaises(RuntimeError):
            verify_cylindrical_walls([{**curved, "centroid": [36 / pi, -36 / pi, -30]}],
                                     [corner], 0.0001)

    def test_explicit_sampled_axial_centroid_tolerance(self):
        wall = {**self.wall, "axial_centroid_tolerance_mm": 0.01}
        face = self.face()
        face["centroid"][2] += 0.0015
        with self.assertRaises(RuntimeError):
            verify_cylindrical_walls([face], [self.wall], 0.0001)
        verify_cylindrical_walls([face], [wall], 0.0001)
        face["centroid"][2] += 0.1
        with self.assertRaises(RuntimeError):
            verify_cylindrical_walls([face], [wall], 0.0001)

    def test_countersink_signed_axis_apex_angle_and_area(self):
        wanted = {"apex_mm": [20, 20, 0.25], "axis": [0, 0, -1],
                  "half_angle_deg": 45, "area_mm2": pi * 8 * 2.5 * sqrt(2)}
        face = {"cone": {"apex": wanted["apex_mm"], "axis": wanted["axis"],
                         "half_angle_deg": 45}, "area": wanted["area_mm2"]}
        verify_conical_faces([face], [wanted], 0.0001)
        for override in ({"apex": [20, 20, 0.5]}, {"axis": [0, 0, 1]},
                         {"half_angle_deg": 44}):
            with self.assertRaises(RuntimeError):
                verify_conical_faces([{**face, "cone": {**face["cone"], **override}}],
                                     [wanted], 0.0001)
        with self.assertRaises(RuntimeError):
            verify_conical_faces([{**face, "area": face["area"] / 2}],
                                 [wanted], 0.0001)

    @patch("cad_model_build.parameter_verification._query")
    def test_multiple_bores_use_one_ordered_batch(self, query):
        body = [{"name": "Flange"}]
        second = {**self.wall, "center_mm": [40, 0]}
        second_face = self.face(x=40)
        second_face["centroid"][0] = 40
        faces = [self.face(), second_face]
        query.side_effect = [{"faces": faces}, {"frame": "rays", "hits": [None] * 4}]
        _verify_cylindrical_walls(None, body, [self.wall, second], 0.0001)
        self.assertEqual(query.call_count, 2)
        self.assertEqual(query.call_args.args[1], "view.pick")
        self.assertEqual(query.call_args.args[2], {
            "bodies": ["Flange"], "clouds": False, "rays": [
                {"origin": [0, 0, 27], "dir": [0, 0, -1]},
                {"origin": [0, 0, -1], "dir": [0, 0, 1]},
                {"origin": [40, 0, 27], "dir": [0, 0, -1]},
                {"origin": [40, 0, -1], "dir": [0, 0, 1]},
            ],
        })
        for result in (
            {"frame": "rays", "hits": [None] * 3},
            {"frame": "rays", "hits": [None] * 5},
            {"frame": "other", "hits": [None] * 4},
            {"frame": "rays", "hits": [None] * 4, "warnings": ["bad"]},
            {"frame": "rays", "hits": [None, None, {"body": "Flange"}, None]},
        ):
            query.side_effect = [{"faces": faces}, result]
            with self.subTest(result=result), self.assertRaisesRegex(RuntimeError, "open through bore"):
                _verify_cylindrical_walls(None, body, [self.wall, second], 0.0001)
        query.side_effect = [{"faces": faces}, {
            "frame": "rays", "hits": [None, None, None, {"body": "Flange"}]}]
        with self.assertRaisesRegex(RuntimeError, r"\[40, 0\]"):
            _verify_cylindrical_walls(None, body, [self.wall, second], 0.0001)

    @patch("cad_model_build.parameter_verification._query")
    def test_face_observation_is_shared_only_within_one_state(self, query):
        body = [{"name": "Flange"}]
        wall = {**self.wall, "through": False}
        cone = {"apex_mm": [20, 20, 0], "axis": [0, 0, -1],
                "half_angle_deg": 45, "area_mm2": 10}
        face = {"cone": {"apex": cone["apex_mm"], "axis": cone["axis"],
                         "half_angle_deg": 45}, "area": 10}
        expected = {"cylindrical_walls": [wall], "conical_faces": [cone],
                    "holes": {"radius_mm": 12, "centers": [[0, 0]]}}
        query.side_effect = [{"faces": [self.face(), face]},
                             {"faces": [self.face(), {**face, "area": 11}]}]
        contract = {"tolerance_mm": 0.0001}
        report = {}
        _verify_state_geometry(None, body, expected, contract, "before", report)
        self.assertEqual(set(report), {"before_cylindrical_walls",
                                      "before_conical_faces", "before_holes"})
        query.assert_called_once_with(None, "model.faces", {"body": "Flange"})
        with self.assertRaisesRegex(RuntimeError, "Expected conical surface"):
            _verify_state_geometry(None, body, expected, contract, "after", report)
        self.assertEqual(query.call_count, 2)
        self.assertIn("after_cylindrical_walls", report)
        self.assertNotIn("after_conical_faces", report)

    @patch("cad_model_build.parameter_verification._query")
    def test_no_face_contract_does_not_query_native(self, query):
        report = {}
        _verify_state_geometry(None, [], {}, {}, "before", report)
        self.assertEqual(report, {})
        query.assert_not_called()
