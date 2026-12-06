"""Native observation adapter for explicit model-owned development tests."""
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import runpy

from .assembly_verification import verify_local_cylinder_axes
from .parameter_verification import (
    _edit_request,
    _parameter_table,
    _verify_cylindrical_walls,
    _verify_edit_result,
    _verify_presentation,
    _verify_appearance,
    verify_conical_faces,
    verify_hole_centers,
    verify_planar_faces,
    verify_table,
)
from .snapshot_batch import query, reset_document


@dataclass
class Body:
    body: dict
    backend: object
    tolerance: float
    observations: list = field(default_factory=list, kw_only=True)

    @property
    def minimum(self):
        return self.body["minimum"]

    @property
    def maximum(self):
        return self.body["maximum"]

    @property
    def size(self):
        return tuple(b - a for a, b in zip(self.minimum, self.maximum, strict=True))

    @property
    def volume(self):
        return self.body["volume_mm3"]

    def require_planar_faces(self, expected):
        faces = query(self.backend, "model.faces", {"body": self.body["name"]})["faces"]
        observed = verify_planar_faces(faces, expected, self.tolerance)
        self._record("planar_faces", observed)

    def require_cylindrical_walls(self, expected, *, holes=None, cones=None):
        """Check cylindrical walls, clear bore axes and optional countersinks."""
        if holes is None and cones is None:
            observed = _verify_cylindrical_walls(
                self.backend, [self.body], expected, self.tolerance)
        else:
            faces = query(self.backend, "model.faces", {"body": self.body["name"]})["faces"]
            if holes is not None:
                self._record("hole_centers", verify_hole_centers(faces, holes, self.tolerance))
            observed = _verify_cylindrical_walls(
                self.backend, [self.body], expected, self.tolerance, faces=faces)
            if cones is not None:
                self._record("conical_faces", verify_conical_faces(faces, cones, self.tolerance))
        self._record("cylindrical_walls", observed)

    def require_presentation(self, expected):
        observed = _verify_presentation(self.backend, [self.body], expected)
        self._record("presentation", observed)

    def require_appearance(self, expected):
        observed = _verify_appearance(self.backend, [self.body], expected)
        self._record("appearance", observed)

    def _record(self, kind, observed):
        self.observations.append({"kind": kind, "body": self.body["name"],
                                  "observed": observed})


@dataclass
class Part(Body):
    placement: dict

    @property
    def origin(self):
        return self.placement["frame"]["origin"]

    @property
    def component(self):
        return self.placement["component"]

    def require_bores(self, expected):
        faces = query(self.backend, "model.faces", {"body": self.body["name"]})["faces"]
        observed = verify_local_cylinder_axes(
            faces, self.placement["frame"], expected, self.tolerance)
        self._record("local_cylinder_axes", observed)


def single_body(measured, backend, tolerance):
    if len(measured) != 1 or not measured[0]["closed"]:
        raise RuntimeError("Focused single-body geometry must contain exactly one closed body")
    return Body(measured[0], backend, tolerance)


class AssemblyState:
    """Resolve labels from the independently checked baseline to native paths."""

    def __init__(self, measured, mass, labels, backend, tolerance):
        by_name = {b["name"]: b for b in measured}
        rows = [r for r in mass["occurrences"] if r["bodies"]]
        by_path = {tuple(r["path"]): r for r in rows}
        if (len(by_name) != len(measured) or len(by_path) != len(rows)
                or len(labels) != len(rows) or len(rows) != len(measured)
                or set(by_path) != {tuple(v["path"]) for v in labels.values()}):
            raise RuntimeError("Focused native placement inventory changed")
        self.parts = {}
        used = set()
        for label, identity in labels.items():
            row = by_path[tuple(identity["path"])]
            if row["component"] != identity["component"] or len(row["bodies"]) != 1:
                raise RuntimeError(f"Focused native ownership changed: {label}")
            name = row["bodies"][0]["name"]
            if name in used or name not in by_name or not by_name[name]["closed"]:
                raise RuntimeError(f"Focused native body invalid: {label}")
            used.add(name)
            self.parts[label] = Part(by_name[name], backend, tolerance, row)

    def part(self, label):
        return self.parts[label]


