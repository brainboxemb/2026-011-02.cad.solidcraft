import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cad_model_ci.__main__ import model_selection, verification_mode
from cad_model_ci.config import BuildSelection, ForgeDependency, ProjectConfig, load_build
from cad_model_ci.history import last_successful_dev_sha
from cad_model_ci.items import CadModel


class VerificationModeTests(unittest.TestCase):
    def project(self, snapshot="step0100"):
        return ProjectConfig("main", "dev", ForgeDependency("owner/forge", "pin", snapshot),
                             Path("modules"), Path("models"), Path("build"))

    def selection(self, mode=None):
        return BuildSelection("feature/test", None, None, ("build",), verification=mode)

    @patch.dict(os.environ, {"GITHUB_BASE_REF": "exp"}, clear=True)
    def test_exp_defaults_to_baseline_but_can_explicitly_request_full(self):
        self.assertEqual(verification_mode(self.project(), "feature/test", self.selection()), "baseline")
        self.assertEqual(verification_mode(self.project(), "feature/test", self.selection("full")), "full")
        self.assertEqual(verification_mode(self.project(), "exp", self.selection(), qualification=True), "full")

    @patch.dict(os.environ, {}, clear=True)
    def test_production_and_stable_remain_full(self):
        self.assertEqual(verification_mode(self.project(), "main", self.selection()), "full")
        self.assertEqual(verification_mode(self.project(None), "dev", self.selection()), "full")
        with self.assertRaises(ValueError):
            verification_mode(self.project(None), "dev", self.selection("baseline"))

    def test_explicit_work_branch_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            for mode in ("baseline", "full", "unknown"):
                (repo / "build.yml").write_text(
                    "schema: 1\nbranch: feature/test\nmodules: []\nmodels: all\ntasks: [build]\n"
                    f"verification: {mode}\n",
                    encoding="utf-8",
                )
                if mode == "unknown":
                    with self.assertRaisesRegex(ValueError, "verification must be"):
                        load_build(repo, "feature/test")
                else:
                    self.assertEqual(load_build(repo, "feature/test").verification, mode)

    @patch("cad_model_ci.history._json")
    def test_qualification_cannot_advance_incremental_build_baseline(self, get):
        common = {"status": "completed", "conclusion": "success", "event": "workflow_dispatch"}
        get.return_value = {"workflow_runs": [
            {**common, "id": 2, "display_title": "Catalog qualification newer", "head_sha": "newer"},
            {**common, "id": 1, "display_title": "CI exp", "head_sha": "published"},
        ]}
        self.assertEqual(last_successful_dev_sha(repository="owner/repo", branch="exp",
                                                 token="token", current_run_id=3,
                                                 target_sha="current"), "published")


class ExperimentalModelScopeTests(unittest.TestCase):
    def setUp(self):
        self.project = ProjectConfig(
            "main", "dev", ForgeDependency("owner/forge", "pin", "step0100"),
            Path("modules"), Path("models"), Path("build"))
        self.models = (
            CadModel("part", Path("models/part"), "forge"),
            CadModel("assembly", Path("models/assembly"), "forge",
                     dependencies=("part",)),
        )

    def scope(self, mode, branch="feature/test", *, output=None):
        return BuildSelection(branch, (), ("part",), ("build",),
                              output_scope=output, verification=mode)

    @patch.dict(os.environ, {"GITHUB_BASE_REF": "exp"}, clear=True)
    def test_explicit_focused_and_full_experimental_work_scope_is_exact(self):
        for mode in ("focused", "full"):
            with self.subTest(mode=mode):
                selection = self.scope(mode)
                self.assertIs(model_selection(self.project, selection.branch,
                                              selection, self.models), selection)

    @patch.dict(os.environ, {"GITHUB_BASE_REF": "exp"}, clear=True)
    def test_baseline_and_preview_keep_downstream_impact(self):
        for selection in (self.scope(None), self.scope("baseline"),
                          self.scope("full", output="test")):
            result = model_selection(self.project, selection.branch, selection, self.models)
            self.assertEqual(result.models, ("part", "assembly"))

    @patch.dict(os.environ, {"GITHUB_BASE_REF": "dev"}, clear=True)
    def test_production_target_keeps_downstream_impact(self):
        selection = self.scope("full")
        self.assertEqual(model_selection(self.project, selection.branch, selection,
                                         self.models).models, ("part", "assembly"))

    @patch.dict(os.environ, {}, clear=True)
    def test_permanent_exp_and_qualification_keep_downstream_impact(self):
        for branch, qualification in (("exp", False), ("feature/test", True)):
            selection = self.scope("full", branch)
            self.assertEqual(model_selection(self.project, branch, selection, self.models,
                                             qualification=qualification).models,
                             ("part", "assembly"))
