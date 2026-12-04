import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from cad_model_build.snapshot_batch import SnapshotBatch, export_model, reset_document


class SnapshotBatchTests(unittest.TestCase):
    def test_two_roles_open_once_and_close_once(self):
        class Connector:
            def __init__(self, command, workspace):
                self._process = None

            def open(self):
                self._process = types.SimpleNamespace(pid=id(self))

        class Backend:
            def __init__(self, connector):
                self.connector = connector
                self.trace = ()

        class Forge:
            def configure_backend(self, backend):
                self.backend = backend

            def __enter__(self):
                self.backend.connector.open()
                return self

            def __exit__(self, *exc):
                closed.append(self)

        closed = []
        modules = {
            "forge.backend.solidcraft": types.SimpleNamespace(
                SolidCraftConnector=Connector, SolidCraftBackend=Backend),
            "forge.forge": types.SimpleNamespace(Forge=Forge),
        }
        with patch.dict(sys.modules, modules):
            with SnapshotBatch(Path(".")) as batch:
                build = batch.session("build")
                verify = batch.session("verify")
                for _ in range(5):
                    self.assertIs(batch.session("build"), build)
                    self.assertIs(batch.session("verify"), verify)
                self.assertEqual([x["role"] for x in batch.starts], ["build", "verify"])
                self.assertNotEqual(batch.starts[0]["pid"], batch.starts[1]["pid"])
            self.assertEqual(closed, [verify[0], build[0]])

    @patch("cad_model_build.snapshot_batch.query")
    def test_reset_requires_new_empty_document(self, query):
        engine = Mock()
        engine.measure.return_value = ()
        query.side_effect = [
            {"document_id": "old"}, {}, {"document_id": "new"},
            {"parameters": [], "cycles": []},
            {"bodies": [], "params": [], "sketches": [], "selection": [],
             "timeline": [], "active_sketch": None, "path": None},
            {"active": 0, "active_path": [], "pending_moves": [],
             "components": [{"id": 0, "bodies": 0, "features": 0, "sketches": 0,
                             "construction": 0, "occurrences": [], "children": []}]},
        ]
        self.assertEqual(reset_document(engine, Mock()), "new")
        self.assertEqual(query.call_args_list[1].args[1], "file.new")

    @patch("cad_model_build.snapshot_batch.query")
    def test_reset_rejects_reused_identity(self, query):
        query.side_effect = [{"document_id": "same"}, {}, {"document_id": "same"}]
        with self.assertRaisesRegex(RuntimeError, "new document identity"):
            reset_document(Mock(), Mock())

    @patch("cad_model_build.snapshot_batch.query")
    def test_reset_rejects_body_and_parameter_leak(self, query):
        engine = Mock()
        engine.measure.return_value = ("body",)
        query.side_effect = [{"document_id": "a"}, {}, {"document_id": "b"}]
        with self.assertRaisesRegex(RuntimeError, "contains bodies"):
            reset_document(engine, Mock())
        engine.measure.return_value = ()
        query.side_effect = [
            {"document_id": "a"}, {}, {"document_id": "b"},
            {"parameters": ["old"], "cycles": []},
        ]
        with self.assertRaisesRegex(RuntimeError, "contains parameters"):
            reset_document(engine, Mock())

    @patch("cad_model_build.snapshot_batch.query")
    def test_reset_rejects_residual_sketch_or_selection(self, query):
        engine = Mock()
        engine.measure.return_value = ()
        query.side_effect = [
            {"document_id": "a"}, {}, {"document_id": "b"},
            {"parameters": [], "cycles": []},
            {"bodies": [], "params": [], "sketches": ["Sketch1"], "selection": [],
             "timeline": [], "active_sketch": None, "path": None},
        ]
        with self.assertRaisesRegex(RuntimeError, "residual design state"):
            reset_document(engine, Mock())

    @patch("cad_model_build.snapshot_batch.query")
    def test_export_uses_active_native_session_and_quality(self, query):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "model.stl"
            def write(backend, command, params):
                Path(params["path"]).write_bytes(b"native")
            query.side_effect = write
            backend = Mock()
            export_model(backend, target, format="stl", quality="fine")
            query.assert_called_once_with(backend, "file.export", {
                "path": str(target.resolve()), "format": "stl", "quality": "fine"})

    @patch("cad_model_build.snapshot_batch.query")
    def test_export_maps_chord_mm_to_native_chord(self, query):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "model.stl"
            def write(backend, command, params):
                Path(params["path"]).write_bytes(b"native")
            query.side_effect = write
            backend = Mock()
            export_model(backend, target, format="stl", chord_mm=0.04)
            query.assert_called_once_with(backend, "file.export", {
                "path": str(target.resolve()), "format": "stl", "chord": 0.04})
            with self.assertRaisesRegex(RuntimeError, "mutually exclusive"):
                export_model(backend, target, format="stl", quality="fine", chord_mm=0.04)

    @patch("cad_model_build.snapshot_batch.subprocess.run")
    def test_presentation_invocations_reported_separately(self, run):
        batch = SnapshotBatch(Path("."))
        command = ["solidcraft-cli", "snapshot", "model.sc"]
        batch.run_snapshot_cli(command, check=True)
        run.assert_called_once_with(command, check=True)
        self.assertEqual(batch.snapshot_process_starts[0]["status"], "passed")
        self.assertEqual(batch.starts, [])
