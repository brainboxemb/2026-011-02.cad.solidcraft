from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from cad_model_build.config import ForgePin
from cad_model_build.forge import (
    _drawing_artifacts,
    build_wheel,
    compile_plan,
    install_url,
)


class ForgeBuildTests(unittest.TestCase):
    def test_install_url_contains_release_version(self):
        version = "v0.15.0"
        self.assertIn(
            "@v0.15.0#subdirectory=cadlib",
            install_url("brainboxemb/lib.py.solidcraft.forge", version),
        )

    @patch("cad_model_build.forge.subprocess.run")
    def test_build_wheel_uses_exact_qualification_ref(self, run):
        with tempfile.TemporaryDirectory() as tmp:
            wheel_dir = Path(tmp)
            ref = "f" * 40

            def fake_run(command, **_kwargs):
                self.assertIn(
                    f"@{ref}#subdirectory=cadlib",
                    command[-1],
                )
                (wheel_dir / "scpf-0.0.0-py3-none-any.whl").write_text(
                    "",
                    encoding="utf-8",
                )

            run.side_effect = fake_run
            wheel = build_wheel(
                ForgePin(
                    "brainboxemb/lib.py.solidcraft.forge",
                    "v0.15.0",
                ),
                wheel_dir,
                qualification_ref=ref,
            )

            self.assertEqual(wheel.name, "scpf-0.0.0-py3-none-any.whl")

    @patch("cad_model_build.forge.subprocess.run")
    def test_snapshot_wheel_uses_exact_commit_and_root_package(self, run):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            ref = "a" * 40
            def fake_run(command, **_kwargs):
                self.assertEqual(command[-1], f"git+https://github.com/brainboxemb/lib.py.cad.forge.DEV.git@{ref}")
                (directory / "forge_dev-0.1.0-py3-none-any.whl").touch()
            run.side_effect = fake_run
            wheel = build_wheel(
                ForgePin("brainboxemb/lib.py.cad.forge.DEV", ref, "step0083"),
                directory,
            )
            self.assertTrue(wheel.name.startswith("forge_dev-"))

    @patch("cad_model_build.forge.subprocess.run")
    def test_dev_wheel_rejects_old_step_distribution(self, run):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)

            def fake_run(command, **_kwargs):
                (directory / "forge_dev_step0083-0.1.0-py3-none-any.whl").touch()

            run.side_effect = fake_run
            with self.assertRaisesRegex(RuntimeError, "expected one Forge wheel"):
                build_wheel(
                    ForgePin("brainboxemb/lib.py.cad.forge.DEV", "a" * 40, "step0083"),
                    directory,
                )

    def test_drawing_artifact_accepts_legacy_and_additive_metadata(self):
        legacy = {
            "artifacts": {
                "drawings": [{
                    "name": "Part",
                    "drawing": "$drawing_1",
                    "pdf": "drawings/Part.pdf",
                }]
            }
        }
        additive = {
            "artifacts": {
                "drawings": [{
                    "name": "Part",
                    "drawing": "$drawing_1",
                    "sheet": "$drawing_1_sheet",
                    "orientation": "$drawing_1_orientation",
                    "pdf": "drawings/Part.pdf",
                    "png": "drawings/Part.png",
                    "inspect": "drawings/Part.json",
                    "expected": {"orientation": "landscape"},
                }]
            }
        }
        self.assertEqual(
            _drawing_artifacts(legacy, "models/box/solidcraft.json"),
            [{
                "name": "Part",
                "drawing": "$drawing_1",
                "path": "models/box/drawings/Part.pdf",
            }],
        )
        self.assertEqual(
            _drawing_artifacts(additive, "models/box/solidcraft.json"),
            [{
                "name": "Part",
                "drawing": "$drawing_1",
                "path": "models/box/drawings/Part.pdf",
                "sheet": "$drawing_1_sheet",
                "orientation": "$drawing_1_orientation",
                "preview": "models/box/drawings/Part.png",
                "inspect": "models/box/drawings/Part.json",
            }],
        )

    @patch("cad_model_build.forge.subprocess.run")
    def test_compile_plan_writes_each_solidcraft_json(self, run):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "models" / "box" / "scpf" / "model.py"
            source.parent.mkdir(parents=True)
            source.write_text("object()\n", encoding="utf-8")
            output = root / "build" / "dev"
            wheel = root / "scpf.whl"
            wheel.write_text("", encoding="utf-8")
            plan = {
                "models": [
                    {
                        "id": "box",
                        "source": "models/box/scpf/model.py",
                        "commands": "models/box/solidcraft.json",
                    }
                ]
            }

            def fake_run(command, **kwargs):
                target = Path(command[-1])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    """{
  "commands": [{"command": "drawing.create"}],
  "artifacts": {
    "drawings": [
      {
        "name": "Box drawing",
        "drawing": "$drawing_1",
        "pdf": "drawings/Box-drawing.pdf"
      }
    ]
  }
}
""",
                    encoding="utf-8",
                )

            run.side_effect = fake_run
            compile_plan(repo=root, output_root=output, plan=plan, wheel=wheel)
            self.assertTrue((output / "models/box/solidcraft.json").is_file())
            self.assertEqual(
                plan["models"][0]["drawings"],
                [
                    {
                        "name": "Box drawing",
                        "drawing": "$drawing_1",
                        "path": "models/box/drawings/Box-drawing.pdf",
                    }
                ],
            )
            self.assertEqual(run.call_count, 1)


    def test_drawing_artifact_rejects_build_scope_escape(self):
        from cad_model_build.forge import _drawing_artifacts

        with self.assertRaisesRegex(RuntimeError, "invalid Forge drawing artifact"):
            _drawing_artifacts(
                {
                    "artifacts": {
                        "drawings": [
                            {
                                "name": "Bad",
                                "drawing": "$drawing_1",
                                "pdf": "../escape.pdf",
                            }
                        ]
                    }
                },
                "models/box/solidcraft.json",
            )

if __name__ == "__main__":
    unittest.main()
