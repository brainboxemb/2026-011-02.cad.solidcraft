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
    if len(rows) != len(wanted) or len(measured) != len(wanted):
        raise RuntimeError("Unexpected physical assembly placement count")
    if any(len(o["bodies"]) != 1 or not o["bodies"][0]["closed"]
           or o.get("open_bodies_skipped", 0) for o in rows):
        raise RuntimeError("Expected one closed body per physical placement")
    if Counter(b["name"] for b in measured) != Counter(o["bodies"][0]["name"] for o in rows):
        raise RuntimeError("Measured bodies differ from assembly placement inventory")
    active = {o["component"] for o in rows}
    owned = {c["id"] for c in definitions.values() if c["bodies"]}
    if active != owned or any(len(definitions[i]["bodies"]) != 1 for i in active):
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
                   and _near(o["bodies"][0]["volume_mm3"], p["volume_mm3"], tolerance_mm3)]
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
        body = row["bodies"][0]
        if "material" in p:
            density = p["density_g_cm3"]
            if (body["material"] != p["material"]
                    or not _near(body["density_g_cm3"], density, 1e-9)
                    or not _near(body["mass_kg"], body["volume_mm3"] * density / 1e6, 1e-9)):
                raise RuntimeError(f"Native assembly material mismatch: {body}")
        matched.append((p, row))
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
    for expected, occurrence in matched:
        if "color" not in expected:
            continue
        body = occurrence["bodies"][0]
        look = query(backend, "appearance.list", {"body": body["name"]})["body"]["appearance"]
        if str(look.get("color")).upper() != expected["color"].upper():
            raise RuntimeError(f"Native assembly appearance mismatch: {body['name']}")
        appearances.append({"body": body["name"], "appearance": look})
    return {"identities": identities, "components": tree, "mass": mass,
            "interference": interference, "appearances": appearances}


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
    return any(
        not _frame_matches(current[key]["frame"], old["frame"], tolerance_mm)
        or not _near(current[key]["bodies"][0]["volume_mm3"],
                     old["bodies"][0]["volume_mm3"], tolerance_mm3)
        for key, old in previous.items()
    )
