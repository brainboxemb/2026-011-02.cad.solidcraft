"""CLI entrypoint for project CI."""

from __future__ import annotations

import argparse
from dataclasses import replace
import os
from pathlib import Path

from .config import current_branch, full_selection, load_build, load_project
from .history import changed_paths, last_successful_dev_sha
from .items import discover_models, discover_modules, select
from .runner import execute
from .selection import changed_selection, expand_model_dependents


def _selection(repo, project, branch, modules, models):
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    base = os.environ.get("GITHUB_BASE_REF", "")

    if branch == project.stable_branch:
        return full_selection(branch)

    permanent = {
        project.stable_branch,
        project.development_branch,
        project.experimental_branch,
    }

    if (
        event == "pull_request"
        and branch in permanent
        and base in permanent
    ):
        return full_selection(branch)

    if (
        branch in {project.development_branch, project.experimental_branch}
        and event in {"push", "workflow_dispatch"}
    ):
        token = os.environ.get("GH_TOKEN", "")
        repository = os.environ.get("GITHUB_REPOSITORY", "")
        target = os.environ.get("GITHUB_SHA", "")
        run_id = os.environ.get("GITHUB_RUN_ID", "")
        if not all((token, repository, target, run_id.isdigit())):
            return full_selection(branch)

        baseline = last_successful_dev_sha(
            repository=repository,
            branch=branch,
            token=token,
            current_run_id=int(run_id),
            target_sha=target,
        )
        if baseline is None:
            return full_selection(branch)

        paths = changed_paths(repo, baseline, target)
        if paths is None:
            return full_selection(branch)

        return changed_selection(
            branch=branch,
            paths=paths,
            modules=modules,
            models=models,
        )

    return load_build(repo, branch) or full_selection(branch)


def _output_namespace(project, branch: str, selection) -> str:
    if selection.output_scope == "test":
        return "test"

    permanent = {
        project.stable_branch,
        project.development_branch,
        project.experimental_branch,
    }
    base = os.environ.get("GITHUB_BASE_REF", "").strip()
    if base in permanent:
        return base
    if branch in permanent:
        return branch
    return project.development_branch


def verification_mode(project, branch, selection, *, qualification=False):
    """Only experimental Forge DEV uses the split build/qualification policy."""
    if qualification:
        return "full"
    experimental = project.forge.snapshot and branch not in {
        project.stable_branch, project.development_branch,
    } and os.environ.get("GITHUB_BASE_REF", "") not in {
        project.stable_branch, project.development_branch,
    }
    if not experimental:
        if selection.verification in ("baseline", "focused"):
            raise ValueError("focused/baseline verification is restricted to Forge DEV exp")
        return "full"
    return selection.verification or "baseline"


def model_selection(project, branch, selection, models, *, qualification=False):
    """Honor explicit experimental verification scopes; expand normal impacts."""
    permanent = {
        project.stable_branch, project.development_branch, project.experimental_branch,
    }
    target = os.environ.get("GITHUB_BASE_REF", "").strip()
    if (not qualification and project.forge.snapshot
            and branch not in permanent
            and target in ("", project.experimental_branch)
            and selection.verification in ("focused", "full")
            and selection.output_scope is None):
        return selection
    return expand_model_dependents(selection, models)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--qualification", action="store_true",
                        help="full active catalog, independent of incremental baseline")
    args = parser.parse_args(argv)
    repo = Path.cwd()
    project = load_project(repo)
    branch = current_branch(repo)

    modules = discover_modules(repo, project)
    models = discover_models(repo, project)
    selection = model_selection(
        project, branch,
        full_selection(branch) if args.qualification else
        _selection(repo, project, branch, modules, models),
        models, qualification=args.qualification,
    )

    selection = replace(selection, verification=verification_mode(
        project, branch, selection, qualification=args.qualification))

    execute(
        repo=repo,
        project=project,
        selection=selection,
        namespace=_output_namespace(project, branch, selection),
        modules=select(modules, selection.modules),
        models=select(models, selection.models),
    )


if __name__ == "__main__":
    main()
