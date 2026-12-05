"""Repository scan -> plan -> Forge compile -> SolidCraft batch."""

from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
import re
import tempfile

from .config import BuildConfigError, discover_models, load_project
from .forge import build_wheel, compile_plan, tested_solidcraft_version
from .native import run_native_batch
from .performance import ModelProfile, phase, runtime_environment
from .plan import resolve_plan, write_plan


_COMMIT_SHA = re.compile(r"^[0-9a-f]{40}$")


def execute(
    *,
    repo: Path,
    namespace: str,
    selected_ids: tuple[str, ...],
    source_ref: str | None = None,
    forge_ref: str | None = None,
    verification: str = "full",
) -> Path:
    repo = repo.resolve()
    if (
        forge_ref is not None
        and not _COMMIT_SHA.fullmatch(forge_ref)
    ):
        raise BuildConfigError(
            "Forge qualification ref must be an exact 40-character "
            "lowercase commit SHA"
        )
    project = load_project(repo)
    if verification not in ("baseline", "focused", "full"):
        raise BuildConfigError("invalid verification mode")
    if verification != "full" and not project.forge.snapshot:
        raise BuildConfigError("focused/baseline verification requires Forge DEV")
    if project.forge.snapshot and forge_ref is not None:
        raise BuildConfigError("Forge DEV snapshot already pins an exact commit")
    models = discover_models(repo, project, include_disabled=True)
    plan = resolve_plan(
        repo=repo,
        project=project,
        models=models,
        selected_ids=selected_ids,
        namespace=namespace,
        source_ref=source_ref,
        forge_ref=forge_ref,
        verification=verification,
    )

    output_root = repo / project.output_root / namespace
    plan_path = write_plan(output_root, plan)
    if not plan["models"]:
        return plan_path

    profile = ModelProfile()
    started = perf_counter()
    passed = False
    try:
        with profile.activate(), tempfile.TemporaryDirectory(prefix="cad-model-forge-") as tmp:
            with phase("forge_wheel"):
                wheel = build_wheel(
                    project.forge, Path(tmp), qualification_ref=forge_ref)
            if not project.forge.snapshot:
                with phase("forge_compile"):
                    qualified = tested_solidcraft_version(wheel)
                    if qualified != project.solidcraft.version:
                        raise RuntimeError(
                            f"Forge {forge_ref or project.forge.version} qualifies "
                            f"SolidCraft {qualified}, "
                            f"but ci.yml pins {project.solidcraft.version}"
                        )
                    compile_plan(
                        repo=repo, output_root=output_root, plan=plan, wheel=wheel)
                    write_plan(output_root, plan)
            run_native_batch(
                repo=repo,
                output_root=output_root,
                plan_path=plan_path,
                forge_wheel=wheel,
                image=project.solidcraft.image,
                solidcraft_version=project.solidcraft.version,
            )
        passed = True
    finally:
        report = {
            "schema": 1, "status": "passed" if passed else "failed",
            "source_sha": plan.get("source_sha"),
            "forge": plan.get("forge"), "solidcraft": plan.get("solidcraft"),
            "verification": verification,
            "variant_count": len(plan["models"]),
            "elapsed_seconds": perf_counter() - started,
            "environment": runtime_environment(),
            "phases": profile.phases,
        }
        output_root.mkdir(parents=True, exist_ok=True)
        (output_root / "host-performance.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Host performance: {json.dumps(report)}", flush=True)

    return plan_path
