from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from cad_model_build.reference_verification import (
    reference_bytes, reference_translation, verify_comparison,
)


class ReferenceVerificationTests(unittest.TestCase):
    def test_reference_hash_and_local_path(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "model.py"
            data = b"ISO-10303-21;\n"
            source.with_name("reference.step").write_bytes(data)
            contract = {"file": "reference.step",
                        "git_blob": sha1(f"blob {len(data)}\0".encode() + data).hexdigest()}
            self.assertEqual(reference_bytes(source, contract), data)
            for override in ({"file": "../reference.step"}, {"git_blob": "bad"}):
                with self.assertRaises(RuntimeError):
                    reference_bytes(source, {**contract, **override})

    def test_reference_translation_is_explicit_and_finite(self):
        self.assertEqual(reference_translation({}), (0, 0, 0))
        self.assertEqual(reference_translation({"translation_mm": [0, 0, 26.8]}),
                         (0, 0, 26.8))
        for value in (None, [1, 2], [0, 0, True], [0, 0, "1"],
                      [0, 0, float("nan")], [0, 0, float("inf")]):
            with self.assertRaises(RuntimeError):
                reference_translation({"translation_mm": value})

    def test_comparison_fails_closed(self):
        contract = {"tolerance_mm": 0.05, "volume_tolerance_mm3": 0.05}
        report = {"identical": True, "deviation": {"max_mm": 0.01},
                  "difference": {"volume_mm3": -0.02}}
        verify_comparison(report, contract)
        for override in ({"identical": False}, {"deviation": {"max_mm": 0.051}},
                         {"difference": {"volume_mm3": -0.051}},
                         {"deviation": {"max_mm": float("nan")}}):
            with self.assertRaises(RuntimeError):
                verify_comparison({**report, **override}, contract)
