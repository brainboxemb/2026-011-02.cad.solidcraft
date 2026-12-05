from dataclasses import dataclass
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from cad_model_build.reference_verification import (
    _verify_historical_correction, _verify_multi_reference, match_reference_bodies,
    reference_bytes, reference_translation,
    verify_comparison, verify_saved_reference,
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

    def test_multi_body_matching_uses_world_pose_not_order_or_name(self):
        @dataclass(frozen=True)
        class Body:
            name: str
            minimum: tuple
            maximum: tuple
            volume_mm3: float = 1.0
            closed: bool = True

        a = Body("left", (-2, 0, 0), (-1, 1, 1))
        b = Body("right", (1, 0, 0), (2, 1, 1))
        ra = Body("import2", a.minimum, a.maximum)
        rb = Body("import1", b.minimum, b.maximum)
        contract = {"body_count": 2, "tolerance_mm": 0.05, "volume_tolerance_mm3": 0.05}
        self.assertEqual(match_reference_bodies([a, b], [rb, ra], contract),
                         [(a, ra), (b, rb)])
        for refs in ([ra], [ra, ra], [ra, Body("wrong", b.minimum, b.maximum, 1.1)],
                     [ra, Body("open", b.minimum, b.maximum, closed=False)],
                     [ra, Body("shifted", (1.2, 0, 0), (2.2, 1, 1))]):
            with self.assertRaises(RuntimeError):
                match_reference_bodies([a, b], refs, contract)
        for count in (True, 1, 3):
            with self.assertRaises(RuntimeError):
                match_reference_bodies([a, b], [ra, rb], {**contract, "body_count": count})


    def test_reference_mismatch_reports_other_pairs_but_still_fails_gate(self):
        @dataclass(frozen=True)
        class Body:
            name: str
            minimum: tuple
            maximum: tuple
            volume_mm3: float = 1.0
            closed: bool = True

        a = Body("a", (0, 0, 0), (1, 1, 1))
        b = Body("b", (2, 0, 0), (3, 1, 1))
        ra = Body("ra", a.minimum, a.maximum, 0.8)
        rb = Body("rb", b.minimum, b.maximum)

        class Engine:
            def measure(self):
                return [a, b, ra, rb]

        contract = {"body_count": 2, "tolerance_mm": 0.05,
                    "volume_tolerance_mm3": 0.05, "spacing_mm": 0.25}
        report = {"status": "failed"}

        def compare(backend, command, params):
            different = params["a"] == "a"
            return {"identical": not different,
                    "deviation": {"max_mm": 0.2 if different else 0},
                    "difference": {"volume_mm3": 0.2 if different else 0}}

        with patch("cad_model_build.reference_verification.query", side_effect=compare):
            with self.assertRaisesRegex(RuntimeError, "1/2 comparisons passed"):
                _verify_multi_reference(Engine(), None, [a, b], contract, report)
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["passed_pairs"], 1)
        self.assertIn("matching_error", report)
        self.assertEqual([row["status"] for row in report["pairs"]], ["failed", "passed"])


    def test_historical_correction_requires_exact_missing_cut_signature(self):
        from copy import deepcopy

        correction = {"minimum": [-1, 0, 0], "maximum": [1, 1, 2],
                      "historical_volume_mm3": 4, "corrected_volume_mm3": 3,
                      "historical_deviation_mm": 1, "missing_cut_regions": 2,
                      "historical_faces": 6, "corrected_faces": 18,
                      "provenance": "source revision and independently reconstructed STEP"}
        a = {"minimum": [-1, 0, 0], "maximum": [1, 1, 2],
             "closed": True, "volume_mm3": 3}
        row = {"candidate": a, "reference": {**a, "volume_mm3": 4},
               "comparison": {"identical": False, "deviation": {"max_mm": 1},
                              "difference": {"volume_mm3": 1},
                              "only_in_a": {"regions": 0}, "only_in_b": {"regions": 2},
                              "unlisted_regions": 0, "a": {"faces": 18}, "b": {"faces": 6}}}
        contract = {"tolerance_mm": 0.05, "volume_tolerance_mm3": 0.05}
        _verify_historical_correction(row, correction, contract)
        for key, value in (("only_in_a", {"regions": 1}), ("only_in_b", {"regions": 3}),
                           ("difference", {"volume_mm3": 0.9}),
                           ("deviation", {"max_mm": 1.1}), ("unlisted_regions", 1)):
            changed = deepcopy(row)
            changed["comparison"][key] = value
            with self.assertRaises(RuntimeError):
                _verify_historical_correction(changed, correction, contract)
        with self.assertRaises(RuntimeError):
            _verify_historical_correction(row, {**correction, "historical_volume_mm3": 4.1}, contract)

    def test_source_correction_is_not_implicit_single_body_override(self):
        with self.assertRaisesRegex(RuntimeError, "explicit multi-body reference"):
            verify_saved_reference(saved=None, source=None, batch=None,
                                   contract={"source_correction": {}}, evidence=None)
