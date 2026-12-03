import unittest

from cad_model_build.parameter_verification import verify_planar_faces


class PlanarVerificationTests(unittest.TestCase):
    def test_internal_faces(self):
        faces = [
            {"plane_normal": [1, 0, 0], "point": [x, 20, 2]}
            for x in (0, 18, 18, 24, 24, 120)
        ] + [{"plane_normal": [0, 0, 1], "point": [18, 20, 4]}]
        expected = [{"axis": "x", "interval_mm": [1, 119],
                     "coordinates_mm": [18, 18, 24, 24]}]
        self.assertEqual(verify_planar_faces(faces, expected, 0.0001),
                         [{"axis": "x", "coordinates_mm": [18, 18, 24, 24]}])
        with self.assertRaisesRegex(RuntimeError, "Expected internal x"):
            verify_planar_faces(faces[:2] + faces[3:], expected, 0.0001)
        faces[1]["point"][0] = 19
        with self.assertRaisesRegex(RuntimeError, "Expected internal x"):
            verify_planar_faces(faces, expected, 0.0001)
