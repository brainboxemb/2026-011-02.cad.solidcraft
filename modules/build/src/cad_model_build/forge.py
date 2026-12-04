"""Prepare released Forge or one exact qualification commit and compile models."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

from .config import ForgePin


def install_url(repository: str, version: str, subdirectory: str | None = "cadlib") -> str:
    """Build a VCS install URL; a root package requires no subdirectory."""
    url = f"git+https://github.com/{repository}.git@{version}"
    return f"{url}#subdirectory={subdirectory}" if subdirectory else url


def build_wheel(
    pin: ForgePin,
    wheel_dir: Path,
    *,
    qualification_ref: str | None = None,
) -> Path:
    wheel_dir.mkdir(parents=True, exist_ok=True)
    source_ref = qualification_ref or pin.version
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--disable-pip-version-check",
            "--no-deps",
            "--wheel-dir",
            str(wheel_dir),
            install_url(pin.repository, source_ref, None if pin.snapshot else "cadlib"),
        ],
        check=True,
    )
    distribution = "forge_dev" if pin.snapshot else "scpf"
    wheels = tuple(wheel_dir.glob(f"{distribution}-*.whl"))
    if len(wheels) != 1:
        raise RuntimeError(f"expected one Forge wheel, found {len(wheels)}")
    return wheels[0]


def _pythonpath(wheel: Path) -> str:
    previous = os.environ.get("PYTHONPATH", "")
    return str(wheel) + (os.pathsep + previous if previous else "")


def tested_solidcraft_version(wheel: Path) -> str:
    env = dict(os.environ)
    env["PYTHONPATH"] = _pythonpath(wheel)
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "from scpf.version import TESTED_SOLIDCRAFT_VERSION; "
                "print(TESTED_SOLIDCRAFT_VERSION)"
            ),
        ],
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    value = result.stdout.strip()
    if not value:
        raise RuntimeError("Forge reported no tested SolidCraft version")
    return value


def _drawing_artifacts(document: dict, commands_path: str) -> list[dict]:
    artifacts = document.get("artifacts", {})
    if artifacts is None:
        return []
    if not isinstance(artifacts, dict):
        raise RuntimeError("Forge artifacts must be an object")
    drawings = artifacts.get("drawings", [])
    if not isinstance(drawings, list):
        raise RuntimeError("Forge drawing artifacts must be a list")

    base = Path(commands_path).parent
    projected = []
    seen: set[str] = set()
    required = {"name", "drawing", "pdf"}
    advanced = {"sheet", "png", "inspect"}
    for index, item in enumerate(drawings):
        if not isinstance(item, dict) or not required.issubset(item):
            raise RuntimeError(f"invalid Forge drawing artifact at index {index}")
        name = item["name"]
        variable = item["drawing"]
        pdf = item["pdf"]
        if not isinstance(pdf, str):
            raise RuntimeError(f"invalid Forge drawing artifact at index {index}")
        relative = Path(pdf)
        if (
            not isinstance(name, str)
            or not name.strip()
            or not isinstance(variable, str)
            or not variable.startswith("$")
            or relative.is_absolute()
            or ".." in relative.parts
            or relative.suffix.lower() != ".pdf"
            or not relative.parts
            or relative.parts[0] != "drawings"
        ):
            raise RuntimeError(f"invalid Forge drawing artifact at index {index}")

        row = {
            "name": name.strip(),
            "drawing": variable,
            "path": (base / relative).as_posix(),
        }
        artifact_paths = [row["path"]]

        if any(key in item for key in advanced):
            if not advanced.issubset(item):
                raise RuntimeError(
                    f"invalid Forge drawing artifact at index {index}"
                )
            sheet = item["sheet"]
            png = item["png"]
            inspect = item["inspect"]
            if (
                not isinstance(sheet, str)
                or not sheet.startswith("$")
                or not isinstance(png, str)
                or not isinstance(inspect, str)
            ):
                raise RuntimeError(
                    f"invalid Forge drawing artifact at index {index}"
                )
            preview = Path(png)
            inspection = Path(inspect)
            if (
                preview.is_absolute()
                or inspection.is_absolute()
                or ".." in preview.parts
                or ".." in inspection.parts
                or preview.suffix.lower() != ".png"
                or inspection.suffix.lower() != ".json"
                or relative.with_suffix(".png") != preview
                or relative.with_suffix(".json") != inspection
                or not preview.parts
                or preview.parts[0] != "drawings"
                or not inspection.parts
                or inspection.parts[0] != "drawings"
            ):
                raise RuntimeError(
                    f"invalid Forge drawing artifact at index {index}"
                )
            row.update(
                {
                    "sheet": sheet,
                    "preview": (base / preview).as_posix(),
                    "inspect": (base / inspection).as_posix(),
                }
            )
            artifact_paths.extend((row["preview"], row["inspect"]))
            orientation = item.get("orientation")
            if orientation is not None:
                if not isinstance(orientation, str) or not orientation.startswith("$"):
                    raise RuntimeError(
                        f"invalid Forge drawing artifact at index {index}"
                    )
                row["orientation"] = orientation

        for path in artifact_paths:
            if path in seen:
                raise RuntimeError(f"duplicate Forge drawing artifact: {path}")
            seen.add(path)
        projected.append(row)
    return projected

def compile_plan(*, repo: Path, output_root: Path, plan: dict, wheel: Path) -> None:
    env = dict(os.environ)
    env["PYTHONPATH"] = _pythonpath(wheel)

    for row in plan["models"]:
        source = repo / row["source"]
        target = output_root / row["commands"]
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                sys.executable,
                "-m",
                "scpf",
                str(source),
                "--out",
                str(target),
            ],
            cwd=repo,
            env=env,
            check=True,
        )
        if not target.is_file() or target.stat().st_size == 0:
            raise RuntimeError(f"Forge produced no output: {target}")
        document = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(document, dict):
            raise RuntimeError(f"Forge produced invalid command document: {target}")
        row["drawings"] = _drawing_artifacts(document, row["commands"])
