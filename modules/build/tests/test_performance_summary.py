import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from cad_model_build.performance_summary import render


class PerformanceSummaryTests(unittest.TestCase):
    def test_missing_reports_are_not_treated_as_successful_native_evidence(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(render(Path(tmp)), "")

    def test_summary_separates_wall_time_and_rpc_totals(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            scope = root / "exp"
            scope.mkdir()
            native = {"status": "passed", "source_sha": "abc", "elapsed_seconds": 4,
                      "workers": [{}, {}], "models": [
                {"id": "box", "elapsed_seconds": 5, "direct_rpc": {
                    "view.pick": {"count": 2, "items": 8, "elapsed_seconds": 0.5}}}]}
            host = {"status": "passed", "elapsed_seconds": 10,
                    "phases": {"docker_pull": {"elapsed_seconds": 2}}}
            for name, report in (("performance.json", native),
                                 ("host-performance.json", host),
                                 ("native-batch-sessions.json", {"process_starts": [{}, {}]})):
                (scope / name).write_text(json.dumps(report), encoding="utf-8")
            text = render(root)
            self.assertIn("wall time: **4.00 s**", text)
            self.assertIn("workers: **2**", text)
            self.assertIn("| box | 5.00 | 0 | 2 | 8 | 0 |", text)
            self.assertIn("| docker_pull | 2.00 |", text)
            self.assertIn("| view.pick | 2 | 0.50 |", text)

    def test_host_failure_without_native_report_is_visible(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            scope = root / "exp"
            scope.mkdir()
            (scope / "host-performance.json").write_text(json.dumps({
                "status": "failed", "elapsed_seconds": 1, "phases": {}}))
            self.assertIn("Host status: **failed**", render(root))