class NativeModelProbe:
    def __init__(self, saved, engine, backend, contract, labels):
        self.saved, self.engine, self.backend = saved, engine, backend
        self.contract, self.labels = contract, labels
        self.edits = []

    def edit(self, name, value):
        """One independent native edit, starting from the saved baseline."""
        return next(self.edit_sequence(((name, value),)))

    def edit_sequence(self, changes):
        """Yield cumulative states after one native transaction per tuple or change map."""
        expected = {name: dict(row) for name, row in self.contract["parameters"].items()}
        forbidden = self.contract.get("forbidden_parameters", [])
        reset_document(self.engine, self.backend)
        query(self.backend, "doc.open", {"path": str(self.saved.resolve())})
        verify_table(_parameter_table(self.backend), expected, forbidden)
        for change in changes:
            if isinstance(change, dict):
                authored = {"changes": dict(change)}
                identity = authored
            else:
                name, value = change
                authored = {"name": name, "value": value}
                identity = {"parameter": name, "value": value}
            request, values = _edit_request(authored, expected)
            if not any(expected[name]["value"] != value for name, value in values.items()):
                raise RuntimeError(f"Focused test requires a changed native parameter: {values}")
            response = query(self.backend, "parameters.change", request)
            edit = {**identity, "native_response": response, "checks": []}
            self.edits.append(edit)
            if self.labels is None:
                _verify_edit_result(response, values, expected)
            elif response["errors"]:
                raise RuntimeError(f"Focused native edit failed: {response}")
            for name, value in values.items():
                expected[name]["value"] = value
            table = _parameter_table(self.backend)
            edit["parameters"] = table
            verify_table(table, expected, forbidden)
            measured = [asdict(b) for b in self.engine.measure()]
            edit["geometry"] = measured
            edit["body_count"] = len(measured)
            if self.labels is None:
                state = single_body(measured, self.backend, self.contract["tolerance_mm"])
                state.observations = edit["checks"]
            else:
                mass = query(self.backend, "assembly.mass_properties", {"every_placement": True})
                state = AssemblyState(measured, mass, self.labels, self.backend,
                                      self.contract["tolerance_mm"])
                for part in state.parts.values():
                    part.observations = edit["checks"]
            yield state


def verify_model_checks(*, saved: Path, source: Path, batch, contract: dict,
                        assembly_before: dict | None, evidence: Path):
    """Run explicit Python tests against saved native geometry, not model source."""
    path = source.with_suffix(".verify.py")
    if not path.is_file() or "parameters" not in contract:
        raise RuntimeError("Focused verification needs model.verify.py and native parameters")
    labels = None
    if "assembly" in contract:
        if not assembly_before or not assembly_before.get("placement_labels"):
            raise RuntimeError("Focused assembly verification needs labelled placements")
        labels = assembly_before["placement_labels"]
    elif len(contract["bodies"]) != 1:
        raise RuntimeError("Focused non-assembly verification needs one body")
    namespace = runpy.run_path(str(path))
    tests = [(name, fn) for name, fn in sorted(namespace.items())
             if name.startswith("test_") and callable(fn)]
    if not tests:
        raise RuntimeError("No focused model tests")
    engine, backend = batch.session("verify")
    probe = NativeModelProbe(saved, engine, backend, contract,
                             labels)
    report = {"profile": "focused", "status": "failed", "tests": []}
    try:
        for name, test in tests:
            start = len(probe.edits)
            row = {"name": name, "status": "failed"}
            report["tests"].append(row)
            try:
                test(probe)
                if len(probe.edits) == start:
                    raise RuntimeError("Each focused test must make at least one native edit")
                row["status"] = "passed"
            except Exception as exc:
                row["error"] = {"type": type(exc).__name__, "message": str(exc)}
                raise
            finally:
                row["edits"] = probe.edits[start:]
        report["status"] = "passed"
    finally:
        evidence.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        # Keep console output compact; the artifact contains the measured evidence.
        summary = {**report, "tests": [
            {**row, "edits": [{k: v for k, v in edit.items()
                               if k not in ("parameters", "geometry", "checks")}
                              for edit in row["edits"]]}
            for row in report["tests"]
        ]}
        print("Focused model verification: " + json.dumps(summary), flush=True)
