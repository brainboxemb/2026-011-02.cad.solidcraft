"""Native parameter and saved-design regression checks for Forge snapshots."""
from __future__ import annotations

import json
from dataclasses import asdict
from math import isclose
from pathlib import Path

from .measurements import verify_measurements


def verify_saved_parameters(*, saved: Path, workspace: Path, contract: dict,
                            evidence: Path) -> None:
    """Open the original native design in a fresh session; edit only in memory."""
    from forge.backend.solidcraft import SolidCraftBackend
    from forge.forge import Forge

    backend = SolidCraftBackend(workspace=workspace)
    engine = Forge()
    engine.configure_backend(backend)
    report = {}
    try:
        with engine:
            _query(backend, "doc.open", {"path": str(saved.resolve())})
            before = [asdict(body) for body in engine.measure()]
            verify_measurements(before, contract)
            report["before"] = _parameter_table(backend)
            report["before_geometry"] = before
            verify_table(report["before"], contract["parameters"],
                         contract.get("forbidden_parameters", []))
            if "holes" in contract:
                report["before_holes"] = _verify_holes(backend, before, contract["holes"],
                                                       contract["tolerance_mm"])
            if "planar_faces" in contract:
                report["before_planar_faces"] = _verify_planar_faces(
                    backend, before, contract["planar_faces"], contract["tolerance_mm"])
            edits = contract.get("edits", [contract["edit"]] if "edit" in contract else [])
            expected = {name: dict(row) for name, row in contract["parameters"].items()}
            report["edits"] = []
            for edit in edits:
                changed = _query(backend, "parameters.change",
                                 {"name": edit["name"], "expression": edit["value"]})
                report["change"] = changed
                if changed["errors"] or changed["recomputed"] < 1:
                    raise RuntimeError(f"Native parameter edit failed: {changed}")
                report["after"] = _parameter_table(backend)
                expected[edit["name"]]["value"] = edit["value"]
                verify_table(report["after"], expected, contract.get("forbidden_parameters", []))
                after = [asdict(body) for body in engine.measure()]
                report["after_geometry"] = after
                verify_measurements(after, {**contract, "bodies": edit["bodies"]})
                if "holes" in edit:
                    report["after_holes"] = _verify_holes(backend, after, edit["holes"],
                                                          contract["tolerance_mm"])
                if "planar_faces" in edit:
                    report["after_planar_faces"] = _verify_planar_faces(
                        backend, after, edit["planar_faces"], contract["tolerance_mm"])
                report["edits"].append({key: report[key] for key in
                    ("change", "after", "after_geometry", "after_holes", "after_planar_faces") if key in report})
            report["status"] = "passed"
    finally:
        evidence.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
        evidence.with_name("reopen-session.json").write_text(
            json.dumps(list(backend.trace), indent=2, default=str) + "\n", encoding="utf-8")
    print(f"Native parameter verification: {json.dumps(report)}", flush=True)


def verify_table(table: dict, expected: dict, forbidden: list[str]) -> None:
    """Distinguish native user parameters from ordinary feature inputs."""
    rows = table["user"]
    if set(rows) != set(expected):
        raise RuntimeError(f"Expected user parameters {sorted(expected)}, got {sorted(rows)}")
    if set(forbidden) & set(table["all"]):
        raise RuntimeError("Unexpected named derived parameters")
    for name, wanted in expected.items():
        row = rows[name]
        if (row["unit"] != wanted["unit"] or row.get("error")
                or not isclose(row["value"], wanted["value"], rel_tol=0, abs_tol=1e-8)):
            raise RuntimeError(f"Incorrect native parameter {name}: {row}")


def _parameter_table(backend) -> dict:
    table = {}
    for kind in ("user", "all"):
        response = _query(backend, "parameters.list", {"filter": kind})
        if response["cycles"]:
            raise RuntimeError(f"Native parameter cycles: {response['cycles']}")
        table[kind] = {row["name"]: row for row in response["parameters"]}
    return table


def _query(backend, command: str, params: dict) -> dict:
    # The native backend has no public document-open/parameter-query API.
    # Use the same native transport as its own save/reopen acceptance tests.
    return backend._payload(backend._require_session().call(
        "execute", {"command": command, "params": params}))


def _verify_holes(backend, bodies: list[dict], expected: dict, tolerance: float) -> list:
    """Check distinct cylindrical bore centers using actual native face geometry."""
    if len(bodies) != 1:
        raise RuntimeError("Hole position verification requires one body")
    faces = _query(backend, "model.faces", {"body": bodies[0]["name"]})["faces"]
    return verify_hole_centers(faces, expected, tolerance)


def verify_hole_centers(faces: list[dict], expected: dict, tolerance: float) -> list:
    """Match the cylindrical radius and XY axes to each expected hole center."""
    centers = []
    for face in faces:
        cylinder = face.get("cylinder")
        if cylinder and isclose(cylinder["radius"], expected["radius_mm"],
                                rel_tol=0, abs_tol=tolerance):
            xy = cylinder["origin"][:2]
            if not any(all(isclose(a, b, rel_tol=0, abs_tol=tolerance)
                           for a, b in zip(xy, existing, strict=True))
                       for existing in centers):
                centers.append(xy)
    wanted = expected["centers"]
    if len(centers) != len(wanted) or any(
        not any(all(isclose(a, b, rel_tol=0, abs_tol=tolerance)
                    for a, b in zip(point, actual, strict=True)) for actual in centers)
        for point in wanted
    ):
        raise RuntimeError(f"Expected bore centers {wanted}, got {centers}")
    return sorted(centers)


def _verify_planar_faces(backend, bodies: list[dict], expected: list[dict],
                         tolerance: float) -> list:
    """Check selected internal planar faces of the native solid."""
    if len(bodies) != 1:
        raise RuntimeError("Planar face verification requires one body")
    faces = _query(backend, "model.faces", {"body": bodies[0]["name"]})["faces"]
    return verify_planar_faces(faces, expected, tolerance)


def verify_planar_faces(faces: list[dict], expected: list[dict], tolerance: float) -> list:
    """Compare axis-normal face coordinates including multiplicity.

    The explicit interval excludes exterior walls. The contract is useful
    for repeated rectangular through openings whose volume alone cannot
    distinguish their positions.
    """
    observed = []
    for group in expected:
        axis = {"x": 0, "y": 1, "z": 2}[group["axis"]]
        low, high = group["interval_mm"]
        coords = sorted(
            face["point"][axis]
            for face in faces
            if face.get("plane_normal") is not None
            and isclose(abs(face["plane_normal"][axis]), 1,
                        rel_tol=0, abs_tol=tolerance)
            and low + tolerance < face["point"][axis] < high - tolerance
        )
        wanted = sorted(group["coordinates_mm"])
        if len(coords) != len(wanted) or any(
            not isclose(a, b, rel_tol=0, abs_tol=tolerance)
            for a, b in zip(coords, wanted)
        ):
            raise RuntimeError(
                f"Expected internal {group['axis']} face coordinates {wanted}, got {coords}"
            )
        observed.append({"axis": group["axis"], "coordinates_mm": coords})
    return observed
