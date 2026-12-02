import unittest

from cad_model_build.parameter_verification import verify_hole_centers


class HoleVerificationTests(unittest.TestCase):
    def test_native_centers(self):
        faces = [{"cylinder": {"radius": 4, "origin": [x, y, 0]}}
                 for x in (-35, 35) for y in (-15, 15)]
        expected = {"radius_mm": 4, "centers": [[-35, -15], [-35, 15], [35, -15], [35, 15]]}
        self.assertEqual(verify_hole_centers(faces, expected, 0.0001), expected["centers"])
        with self.assertRaisesRegex(RuntimeError, "Expected bore centers"):
            verify_hole_centers(faces[:-1], expected, 0.0001)
