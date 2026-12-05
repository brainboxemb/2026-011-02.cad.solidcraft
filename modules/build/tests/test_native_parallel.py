from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from cad_model_build.native_parallel import partition, validate_output_paths, validate_worker


def row(variant, owner=None, dependencies=()):
    return {"id": variant, "owner": owner or variant, "dependencies": list(dependencies),
            "commands": f"models/{variant}/commands.json",
            "native": {"sc": f"models/{variant}/model.sc"}}


class ParallelTests(unittest.TestCase):
    def test_longest_first_distributes_independent_variants(self):
        rows = [row("a", "bracket"), row("b", "bracket"), row("c"), row("d")]
        shards = partition(rows, 2, {"a": 8, "b": 7, "c": 2, "d": 3})
        self.assertEqual([[r["id"] for r in s] for s in shards], [["a", "c"], ["b", "d"]])

    def test_selected_dependencies_and_all_variants_stay_in_order(self):
        rows = [row("a1", "a"), row("a2", "a"), row("c"), row("b1", "b", ["a"]),
                row("b2", "b", ["a"]), row("d", dependencies=["parked"])]
        shards = partition(rows, 3, {})
        self.assertIn(["a1", "a2", "b1", "b2"], [[r["id"] for r in s] for s in shards])
        self.assertEqual(sorted(r["id"] for s in shards for r in s), sorted(r["id"] for r in rows))
        with self.assertRaisesRegex(ValueError, "dependency order"):
            partition(list(reversed(rows)), 2, {})

    def test_source_only_dependencies_do_not_require_same_worker(self):
        a, b = row("a"), row("b", dependencies=["a"])
        b["execution_dependencies"] = []
        shards = partition([a, b], 2, {"a": 10, "b": 10})
        self.assertEqual([[r["id"] for r in shard] for shard in shards], [["a"], ["b"]])
        b["execution_dependencies"] = ["a"]
        self.assertEqual(len(partition([a, b], 2, {})), 1)
        b["execution_dependencies"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "subset"):
            partition([a, b], 2, {})

    def test_invalid_inventory_or_weight_is_rejected(self):
        for rows, count, weights in (([row("a"), row("a")], 2, {}),
                                     ([row("a")], 0, {}),
                                     ([row("a")], 2, {"a": float("nan")})):
            with self.subTest(rows=rows, count=count), self.assertRaises(ValueError):
                partition(rows, count, weights)

    def test_output_paths_are_exclusive(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [row("a"), row("b")]
            validate_output_paths(root, rows)
            rows[1]["native"]["sc"] = rows[0]["native"]["sc"]
            with self.assertRaisesRegex(ValueError, "conflicting"):
                validate_output_paths(root, rows)

    def test_worker_must_preserve_exact_inventory_and_pin(self):
        rows = [row("a"), row("b")]
        plan = {"source_sha": "abc", "forge": {"version": "pin"},
                "solidcraft": {"version": "0.54.1"}}
        report = {"status": "passed", "version_probe_invocations": 0,
                  "models": [{"id": "a"}, {"id": "b"}],
                  "process_starts": [{"role": "build"}, {"role": "verify"}]}
        profile = {**plan, "status": "passed",
                   "models": [{"id": "a", "status": "passed"}, {"id": "b", "status": "passed"}]}
        validate_worker(report, profile, plan, rows)
        for bad in ({**report, "models": report["models"][:1]},
                    {**report, "process_starts": [{"role": "build"}, {"role": "build"}]}):
            with self.assertRaises(RuntimeError):
                validate_worker(bad, profile, plan, rows)
        with self.assertRaises(RuntimeError):
            validate_worker(report, {**profile, "source_sha": "wrong"}, plan, rows)
