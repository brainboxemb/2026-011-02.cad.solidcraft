"""Native parameter and saved-design regression checks for Forge snapshots."""
from __future__ import annotations

import json
from dataclasses import asdict
from math import hypot, isclose, pi
from pathlib import Path

from .measurements import verify_measurements
from .assembly_verification import observe_assembly, physical_assembly_change
from .performance import phase
from .snapshot_batch import SnapshotBatch, query as _query, reset_document


def verify_current_parameters(backend, measured: list[dict], contract: dict) -> dict:
    """Check current native baseline, without mutation or serialization tests."""
    report = {"parameters": _parameter_table(backend)}
    verify_table(report["parameters"], contract["parameters"],
                 contract.get("forbidden_parameters", []))
    _verify_state_geometry(backend, measured, contract, contract, "baseline", report)
    if "appearance" in contract:
        report["appearance"] = _verify_appearance(backend, measured, contract["appearance"])
    if "presentation" in contract:
        report["presentation"] = _verify_presentation(backend, measured, contract["presentation"])
    report["status"] = "passed"
    return report


def verify_saved_parameters(*, saved: Path, batch: SnapshotBatch, contract: dict,
                            evidence: Path, assembly_before: dict | None = None) -> None:
    """Open the saved design in an independent persistent verification process."""
    engine, backend = batch.session("verify")
    trace_start = len(backend.trace)
    report = {}
    try:
        with phase("verify_document_reset_open"):
            reset_document(engine, backend)
            _query(backend, "doc.open", {"path": str(saved.resolve())})
        before = [asdict(body) for body in engine.measure()]
        verify_measurements(before, contract)
        report["before"] = _parameter_table(backend)
        report["before_geometry"] = before
        verify_table(report["before"], contract["parameters"],
                     contract.get("forbidden_parameters", []))
        _verify_state_geometry(backend, before, contract, contract, "before", report)
        edits = contract.get("edits", [contract["edit"]] if "edit" in contract else [])
        expected = {name: dict(row) for name, row in contract["parameters"].items()}
        if "appearance" in contract:
            report["before_appearance"] = _verify_appearance(backend, before, contract["appearance"])
        if "presentation" in contract:
            report["before_presentation"] = _verify_presentation(backend, before, contract["presentation"])
        if "assembly" in contract:
            report["before_assembly"] = observe_assembly(
                backend, before, contract["assembly"],
                tolerance_mm=contract["tolerance_mm"],
                tolerance_mm3=contract["tolerance_mm3"],
            )
            if assembly_before is not None and report["before_assembly"]["identities"] != assembly_before["identities"]:
                raise RuntimeError("Assembly occurrence identity changed after reopen")
        report["edits"] = []
        previous_assembly = report.get("before_assembly")
        for authored_edit, reopen in zip(edits, _edited_reopen_flags(contract, edits), strict=True):
            report.pop("after_assembly_reopened", None)
            edit = expand_placement_edit(contract, authored_edit)
            zero_counter_issue = _zero_counter_issue(contract, edit)
            request, values = _edit_request(edit, expected)
            prior_table = report.get("after", report["before"])
            with phase("parameter_edit"):
                changed = _query(backend, "parameters.change", request)
            report["change"] = changed
            # Assembly contracts may observe geometry before checking counters.
            # Missing counters remain a failure unless the specific edit opts in.
            if "assembly" in contract:
                _verify_edit_request_result(changed, values, expected)
            else:
                _verify_edit_result(changed, values, expected)
            report["after"] = _parameter_table(backend)
            for name, value in values.items():
                expected[name]["value"] = value
            verify_table(report["after"], expected, contract.get("forbidden_parameters", []))
            after = [asdict(body) for body in engine.measure()]
            report["after_geometry"] = after
            try:
                verify_measurements(after, {**contract, "bodies": edit["bodies"]})
            except RuntimeError:
                before_rows, after_rows = prior_table["all"], report["after"]["all"]
                delta = {}
                for name in sorted(before_rows.keys() | after_rows.keys()):
                    previous = before_rows.get(name, {})
                    current = after_rows.get(name, {})
                    keys = ("value", "expression", "error")
                    before = {key: previous.get(key) for key in keys}
                    after_row = {key: current.get(key) for key in keys}
                    if before != after_row:
                        delta[name] = {"before": before, "after": after_row}
                print(f"Native parameter geometry mismatch delta: {json.dumps(delta)}", flush=True)
                raise
            _verify_state_geometry(backend, after, edit, contract, "after", report)
            if "appearance" in contract:
                report["after_appearance"] = _verify_appearance(backend, after, contract["appearance"])
            if "presentation" in contract:
                report["after_presentation"] = _verify_presentation(backend, after, contract["presentation"])
            if "assembly" in contract:
                report["after_assembly"] = observe_assembly(
                    backend, after, edit.get("assembly", contract["assembly"]),
                    tolerance_mm=contract["tolerance_mm"],
                    tolerance_mm3=contract["tolerance_mm3"],
                )
                if report["after_assembly"]["identities"] != report["before_assembly"]["identities"]:
                    raise RuntimeError("Assembly occurrence identity changed after parameter edit")
                observed_change = (
                    "assembly" in edit and physical_assembly_change(
                        previous_assembly, report["after_assembly"],
                        tolerance_mm=contract["tolerance_mm"],
                        tolerance_mm3=contract["tolerance_mm3"],
                    )
                )
                _verify_edit_counters(
                    changed, physical_change=bool(zero_counter_issue and observed_change),
                )
                report["after_edit_telemetry"] = {
                    "counter_discrepancy": not (changed["recomputed"] or changed.get("restored", 0)),
                    "independently_observed_physical_change": observed_change,
                    "zero_counter_issue": zero_counter_issue,
                }
                if report["after_edit_telemetry"]["counter_discrepancy"]:
                    print(f"Native edit telemetry discrepancy: {changed}", flush=True)

                previous_assembly = report["after_assembly"]
                report["after_persistence"] = "not_requested"
                if reopen:
                    # Persistence is independent of the in-memory design assertions.
                    with phase("edited_assembly_save_reopen"):
                        edit_file = evidence.with_name("assembly-edit.sc")
                        engine.save(edit_file)
                        reset_document(engine, backend)
                        _query(backend, "doc.open", {"path": str(edit_file.resolve())})
                        reopened = [asdict(body) for body in engine.measure()]
                        verify_measurements(reopened, {**contract, "bodies": edit["bodies"]})
                        verify_table(_parameter_table(backend), expected,
                                     contract.get("forbidden_parameters", []))
                        report["after_assembly_reopened"] = observe_assembly(
                            backend, reopened, edit.get("assembly", contract["assembly"]),
                            tolerance_mm=contract["tolerance_mm"],
                            tolerance_mm3=contract["tolerance_mm3"],
                        )
                        if report["after_assembly_reopened"]["identities"] != report["before_assembly"]["identities"]:
                            raise RuntimeError("Assembly occurrence identity changed after edited reopen")
                        previous_assembly = report["after_assembly_reopened"]
                        edit_file.unlink()
                    report["after_persistence"] = "passed"
            report["edits"].append({key: report[key] for key in
                ("change", "after", "after_geometry", "after_holes", "after_planar_faces", "after_cylindrical_walls", "after_conical_faces", "after_presentation", "after_appearance", "after_assembly", "after_assembly_reopened", "after_persistence", "after_edit_telemetry") if key in report})
        report["status"] = "passed"
    finally:
        evidence.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
        evidence.with_name("reopen-session.json").write_text(
            json.dumps(list(backend.trace[trace_start:]), indent=2, default=str) + "\n", encoding="utf-8")
    print(f"Native parameter verification: {json.dumps(report)}", flush=True)


