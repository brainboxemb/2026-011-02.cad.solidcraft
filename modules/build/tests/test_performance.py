import unittest

from cad_model_build.performance import ModelProfile, native_command, phase


class PerformanceTests(unittest.TestCase):
    def test_scoped_counts_and_inclusive_times(self):
        first = ModelProfile()
        second = ModelProfile()
        with first.activate():
            with phase("verify"):
                for _ in range(2):
                    with native_command("view.pick", items=2):
                        pass
            with second.activate():
                with native_command("view.pick"):
                    pass
            with native_command("model.faces"):
                pass
        with native_command("outside"):
            pass
        self.assertEqual(first.commands["view.pick"]["count"], 2)
        self.assertEqual(first.commands["view.pick"]["items"], 4)
        self.assertEqual(second.commands["view.pick"]["count"], 1)
        self.assertEqual(first.phases["verify"]["count"], 1)
        self.assertGreaterEqual(first.phases["verify"]["elapsed_seconds"],
                                first.commands["view.pick"]["elapsed_seconds"])
        self.assertNotIn("outside", first.commands)
        self.assertNotIn("model.faces", second.commands)

    def test_failure_is_counted_and_propagates(self):
        profile = ModelProfile()
        with self.assertRaisesRegex(RuntimeError, "native failed"):
            with profile.activate(), phase("verify"), native_command("view.pick"):
                raise RuntimeError("native failed")
        self.assertEqual(profile.commands["view.pick"]["failures"], 1)
        self.assertEqual(profile.phases["verify"]["failures"], 1)
        self.assertGreaterEqual(profile.commands["view.pick"]["elapsed_seconds"], 0)
