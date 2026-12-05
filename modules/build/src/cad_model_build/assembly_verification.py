"""Model-owned native assembly expectations; no product-specific CI hooks."""
from collections import Counter
from math import isclose

from .snapshot_batch import query


def _near(a, b, tolerance):
    return isclose(a, b, rel_tol=0, abs_tol=tolerance)


def _frame_matches(actual, wanted, tolerance):
    return all(
        len(actual[key]) == len(wanted[key]) == 3
        and all(_near(a, b, tolerance if key == "origin" else 1e-8)
                for a, b in zip(actual[key], wanted[key], strict=True))
        for key in ("origin", "x", "y", "z")
    )


def verify_assembly(measured, tree, mass, interference, contract, *, tolerance_mm, tolerance_mm3):
    """Check independent world poses, body ownership, linked identity and contacts."""
    definitions = {c["id"]: c for c in tree["components"]}
    rows = [o for o in mass["occurrences"] if o["bodies"]]
    wanted = contract["placements"]
    if len(rows) != len(wanted):
        raise RuntimeError("Unexpected physical assembly placement count")
    if any(o.get("open_bodies_skipped", 0) or not all(b["closed"] for b in o["bodies"])
           for o in rows):
        raise RuntimeError("Expected closed bodies per physical placement")
    measured_by_name = {b["name"]: b for b in measured}
    if (len(measured_by_name) != len(measured)
            or Counter(b["name"] for b in measured) !=
            Counter(b["name"] for o in rows for b in o["bodies"])):
        raise RuntimeError("Measured bodies differ from assembly placement inventory")
    active = {o["component"] for o in rows}
    owned = {c["id"] for c in definitions.values() if c["bodies"]}
    if active != owned or any(len(definitions[o["component"]]["bodies"]) != len(o["bodies"])
                              for o in rows):
        raise RuntimeError("Unexpected direct body ownership in assembly")
    expected_names = {}
    for p in wanted:
        key = p.get("definition_key", p["definition"])
        if expected_names.setdefault(key, p["definition"]) != p["definition"]:
            raise RuntimeError("One definition key names different component types")
    if Counter(definitions[i]["name"] for i in active) != Counter(expected_names.values()):
        raise RuntimeError("Unexpected shared component definitions")
    remaining = list(rows)
    matched = []
    group_ids = {}
    labeled_paths = {}
    for p in wanted:
        matches = [o for o in remaining
                   if definitions[o["component"]]["name"] == p["definition"]
                   and ("parent_definition" not in p or definitions.get(
                       definitions[o["component"]].get("parent"), {}).get("name") == p["parent_definition"])
                   and _frame_matches(o["frame"], p["frame"], tolerance_mm)
                   and _match_bodies(o, p, measured_by_name, tolerance_mm, tolerance_mm3) is not None]
        if len(matches) != 1:
            raise RuntimeError(f"Expected one native placement for {p}, got {len(matches)}")
        row = matches[0]
        key = p.get("definition_key", p["definition"])
        if group_ids.setdefault(key, row["component"]) != row["component"]:
            raise RuntimeError(f"Expected linked placements for definition {key}")
        if "label" in p:
            if p["label"] in labeled_paths:
                raise RuntimeError("Duplicate expected placement label")
            labeled_paths[p["label"]] = tuple(row["path"])
        if p.get("no_children", False) and definitions[row["component"]].get("children"):
            raise RuntimeError("Unexpected child components in multi-body definition")
        pairs = _match_bodies(row, p, measured_by_name, tolerance_mm, tolerance_mm3)
        assert pairs is not None
        for expected, body in pairs:
            if "material" in expected:
                density = expected["density_g_cm3"]
                if (body["material"] != expected["material"]
                        or not _near(body["density_g_cm3"], density, 1e-9)
                        or not _near(body["mass_kg"], body["volume_mm3"] * density / 1e6, 1e-9)):
                    raise RuntimeError(f"Native assembly material mismatch: {body}")
            matched.append((expected, body))
        remaining.remove(row)
    if len(set(group_ids.values())) != len(group_ids):
        raise RuntimeError("Distinct expected definitions share one native component")
    if (interference["unchecked"] or interference["budget_exceeded"]
            or interference.get("truncated", False) or interference["checked"] != len(measured)):
        raise RuntimeError("Incomplete native interference check")
    contacts = list(interference["interferences"])
    for allowed in contract["contacts"]:
        if "placements" in allowed:
            pair = sorted(labeled_paths[label] for label in allowed["placements"])
            if len(pair) != 2 or pair[0] == pair[1]:
                raise RuntimeError("Contact requires two distinct physical placements")
            matches = [c for c in contacts if sorted(
                (tuple(c["a_part"]["path_ids"]), tuple(c["b_part"]["path_ids"]))) == pair
                and _near(c["volume_mm3"], allowed["volume_mm3"], tolerance_mm3)]
            count = 1
        else:
            pair = sorted(allowed["components"])
            matches = [c for c in contacts
                       if sorted((c["a_part"]["component"], c["b_part"]["component"])) == pair
                       and _near(c["volume_mm3"], allowed["volume_mm3"], tolerance_mm3)]
            count = allowed["count"]
        if len(matches) != count:
            raise RuntimeError(f"Unexpected contact count for {pair}: {len(matches)}")
        for contact in matches:
            contacts.remove(contact)
    if contacts:
        raise RuntimeError(f"Unexpected assembly interferences: {contacts}")
    identities = sorted((o["component"], o["occurrence"], tuple(o["path"])) for o in rows)
    if len(set(identities)) != len(identities):
        raise RuntimeError("Duplicate physical occurrence paths")
    return identities, matched