def _edited_reopen_flags(contract: dict, edits: list[dict]) -> tuple[bool, ...]:
    """Default to all legacy reopens; explicit representative selections fail closed."""
    if "edited_reopen" not in contract:
        return (True,) * len(edits)
    selectors = contract["edited_reopen"]
    if "assembly" not in contract or not isinstance(selectors, list) or not selectors:
        raise RuntimeError("edited_reopen requires a nonempty assembly edit selection")
    selected = set()
    for selector in selectors:
        if not isinstance(selector, dict) or set(selector) not in ({"name", "value"}, {"changes"}):
            raise RuntimeError("edited_reopen selector must identify an exact parameter edit")
        matches = [i for i, edit in enumerate(edits)
                   if all(key in edit and edit[key] == value for key, value in selector.items())]
        if len(matches) != 1 or matches[0] in selected:
            raise RuntimeError("edited_reopen selector must match one unique edit")
        selected.add(matches[0])
    return tuple(i in selected for i in range(len(edits)))


def expand_placement_edit(contract: dict, edit: dict) -> dict:
    """Resolve named changes against one independent assembly baseline.

    Omitted placements/fields retain baseline expectations, not the preceding
    edit. An empty map restores the baseline. All native assertions still run.
    """
    if "placement_changes" not in edit:
        return edit
    changes = edit["placement_changes"]
    if ("bodies" in edit or "assembly" in edit or "assembly" not in contract
            or not isinstance(changes, dict)):
        raise RuntimeError("Invalid compact assembly edit")
    baseline = contract["assembly"]
    placements = baseline["placements"]
    body_fields = ("closed", "minimum", "maximum", "volume_mm3")
    allowed = {"minimum", "maximum", "volume_mm3", "frame",
               "origin", "local_cylinder_axes"}
    labels = [p.get("label") for p in placements]
    if (any(not isinstance(label, str) or not label for label in labels)
            or len(set(labels)) != len(labels)
            or any("bodies" in p or not set(body_fields) <= p.keys() for p in placements)):
        raise RuntimeError("Compact edits require unique single-body placement labels")
    if [{k: p[k] for k in body_fields} for p in placements] != contract["bodies"]:
        raise RuntimeError("Compact edit baseline body/placement mismatch")
    if not changes.keys() <= set(labels):
        raise RuntimeError("Unknown compact edit placement")
    expanded = []
    for p in placements:
        patch = changes.get(p["label"], {})
        if (not isinstance(patch, dict) or not patch.keys() <= allowed
                or ("origin" in patch and "frame" in patch)):
            raise RuntimeError("Invalid compact placement fields")
        row = {**p, **{k: v for k, v in patch.items() if k != "origin"}}
        if "origin" in patch:
            row["frame"] = {**p["frame"], "origin": patch["origin"]}
        expanded.append(row)
    result = {k: v for k, v in edit.items() if k != "placement_changes"}
    result["bodies"] = [{k: p[k] for k in body_fields} for p in expanded]
    result["assembly"] = {**baseline, "placements": expanded}
    return result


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


