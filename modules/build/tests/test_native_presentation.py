import base64
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from cad_model_build.snapshot_batch import SnapshotBatch, supports_snapshot_camera


class NativePresentationTests(unittest.TestCase):
    def setUp(self):
        self.png = b"\x89PNG\r\n\x1a\n" + b"\0" * 8 + struct.pack(">II", 1280, 800)
        self.camera = {"target": [0, 0, 5], "yaw": 0, "pitch": -1.55,
                       "distance": 90, "fov": 0}

    def test_default_uses_existing_forge_screenshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "model.png"
            engine = Mock()
            engine.screenshot.side_effect = lambda path, **kwargs: path.write_bytes(self.png)
            batch = SnapshotBatch(Path(tmp))
            with patch.object(batch, "session", return_value=(engine, Mock())):
                self.assertTrue(batch.snapshot(target, None))
            engine.screenshot.assert_called_once_with(target, view="iso", width=1280,
                                                       height=800, grid=False, axes=False)
            self.assertEqual(len(batch.native_snapshots), 1)
            self.assertEqual(batch.snapshot_process_starts, [])

    def test_explicit_camera_uses_existing_native_transport(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "top.png"
            engine, backend = Mock(), Mock()
            session = backend._require_session.return_value
            session.call.return_value = {"content": [{"type": "image", "mimeType": "image/png",
                "data": base64.b64encode(self.png).decode()}]}
            batch = SnapshotBatch(Path(tmp))
            with patch.object(batch, "session", return_value=(engine, backend)):
                self.assertTrue(batch.snapshot(target, self.camera))
            session.call.assert_called_once_with("screenshot", {"camera": self.camera,
                "width": 1280, "height": 800, "grid": False, "axes": False})
            self.assertEqual(target.read_bytes(), self.png)
            engine.screenshot.assert_not_called()

    def test_unsupported_camera_is_explicit_cli_case(self):
        self.assertTrue(supports_snapshot_camera(self.camera))
        self.assertFalse(supports_snapshot_camera({"pitch": -1.55}))
        self.assertFalse(supports_snapshot_camera({**self.camera, "up": "y"}))
        batch = SnapshotBatch(Path("."))
        with patch.object(batch, "session") as session:
            self.assertFalse(batch.snapshot(Path("unused.png"), {"yaw": 1}))
        session.assert_not_called()