def observe_assembly(backend, measured, contract, *, tolerance_mm, tolerance_mm3):
    tree = query(backend, "component.list", {})
    mass = query(backend, "assembly.mass_properties", {"every_placement": True})
    interference = query(backend, "inspect.interference", {"budget_s": 120})
    identities, matched = verify_assembly(
        measured, tree, mass, interference, contract,
        tolerance_mm=tolerance_mm, tolerance_mm3=tolerance_mm3,
    )
    appearances = []
    cylinder_axes = []
    for expected, body in matched:
        if "local_cylinder_axes" in expected:
            faces = query(backend, "model.faces", {"body": body["name"]})["faces"]
            axes = verify_local_cylinder_axes(faces, expected["frame"],
                                              expected["local_cylinder_axes"], tolerance_mm)
            cylinder_axes.append({"body": body["name"], "axes": axes,
                                  "native_lines": native_cylinder_lines(faces, tolerance_mm)})
        if "color" not in expected:
            continue
        look = query(backend, "appearance.list", {"body": body["name"]})["body"]["appearance"]
        if str(look.get("color")).upper() != expected["color"].upper():
            raise RuntimeError(f"Native assembly appearance mismatch: {body['name']}")
        appearances.append({"body": body["name"], "appearance": look})
    by_body = {b["name"]: {"path": row["path"], "component": row["component"]}
               for row in mass["occurrences"] for b in row["bodies"]}
    labels = {p["label"]: by_body[body["name"]] for p, body in matched if "label" in p}
    return {"identities": identities, "components": tree, "mass": mass,
            "placement_labels": labels,
            "interference": interference, "appearances": appearances,
            "cylinder_axes": cylinder_axes,
            "body_geometry": measured}


def physical_assembly_change(before, after, *, tolerance_mm, tolerance_mm3):
    """Prove a changed native pose or solid volume, not merely a parameter value.

    Both reports must already have passed independent model-owned expectations.
    Identity changes are not physical edit evidence.
    """
    if before["identities"] != after["identities"]:
        return False

    def placements(report):
        return {(o["component"], o["occurrence"], tuple(o["path"])): o
                for o in report["mass"]["occurrences"] if o["bodies"]}

    previous, current = placements(before), placements(after)
    if previous.keys() != current.keys():
        return False
    changed = False
    for key, old in previous.items():
        new = current[key]
        old_bodies = {body["name"]: body for body in old["bodies"]}
        new_bodies = {body["name"]: body for body in new["bodies"]}
        if old_bodies.keys() != new_bodies.keys():
            return False
        changed |= not _frame_matches(new["frame"], old["frame"], tolerance_mm)
        changed |= any(not _near(new_bodies[name]["volume_mm3"], body["volume_mm3"], tolerance_mm3)
                       for name, body in old_bodies.items())
    # A directly owned detail can move without moving the entire occurrence.
    if "body_geometry" in before and "body_geometry" in after:
        old_geometry = {b["name"]: b for b in before["body_geometry"]}
        new_geometry = {b["name"]: b for b in after["body_geometry"]}
        if old_geometry.keys() != new_geometry.keys():
            return False
        changed |= any(
            not _near(a, b, tolerance_mm)
            for name, old in old_geometry.items()
            for limit in ("minimum", "maximum")
            for a, b in zip(old[limit], new_geometry[name][limit], strict=True)
        )
    # A local bore can move without changing any occurrence pose, bounds or
    # volume. Only compare independently queried native face evidence, not
    # the expected axis list (the latter might select a different subset).
    def lines(report):
        return {row["body"]: row["native_lines"]
                for row in report.get("cylinder_axes", []) if "native_lines" in row}

    old_lines, new_lines = lines(before), lines(after)
    if old_lines and old_lines.keys() == new_lines.keys():
        changed |= any(not _same_cylinder_lines(old_lines[name], new_lines[name], tolerance_mm)
                       for name in old_lines)
    return changed