def _edit_request(edit: dict, expected: dict) -> tuple[dict, dict]:
    """Build one atomic edit request without accepting unknown user parameters.

    A row can change several coupled dimensions in one native recomputation.
    Preserve the existing single-parameter contract and request form.
    """
    if "changes" in edit:
        values = edit["changes"]
        if ("name" in edit or "value" in edit or not isinstance(values, dict)
                or not values):
            raise RuntimeError("Expected one nonempty atomic parameter change map")
        request = {"changes": dict(values)}
    else:
        values = {edit["name"]: edit["value"]}
        request = {"name": edit["name"], "expression": edit["value"]}
    if not set(values) <= set(expected):
        raise RuntimeError("Parameter edit names must be declared user parameters")
    return request, dict(values)


def _verify_edit_request_result(changed: dict, values: dict, expected: dict) -> None:
    if changed["errors"] or not any(values[name] != expected[name]["value"] for name in values):
        raise RuntimeError(f"Native parameter edit failed: {changed}")


def _zero_counter_issue(contract: dict, edit: dict) -> str | None:
    """Require an explicit, tracked exception on a fully specified assembly edit."""
    if "zero_counter_issue" not in edit:
        return None
    issue = edit["zero_counter_issue"]
    if ("assembly" not in contract or "assembly" not in edit
            or not isinstance(issue, str) or not issue.strip()):
        raise RuntimeError("Zero-counter exception requires an explicit assembly edit and issue reference")
    return issue


def _verify_edit_counters(changed: dict, *, physical_change: bool = False) -> None:
    recomputed, restored = changed["recomputed"], changed.get("restored", 0)
    if (type(recomputed) is not int or type(restored) is not int
            or min(recomputed, restored) < 0
            or (not (recomputed or restored) and not physical_change)):
        raise RuntimeError(f"Native parameter edit failed: {changed}")


def _verify_edit_result(changed: dict, values: dict, expected: dict) -> None:
    """Existing single-body gate remains strict; a cached restore is valid."""
    _verify_edit_request_result(changed, values, expected)
    _verify_edit_counters(changed)


def _parameter_table(backend) -> dict:
    table = {}
    for kind in ("user", "all"):
        response = _query(backend, "parameters.list", {"filter": kind})
        if response["cycles"]:
            raise RuntimeError(f"Native parameter cycles: {response['cycles']}")
        table[kind] = {row["name"]: row for row in response["parameters"]}
    return table


