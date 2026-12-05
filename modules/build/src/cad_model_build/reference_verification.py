"""Independent pinned production STEP comparison in the verification session."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from .snapshot_batch import SnapshotBatch, query, reset_document
from .performance import phase


def reference_bytes(source: Path, contract: dict) -> bytes:
    """Load only a model-local STEP reference and verify its pinned Git blob."""
    name = contract["file"]
    path = Path(name)
    if path.name != name or path.suffix.lower() not in (".step", ".stp"):
        raise RuntimeError("Reference STEP must be a model-local filename")
    data = source.with_name(name).read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if blob != contract["git_blob"]:
        raise RuntimeError("Reference STEP Git blob mismatch")
    return data


def reference_translation(contract: dict) -> tuple[float, float, float]:
    """Return an explicit, finite reference-only translation in millimetres."""
    value = contract.get("translation_mm", [0, 0, 0])
    if (not isinstance(value, list) or len(value) != 3
            or any(type(axis) not in (int, float) or not math.isfinite(axis)
                   for axis in value)):
        raise RuntimeError("Reference STEP translation must be three finite numbers")
    return tuple(value)


def verify_comparison(comparison: dict, contract: dict) -> None:
    """Reject mismatched geometry, invalid comparison or excessive difference."""
    if (comparison.get("identical") is not True
            or not 0 <= comparison["deviation"]["max_mm"] <= contract["tolerance_mm"]
            or not abs(comparison["difference"]["volume_mm3"])
            <= contract["volume_tolerance_mm3"]):
        raise RuntimeError(f"Production STEP comparison failed: {comparison}")


def _same_bounds(candidate, reference, contract):
    return all(
        len(getattr(candidate, limit)) == len(getattr(reference, limit)) == 3
        and all(math.isclose(a, b, rel_tol=0, abs_tol=contract["tolerance_mm"])
                for a, b in zip(getattr(candidate, limit),
                                getattr(reference, limit), strict=True))
        for limit in ("minimum", "maximum")
    )


def _diagnostic_reference_pairs(candidates, references, contract):
    """Observe uniquely located bodies after a strict match fails.

    These pairs are only diagnostic; a volume mismatch can never pass the
    production reference gate. Do not guess among ambiguous placements.
    """
    pairs = []
    for candidate in candidates:
        matches = [r for r in references if _same_bounds(candidate, r, contract)]
        if len(matches) != 1:
            continue
        reference = matches[0]
        if sum(_same_bounds(c, reference, contract) for c in candidates) == 1:
            pairs.append((candidate, reference))
    return pairs


def match_reference_bodies(candidates, references, contract):
    """Match closed world-space solids without relying on names or import order."""
    count = contract["body_count"]
    if type(count) is not int or count < 2:
        raise RuntimeError("Multi-body reference count must be an integer >= 2")
    if len(candidates) != count or len(references) != count:
        raise RuntimeError("Production STEP body count mismatch")
    if any(not body.closed for body in (*candidates, *references)):
        raise RuntimeError("Expected closed candidate and reference bodies")
    remaining = list(references)
    pairs = []
    for candidate in candidates:
        matches = [
            reference for reference in remaining
            if math.isclose(candidate.volume_mm3, reference.volume_mm3,
                            rel_tol=0, abs_tol=contract["volume_tolerance_mm3"])
            and all(len(getattr(candidate, limit)) == len(getattr(reference, limit)) == 3
                    and all(math.isclose(a, b, rel_tol=0,
                                         abs_tol=contract["tolerance_mm"])
                            for a, b in zip(getattr(candidate, limit),
                                            getattr(reference, limit), strict=True))
                    for limit in ("minimum", "maximum"))
        ]
        if len(matches) != 1:
            raise RuntimeError(
                f"Expected one world-space STEP match for {candidate.name}, got {len(matches)}"
            )
        reference = matches[0]
        remaining.remove(reference)
        pairs.append((candidate, reference))
    return pairs


def _verify_multi_reference(engine, backend, candidates, contract, report):
    """Require every physical body to match and compare; never merge solids."""
    count = contract["body_count"]
    if type(count) is not int or count < 2 or len(candidates) != count:
        raise RuntimeError("Unexpected candidate body count")
    names = {body.name for body in candidates}
    if len(names) != count:
        raise RuntimeError("Candidate body names are not unique")
    bodies = engine.measure()
    if len(bodies) != 2 * count or len({body.name for body in bodies}) != len(bodies):
        raise RuntimeError("Unexpected imported STEP body inventory")
    current = {body.name: body for body in bodies}
    if any(current.get(body.name) != body for body in candidates):
        raise RuntimeError("STEP import changed a candidate body")
    references = [body for body in bodies if body.name not in names]
    report["body_count"] = count
    report["pairs"] = []
    try:
        pairs = match_reference_bodies(candidates, references, contract)
    except RuntimeError as error:
        # Keep the gate strict, but expose every independently identified
        # body and comparison rather than hiding later evidence.
        report["matching_error"] = str(error)
        report["candidate_inventory"] = [asdict(body) for body in candidates]
        report["reference_inventory"] = [asdict(body) for body in references]
        pairs = _diagnostic_reference_pairs(candidates, references, contract)
    failures = []
    for candidate, reference in pairs:
        row = {"candidate": asdict(candidate), "reference": asdict(reference)}
        report["pairs"].append(row)
        with phase("reference_compare"):
            comparison = query(backend, "inspect.compare", {
                "a": candidate.name, "b": reference.name,
                "tolerance": contract["tolerance_mm"], "spacing": contract["spacing_mm"],
                "measure_regions": False,
            })
        row["comparison"] = comparison
        try:
            verify_comparison(comparison, contract)
        except RuntimeError:
            row["status"] = "failed"
            failures.append(candidate.name)
        else:
            row["status"] = "passed"
    report["passed_pairs"] = sum(row["status"] == "passed" for row in report["pairs"])
    if "matching_error" in report or failures:
        raise RuntimeError(
            f"Production STEP reference gate failed: {report['passed_pairs']}/{count} "
            f"comparisons passed; matching={report.get('matching_error')}; "
            f"failed bodies={failures}"
        )
    report["status"] = "passed"


def verify_saved_reference(*, saved: Path, source: Path, batch: SnapshotBatch,
                           contract: dict, evidence: Path) -> None:
    """Compare the default saved body in an isolated reopened native document."""
    data = reference_bytes(source, contract)
    translation = reference_translation(contract)
    engine, backend = batch.session("verify")
    trace_start = len(backend.trace)
    report = {"status": "failed", "reference_git_blob": contract["git_blob"],
              "reference_translation_mm": translation}
    try:
        with phase("reference_document_reset_open"):
            reset_document(engine, backend)
            query(backend, "doc.open", {"path": str(saved.resolve())})
        candidates = engine.measure()
        multi = "body_count" in contract
        if multi and any(translation):
            raise RuntimeError("Multi-body STEP comparison requires original world coordinates")
        if not multi:
            (candidate,) = candidates
            if not candidate.closed:
                raise RuntimeError("Expected a closed candidate")
        with TemporaryDirectory(prefix="reference-", dir=batch.workspace) as tmp:
            target = Path(tmp) / "production-reference.step"
            target.write_bytes(data)
            with phase("reference_import"):
                imported = query(backend, "file.insert_step", {
                    "path": str(target.resolve()), "name": "ProductionReference", "link": False,
                })
            if imported["content_sha256"] != hashlib.sha256(data).hexdigest():
                raise RuntimeError("Native reference import digest mismatch")
            if multi:
                _verify_multi_reference(engine, backend, candidates, contract, report)
            else:
                bodies = engine.measure()
                if len(bodies) != 2:
                    raise RuntimeError("Expected one candidate and one reference body")
                (reference,) = [body for body in bodies if body.name != candidate.name]
                if not reference.closed:
                    raise RuntimeError("Expected a closed reference")
                if not abs(candidate.volume_mm3 - reference.volume_mm3) <= contract["volume_tolerance_mm3"]:
                    raise RuntimeError("Production STEP volume mismatch")
                if any(translation):
                    query(backend, "solid.move", {
                        "bodies": [reference.name], "translate": list(translation),
                    })
                    moved = engine.measure()
                    if len(moved) != 2 or candidate not in moved:
                        raise RuntimeError("Reference translation changed the candidate")
                    (reference,) = [body for body in moved if body.name != candidate.name]
                    if not reference.closed or not abs(candidate.volume_mm3 - reference.volume_mm3) <= contract["volume_tolerance_mm3"]:
                        raise RuntimeError("Translated reference volume mismatch")
                report.update(candidate=asdict(candidate), reference=asdict(reference))
                with phase("reference_compare"):
                    comparison = query(backend, "inspect.compare", {
                        "a": candidate.name, "b": reference.name,
                        "tolerance": contract["tolerance_mm"], "spacing": contract["spacing_mm"],
                        "measure_regions": False,
                    })
                report["comparison"] = comparison
                verify_comparison(comparison, contract)
                report["status"] = "passed"
    finally:
        evidence.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        evidence.with_name("reference-comparison-session.json").write_text(
            json.dumps(list(backend.trace[trace_start:]), indent=2, default=str) + "\n",
            encoding="utf-8")
        print(f"Native production STEP comparison: {json.dumps(report)}", flush=True)
