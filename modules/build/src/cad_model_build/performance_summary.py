"""Render current build performance evidence without changing geometry gates."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path


def _load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def render(root: Path) -> str:
    """Summarize only current candidate reports, never published historical data."""
    scopes = sorted({p.parent for pattern in ("*/performance.json", "*/host-performance.json")
                     for p in root.glob(pattern)})
    if not scopes:
        return ""
    lines = ["## CAD performance", "",
             "Phase and RPC times are inclusive; in parallel, summed worker times overlap.", ""]
    for scope in scopes:
        native = _load(scope / "performance.json")
        host = _load(scope / "host-performance.json")
        sessions = _load(scope / "native-batch-sessions.json")
        lines.extend([f"### Scope: {scope.name}", ""])
        if host is not None:
            if "verification" in host:
                lines.extend([f"Verification profile: **{host['verification']}**.", ""])
            lines.extend([f"Host status: **{host['status']}**; wheel/runtime pipeline: "
                          f"**{host['elapsed_seconds']:.2f} s**.", "",
                          "| Host phase | Seconds |", "|---|---:|"])
            for name, row in host["phases"].items():
                lines.append(f"| {name} | {row['elapsed_seconds']:.2f} |")
            lines.append("")
        if native is None:
            continue
        models = native["models"]
        workers = native.get("actual_workers", len(native.get("workers", [])) or 1)
        process_count = len(sessions["process_starts"]) if sessions else "unknown"
        lines.extend([f"Native status: **{native['status']}**; wall time: "
                      f"**{native['elapsed_seconds']:.2f} s**; workers: **{workers}**; "
                      f"native sessions: **{process_count}**; variants: **{len(models)}**.", "",
                      f"Source: `{native['source_sha']}`", "",
                      "| Model | Seconds | Edits | Ray RPCs | Rays | Face RPCs |",
                      "|---|---:|---:|---:|---:|---:|"])
        totals = defaultdict(lambda: {"count": 0, "items": 0, "elapsed_seconds": 0.0})
        for model in sorted(models, key=lambda row: -row["elapsed_seconds"]):
            rpc = model["direct_rpc"]
            for name, values in rpc.items():
                for key in ("count", "items", "elapsed_seconds"):
                    totals[name][key] += values.get(key, 0)
            lines.append(f"| {model['id']} | {model['elapsed_seconds']:.2f} | "
                         f"{rpc.get('parameters.change', {}).get('count', 0)} | "
                         f"{rpc.get('view.pick', {}).get('count', 0)} | "
                         f"{rpc.get('view.pick', {}).get('items', 0)} | "
                         f"{rpc.get('model.faces', {}).get('count', 0)} |")
        lines.extend(["", "| Direct native RPC | Calls | Total seconds |",
                      "|---|---:|---:|"])
        for name, row in sorted(totals.items(), key=lambda item: -item[1]["elapsed_seconds"]):
            lines.append(f"| {name} | {row['count']} | {row['elapsed_seconds']:.2f} |")
        lines.append("")
        if native.get("environment"):
            env = native["environment"]
            lines.extend([f"CPU: {env.get('cpu_model') or 'unknown'}; affinity: "
                          f"{env.get('cpu_affinity')}; CPU limit: {env.get('cgroup_cpu_max')}.", ""])
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--github-output", type=Path, required=True)
    args = parser.parse_args(argv)
    text = render(args.root)
    with args.github_output.open("a", encoding="utf-8") as output:
        output.write(f"available={'true' if text else 'false'}\n")
    if text:
        with args.summary.open("a", encoding="utf-8") as out:
            out.write(text)
        print(text, flush=True)


if __name__ == "__main__":
    main()