def _verify_state_geometry(backend, bodies: list[dict], expected: dict,
                           contract: dict, prefix: str, report: dict) -> None:
    """Share one face observation only within the current unchanged document."""
    checks = (
        ("holes", verify_hole_centers),
        ("cylindrical_walls", None),
        ("conical_faces", verify_conical_faces),
        ("planar_faces", verify_planar_faces),
    )
    if not any(key in expected for key, _ in checks):
        return
    if len(bodies) != 1:
        raise RuntimeError("Native face verification requires one body")
    tolerance = contract["tolerance_mm"]
    faces = _query(backend, "model.faces", {"body": bodies[0]["name"]})["faces"]
    for key, verify in checks:
        if key not in expected:
            continue
        if key == "cylindrical_walls":
            value = _verify_cylindrical_walls(
                backend, bodies, expected[key], tolerance, faces=faces)
        else:
            value = verify(faces, expected[key], tolerance)
        report[f"{prefix}_{key}"] = value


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


def _wall_frame(wall: dict) -> tuple[int, list[int], list[float]]:
    """Accept the original Z contract and explicit cardinal cylinder axes."""
    axis = {"x": 0, "y": 1, "z": 2}[wall.get("axis", "z")]
    transverse = [i for i in range(3) if i != axis]
    interval = wall.get("axial_interval_mm", wall.get("z_interval_mm"))
    return axis, transverse, interval


def _verify_cylindrical_walls(backend, bodies: list[dict], expected: list[dict],
                              tolerance: float, *, faces=None) -> list:
    """Check cylindrical surface geometry and axial clearance on one body."""
    if len(bodies) != 1:
        raise RuntimeError("Cylindrical wall verification requires one body")
    body = bodies[0]["name"]
    if faces is None:
        faces = _query(backend, "model.faces", {"body": body})["faces"]
    observed = verify_cylindrical_walls(faces, expected, tolerance)
    through = []
    rays = []
    for wall in expected:
        if not wall.get("through", False):
            continue
        axis, transverse, (low, high) = _wall_frame(wall)
        # Rays are unbounded: use only for holes whose axis is clear across
        # the entire body, not for a local bore obstructed by another arm.
        origin = [0, 0, 0]
        for i, coord in zip(transverse, wall["center_mm"], strict=True):
            origin[i] = coord
        through.append(wall)
        for axial, sign in ((high + 1, -1), (low - 1, 1)):
            point = list(origin)
            point[axis] = axial
            direction = [0, 0, 0]
            direction[axis] = sign
            rays.append({"origin": point, "dir": direction})
    if rays:
        result = _query(backend, "view.pick", {"rays": rays, "bodies": [body],
                                              "clouds": False})
        hits = result.get("hits")
        if (result.get("frame") != "rays" or result.get("warnings")
                or not isinstance(hits, list) or len(hits) != len(rays)):
            raise RuntimeError(f"Expected open through bore ray batch of {len(rays)}, got {result}")
        for index, wall in enumerate(through):
            pair = hits[2 * index:2 * index + 2]
            if pair != [None, None]:
                raise RuntimeError(f"Expected open through bore at {wall['center_mm']}, got {pair}")
    return observed


def verify_cylindrical_walls(faces: list[dict], expected: list[dict],
                             tolerance: float) -> list:
    """Check cardinal cylindrical walls, including partial and split surfaces.

    center_mm lists coordinates on the two transverse axes in XYZ order.
    sweep_deg defaults to 360; radial_direction optionally pins the angular
    midpoint of a partial cylinder. Use the direction of the transverse
    centroid rather than its magnitude: native face centroids can be sampled.
    """
    observed = []
    for wall in expected:
        radius = wall["radius_mm"]
        center = wall["center_mm"]
        axis, transverse, (low, high) = _wall_frame(wall)
        direction = [int(i == axis) for i in range(3)]
        matches = []
        for face in faces:
            cylinder = face.get("cylinder")
            if not cylinder:
                continue
            if (isclose(cylinder["radius"], radius, rel_tol=0, abs_tol=tolerance)
                    and all(isclose(cylinder["origin"][i], b, rel_tol=0, abs_tol=tolerance)
                            for i, b in zip(transverse, center, strict=True))
                    and all(isclose(a, b, rel_tol=0, abs_tol=tolerance)
                            for a, b in zip(map(abs, cylinder["axis"]),
                                            direction, strict=True))):
                matches.append(face)
        area = sum(face["area"] for face in matches)
        wanted_area = 2 * pi * radius * (high - low) * wall.get("sweep_deg", 360) / 360
        if not matches or not isclose(area, wanted_area, rel_tol=1e-7, abs_tol=0.01):
            raise RuntimeError(
                f"Expected cylindrical wall at {center}, radius {radius}, "
                f"area {wanted_area}, got {area}"
            )
        centroid = [sum(face["area"] * face["centroid"][i] for face in matches) / area
                    for i in range(3)]
        axial_center = centroid[axis]
        if not isclose(axial_center, (low + high) / 2, rel_tol=0,
                       abs_tol=wall.get("axial_centroid_tolerance_mm", tolerance)):
            raise RuntimeError(f"Incorrect cylindrical wall axial center: {axial_center}")
        if "radial_direction" in wall:
            radial = [centroid[i] - c for i, c in zip(transverse, center, strict=True)]
            length = hypot(*radial)
            if length <= tolerance or not all(
                isclose(a / length, b, rel_tol=0, abs_tol=tolerance)
                for a, b in zip(radial, wall["radial_direction"], strict=True)
            ):
                raise RuntimeError(f"Incorrect cylindrical wall angular direction: {centroid}")
        observed.append({"center_mm": center, "radius_mm": radius,
                         "axis": wall.get("axis", "z"), "area_mm2": area,
                         "axial_center_mm": axial_center, "centroid_mm": centroid})
    return observed