def _match_bodies(row, placement, measured, tolerance_mm, tolerance_mm3):
    """Match one occurrence's directly owned bodies against independent world geometry.

    The legacy single-body placement form stays strict. Multi-body expectations
    must specify each body's world bounds and volume; no reliance on generated
    body names or authoring order is needed to identify a specific detail.
    """
    if "bodies" in placement:
        expected = placement["bodies"]
        if not expected or any(not {"minimum", "maximum", "volume_mm3"} <= p.keys() for p in expected):
            raise RuntimeError("Multi-body placement requires complete body geometry")
    else:
        expected = [placement]
    remaining = list(row["bodies"])
    if len(remaining) != len(expected):
        return None
    matched = []
    for p in expected:
        candidates = [
            body for body in remaining
            if _near(body["volume_mm3"], p["volume_mm3"], tolerance_mm3)
            and all(
                len(measured[body["name"]][limit]) == len(p[limit]) == 3
                and all(_near(a, b, tolerance_mm) for a, b in zip(
                    measured[body["name"]][limit], p[limit], strict=True))
                for limit in ("minimum", "maximum") if limit in p
            )
        ]
        if len(candidates) != 1:
            return None
        body = candidates[0]
        matched.append((p, body))
        remaining.remove(body)
    return matched


def verify_local_cylinder_axes(faces, frame, expected, tolerance):
    """Match full cylinder lines in world space, using the expected local pose.

    Axial origins may differ along the same line and split faces are allowed.
    Radius and transverse center must agree; volume cannot detect moved bores.
    """
    observed = []
    for wall in expected:
        direction = frame[wall["axis"]]
        point = tuple(frame["origin"][i] + sum(
            wall["point_mm"][j] * frame[axis][i]
            for j, axis in enumerate(("x", "y", "z"))
        ) for i in range(3))
        center = _perpendicular(point, direction)
        matches = [cylinder for face in faces if (cylinder := face.get("cylinder"))
                   and _near(cylinder["radius"], wall["radius_mm"], tolerance)
                   and _near(abs(_dot(cylinder["axis"], direction)), 1, 1e-8)
                   and all(_near(a, b, tolerance) for a, b in zip(
                       _perpendicular(cylinder["origin"], direction), center, strict=True))]
        if not matches:
            raise RuntimeError(f"Expected local cylinder axis {wall} at world {point}")
        observed.append({"axis": direction, "point_mm": point,
                         "radius_mm": wall["radius_mm"]})
    return observed


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def _perpendicular(point, direction):
    along = _dot(point, direction)
    return tuple(p - along * d for p, d in zip(point, direction, strict=True))


def _same_cylinder_line(a, b, tolerance):
    return (_near(a["radius_mm"], b["radius_mm"], tolerance)
            and all(_near(x, y, 1e-8) for x, y in zip(a["axis"], b["axis"], strict=True))
            and all(_near(x, y, tolerance) for x, y in zip(
                a["center_mm"], b["center_mm"], strict=True)))


def _same_cylinder_lines(a, b, tolerance):
    remaining = list(b)
    for line in a:
        matches = [i for i, candidate in enumerate(remaining)
                   if _same_cylinder_line(line, candidate, tolerance)]
        if len(matches) != 1:
            return False
        remaining.pop(matches[0])
    return not remaining


def native_cylinder_lines(faces, tolerance):
    """Observe all distinct cylinder lines; ignore axial origin and face splits."""
    result = []
    for face in faces:
        cylinder = face.get("cylinder")
        if not cylinder:
            continue
        direction = tuple(cylinder["axis"])
        if next(v for v in direction if abs(v) > 1e-8) < 0:
            direction = tuple(-v for v in direction)
        line = {"axis": direction,
                "center_mm": _perpendicular(cylinder["origin"], direction),
                "radius_mm": cylinder["radius"]}
        if not any(_same_cylinder_line(line, previous, tolerance) for previous in result):
            result.append(line)
    return result
