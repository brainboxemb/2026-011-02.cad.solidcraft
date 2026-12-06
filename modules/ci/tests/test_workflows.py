from pathlib import Path
import unittest


class WorkflowBoundaryTests(unittest.TestCase):
    def test_ci_workflow_runs_internal_modules_from_source(self):
        text = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("PYTHONPATH: modules/ci/src", text)
        self.assertIn("python -m cad_model_ci", text)
        self.assertNotIn("pip install -e modules/ci", text)
        self.assertNotIn("simple-box", text)
        self.assertNotIn("lib.py.solidcraft.forge", text)
        self.assertNotIn("python -m scpf", text)

    def test_pr_verify_is_read_only_and_publish_jobs_are_explicit(self):
        text = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("if: github.event_name == 'pull_request'", text)
        self.assertIn("contents: read", text)
        self.assertIn(
            "if: inputs.mode != 'qualification' && github.event_name != 'pull_request' && (github.ref_name == 'dev' || github.ref_name == 'main' || github.ref_name == 'exp')",
            text,
        )
        self.assertIn("publish-test:", text)
        self.assertIn("group: cad-test-output", text)
        self.assertIn("build/test/build-plan.json", text)
        self.assertIn("actions/upload-artifact@v7", text)
        self.assertIn("actions/download-artifact@v7", text)
        self.assertIn("--namespace test", text)
        self.assertIn("--full", text)
        self.assertIn("contents: write", text)
        self.assertIn("python -m cad_model_build.publish", text)
        self.assertIn("PYTHONPATH: modules/build/src", text)
        self.assertNotIn("cad_model_pages", text)
        self.assertNotIn("actions-hugo", text)
        self.assertNotIn("deploy-pages", text)

    def test_pr_exact_head_checkout_does_not_fetch_unused_history(self):
        text = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
        verify, remainder = text.split("  publish-test:", 1)
        self.assertIn("ref: ${{ github.event.pull_request.head.sha }}", verify)
        self.assertIn("fetch-depth: 1", verify)
        self.assertNotIn("fetch-depth: 0", verify)
        self.assertIn("fetch-depth: 0", remainder)

    def test_pages_are_dispatched_after_build_without_blocking_ci(self):
        ci = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
        pages = Path(".github/workflows/pages.yml").read_text(encoding="utf-8")
        self.assertIn("push:\n    branches: [dev, main, exp]", ci)
        self.assertIn(
            "if: inputs.mode != 'qualification' && github.event_name != 'pull_request' && (github.ref_name == 'dev' || github.ref_name == 'main' || github.ref_name == 'exp')",
            ci,
        )
        self.assertIn("actions: write", ci)
        self.assertIn("gh workflow run pages.yml --ref main", ci)
        self.assertIn("workflow_dispatch:", pages)
        self.assertNotIn("workflow_run:", pages)
        self.assertIn("peaceiris/actions-hugo@v3", pages)
        self.assertIn("python -m cad_model_pages.publish", pages)
        self.assertIn("--repo source-main", pages)
        self.assertNotIn("actions/deploy-pages", pages)
        self.assertNotIn("github-pages", pages)

    def test_qualification_has_independent_concurrency_and_no_publication(self):
        import yaml

        workflow = yaml.safe_load(Path(".github/workflows/ci.yml").read_text())
        jobs = workflow["jobs"]
        schedule = jobs["schedule-qualification"]
        qualify = jobs["qualification"]
        self.assertNotIn("needs", schedule)
        self.assertNotIn("needs", qualify)
        self.assertIn("inputs.mode != 'qualification'", jobs["build"]["if"])
        self.assertEqual(qualify["if"], "inputs.mode == 'qualification'")
        self.assertNotIn("concurrency", workflow)
        self.assertNotIn("concurrency", schedule)
        for job in ("verify", "build"):
            self.assertEqual(jobs[job]["concurrency"]["group"], "ci-${{ github.ref }}-build")
            self.assertTrue(jobs[job]["concurrency"]["cancel-in-progress"])
        self.assertEqual(qualify["concurrency"]["group"],
                         "ci-exp-qualification-${{ inputs.source_sha }}")
        self.assertFalse(qualify["concurrency"]["cancel-in-progress"])
        self.assertEqual(qualify["permissions"]["contents"], "read")
        steps = str(qualify["steps"])
        self.assertIn("python -m cad_model_ci --qualification", steps)
        self.assertIn("GITHUB_SHA", steps)
        self.assertIn("inputs.source_sha", workflow["run-name"])
        checkout = next(step for step in qualify["steps"] if step.get("uses") == "actions/checkout@v7")
        self.assertEqual(checkout["with"]["ref"], "${{ inputs.source_sha }}")
        self.assertEqual(checkout["with"]["fetch-depth"], 0)
        self.assertIn('git merge-base --is-ancestor "$SOURCE_SHA" "$GITHUB_SHA"', steps)
        self.assertIn("catalog-qualification-${{ inputs.source_sha }}", steps)
        self.assertIn("build/*/models/*/model-checks.json", steps)
        self.assertIn("--github-output", steps)
        self.assertNotIn("cad_model_build.publish", steps)
        self.assertNotIn("pages.yml", steps)

    def test_pr_retains_verification_evidence_even_after_failure(self):
        import yaml

        workflow = yaml.safe_load(Path(".github/workflows/ci.yml").read_text())
        steps = workflow["jobs"]["verify"]["steps"]
        step = next(s for s in steps if s["name"] == "Retain current PR verification evidence")
        self.assertIn("always()", step["if"])
        self.assertIn("steps.source.outputs.sha", step["with"]["name"])
        for path in ("build/*/build-plan.json", "build/*/models/*/*verification*.json",
                     "build/*/models/*/model-checks.json",
                     "build/*/models/*/reference-comparison.json"):
            self.assertIn(path, step["with"]["path"])
        self.assertEqual(step["with"]["if-no-files-found"], "warn")

    def test_workflow_actions_use_readable_release_tags(self):
        for path in Path(".github/workflows").glob("*.yml"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"uses: [^\s]+@[0-9a-f]{40}")

    def test_merge_workflow_runs_merge_policy_from_source(self):
        text = Path(".github/workflows/merge-policy.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("PYTHONPATH: modules/merge-policy/src", text)
        self.assertIn("python -m cad_model_merge_policy", text)
        self.assertNotIn("pip install -e modules/merge-policy", text)
        self.assertNotIn("tool.cad.ci", text)


if __name__ == "__main__":
    unittest.main()