def verify_conical_faces(faces: list[dict], expected: list[dict],
                         tolerance: float) -> list:
    """Match cone apex, signed opening axis, half-angle and trimmed area."""
    observed = []
    for wanted in expected:
        matches = [
            face for face in faces if (cone := face.get("cone"))
            and all(isclose(a, b, rel_tol=0, abs_tol=tolerance)
                    for a, b in zip(cone["apex"], wanted["apex_mm"], strict=True))
            and all(isclose(a, b, rel_tol=0, abs_tol=tolerance)
                    for a, b in zip(cone["axis"], wanted["axis"], strict=True))
            and isclose(cone["half_angle_deg"], wanted["half_angle_deg"],
                        rel_tol=0, abs_tol=tolerance)
        ]
        area = sum(face["area"] for face in matches)
        if not matches or not isclose(area, wanted["area_mm2"],
                                      rel_tol=1e-7, abs_tol=0.01):
            raise RuntimeError(f"Expected conical surface {wanted}, got area {area}")
        observed.append({**wanted, "area_mm2": area})
    return observed


def _verify_presentation(backend, bodies: list[dict], expected: dict) -> dict:
    """Inspect saved final-body material, appearance and physical mass."""
    if len(bodies) != 1:
        raise RuntimeError("Presentation verification requires one body")
    body = bodies[0]
    response = _query(backend, "assembly.mass_properties", {"every_placement": True})
    observed = [item for occurrence in response["occurrences"]
                for item in occurrence["bodies"]]
    if len(observed) != 1 or observed[0]["name"] != body["name"]:
        raise RuntimeError("Unexpected native material body identity")
    definition = _query(backend, "material.inspect", {"material": expected["material"]})
    appearance = _query(backend, "appearance.list", {"body": body["name"]})
    look = appearance["body"]["appearance"]
    verify_presentation(body, observed[0], definition, look, expected)
    return {"body": observed[0], "definition": definition, "appearance": look}


def verify_presentation(body: dict, measured: dict, definition: dict,
                        appearance: dict, expected: dict) -> None:
    """Check independent mass from geometric volume, definition and actual display."""
    density = expected["density_g_cm3"]
    if (measured.get("material") != expected["material"]
            or definition.get("name") != expected["material"]
            or not isclose(definition["density_g_cm3"], density, rel_tol=0, abs_tol=1e-9)
            or not isclose(measured["volume_mm3"], body["volume_mm3"], rel_tol=0, abs_tol=0.01)
            or not isclose(measured["mass_kg"], body["volume_mm3"] * density / 1e6,
                           rel_tol=1e-7, abs_tol=1e-9)
            or str(appearance.get("color")).upper() != expected["color"].upper()):
        raise RuntimeError(f"Native material/mass/appearance mismatch: {measured}, {definition}, {appearance}")


def _verify_appearance(backend, bodies: list[dict], expected: dict) -> dict:
    """Verify saved display color without assigning a physical material."""
    if len(bodies) != 1:
        raise RuntimeError("Appearance verification requires one body")
    response = _query(backend, "appearance.list", {"body": bodies[0]["name"]})
    appearance = response["body"]["appearance"]
    verify_appearance(appearance, expected)
    return appearance


def verify_appearance(appearance: dict, expected: dict) -> None:
    """Reject missing or different display color independently of material."""
    if not isinstance(appearance, dict) or str(appearance.get("color")).upper() != expected["color"].upper():
        raise RuntimeError(f"Native appearance mismatch: {appearance}")
