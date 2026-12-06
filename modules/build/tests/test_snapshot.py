"""Check that the verification profiles select the intended native gates."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from cad_model_build.snapshot import execute_model


class SnapshotVerificationTests(unittest.TestCase):
    def execute(self, profile, *, sidecar=True, contract=True,
                fail_checks=False, required_checks=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "model.py"
            if sidecar:
                source.with_suffix(".verify.py").write_text("def test_example(model): pass\n")
            if contract:
                source.with_suffix(".expected.json").write_text(json.dumps({
                    "parameters": {}, "reference_step": {},
                    "model_checks": required_checks,
                }))
            engine, backend = Mock(), Mock(trace=[])
            engine.measure.return_value = []
            engine.load_file_model.return_value.to_dict.return_value = {}
            engine.execute.return_value.simulated = False
            batch = Mock(models=[])
            batch.session.return_value = (engine, backend)
            with (
                patch("cad_model_build.snapshot.reset_document", return_value="doc"),
                patch("cad_model_build.snapshot.verify_measurements"),
                patch("cad_model_build.snapshot.verify_current_parameters", return_value={}) as baseline,
                patch("cad_model_build.snapshot.verify_saved_parameters") as legacy,
                patch("cad_model_build.snapshot.verify_saved_reference") as reference,
                patch("cad_model_build.snapshot.verify_model_checks") as checks,
            ):
                if fail_checks:
                    checks.side_effect = RuntimeError("design assertion failed")
                execute_model(source=source, saved=root / "model.sc",
                              commands=root / "commands.json", batch=batch,
                              verification=profile)
                scope = json.loads((root / "verification-scope.json").read_text())
                return (baseline.call_count, legacy.call_count, checks.call_count,
                        reference.call_count, scope["model_checks"])

    def test_baseline_does_not_run_parameter_edit_suites(self):
        self.assertEqual(self.execute("baseline"), (1, 0, 0, 0, False))

    def test_focused_runs_model_owned_suite_without_full_checks(self):
        self.assertEqual(self.execute("focused"), (1, 0, 1, 0, True))

    def test_full_runs_both_model_owned_and_legacy_suites(self):
        self.assertEqual(self.execute("full"), (0, 1, 1, 1, True))

    def test_full_without_sidecar_preserves_legacy_checks(self):
        self.assertEqual(self.execute("full", sidecar=False), (0, 1, 0, 1, False))

    def test_full_model_owned_failure_is_not_swallowed(self):
        with self.assertRaisesRegex(RuntimeError, "design assertion failed"):
            self.execute("full", fail_checks=True)

    def test_full_sidecar_requires_independent_contract(self):
        with self.assertRaisesRegex(RuntimeError, "needs a model contract"):
            self.execute("full", contract=False)

    def test_migrated_contract_cannot_silently_lose_model_checks(self):
        for profile in ("baseline", "focused", "full"):
            with self.subTest(profile=profile):
                with self.assertRaisesRegex(RuntimeError, "requires its model-owned Python tests"):
                    self.execute(profile, sidecar=False, required_checks=True)

    def test_model_checks_declaration_must_be_boolean(self):
        with self.assertRaisesRegex(RuntimeError, "must be a boolean"):
            self.execute("full", required_checks="yes")
