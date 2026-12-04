"""Independent retained Corner source replay, never imported by the Forge model.

Numeric source coordinates and original operation order; exact native lofts
and radial source cuts. Optional reference marks are excluded for the plain
production variant. Large panel-pin suppression is evaluated separately.
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import re

from cad_model_build.snapshot_batch import SnapshotBatch, query, reset_document

DOCUMENTED_UPLOAD_SHA256 = "94d64ddeab1e1f3acce5840fc634c7233b1704c25f2e0fea4c509a215fbf4456"
SOURCE_GIT_BLOB = "a33efc1531e6e14116bd667f584ff9bb5659c0a7"
SOURCE = (Path(__file__).resolve().parents[2] / "hub75_frame_coupler"
          / "reference/hub75-screen-2panel-couplers.json")
OPERATIONS = {90: (93, 103, 106, 124, 126, 128),
              94: (97, 107, 110, 130, 132, 134)}
PROFILES = {i: 1 for i in (92, 96, 104, 105, 108, 109, 123, 125, 127, 129, 131, 133, 135)}
ROWS = {
    "small-plain": (60, 2, 2, 4, False),
    "medium-plain": (80, 4, 3, 6, False),
    "large-plain": (100, 6, 4, 10, False),
    "large-configured": (100, 6, 4, 10, True),
}
UNIT = re.compile(r"(?<=\d)\s+(?:mm|deg)\b")


class NumericSource:
    """Evaluate only the retained numeric expressions, independent of Forge."""

    def __init__(self, source, values, component):
        self.component = component
        self.expressions = {p["name"]: p["expr"] for p in source["params"]}
        self.values = dict(values)
        self.active = set()
        self.features = {f["id"]: f for f in source["features"]}

    def name(self, key):
        if key not in self.values:
            if key in self.active:
                raise ValueError(f"source parameter cycle: {key}")
            self.active.add(key)
            try:
                self.values[key] = self.number(self.expressions[key])
            finally:
                self.active.remove(key)
        return self.values[key]

    def number(self, expression):
        if type(expression) in (float, int):
            return expression
        node = ast.parse(UNIT.sub("", expression).replace("^", "**"), mode="eval").body
        return self._visit(node)

    def _visit(self, node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.Name):
            return self.name(node.id)
        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.USub):
                return -self._visit(node.operand)
            if isinstance(node.op, ast.UAdd):
                return self._visit(node.operand)
        if isinstance(node, ast.BinOp):
            a, b = self._visit(node.left), self._visit(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
            if isinstance(node.op, ast.Pow):
                return a ** b
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            funcs = {"min": min, "max": max, "sqrt": math.sqrt, "abs": abs,
                     "floor": math.floor, "round": round,
                     "atan": lambda x: math.degrees(math.atan(x))}
            return funcs[node.func.id](*(self._visit(a) for a in node.args))
        raise ValueError(f"Unsupported source expression {ast.dump(node)}")

    def world(self, point):
        x, y, z = (self.number(v) for v in point)
        return [x + self.shift_x(), y + self.name("mid_datum"), z - self.name("panel_h")]

    def shift_x(self):
        return self.name("panel_w") * (1 if self.component == 90 else -1)

    def sketch(self, backend, feature_id):
        f = self.features[feature_id]
        if f["component"] != self.component or f["type"] != "sketch":
            raise ValueError(f"Unexpected source feature {feature_id}")
        plane = f["plane"]
        if plane["type"] != "offset":
            raise ValueError("Expected source offset plane")
        kind = plane["base"]["name"]
        offset = self.number(plane["distance"])
        if kind == "XZ":
            origin = [0, offset + self.name("mid_datum"), 0]
            y_dir = [0, 0, 1]
        elif kind == "XY":
            origin = [0, 0, offset - self.name("panel_h")]
            y_dir = [0, 1, 0]
        else:
            raise ValueError(f"Unexpected source plane {kind}")
        identity = query(backend, "sketch.create", {
            "name": f"Source {feature_id}", "plane": {
                "origin": origin, "x_dir": [1, 0, 0], "y_dir": y_dir,
            }, "frame": "component",
        })["sketch"]
        s = f["sketch"]

        def point(index):
            p = s["points"][index]
            x, y = [self.number(p.get("exprs", {}).get(k, p["pos"][i]))
                    for i, k in enumerate(("x", "y"))]
            x += self.shift_x()
            return [x, -y - self.name("panel_h")] if kind == "XZ" else [
                x, y + self.name("mid_datum")]

        for index, c in enumerate(s["curves"]):
            if c.get("construction"):
                continue
            if c["type"] == "line":
                query(backend, "sketch.line", {"points": [point(c["a"]), point(c["b"])]})
            elif c["type"] == "arc":
                through = [k["p"] for k in s["constraints"]
                           if k["type"] == "point_on_curve" and k["c"] == index]
                if len(through) != 1:
                    raise ValueError(f"Source arc has no exact through point: {feature_id}/{index}")
                a, b = c["a"], c["b"]
                if c.get("reversed"):
                    a, b = b, a
                query(backend, "sketch.arc.three_point", {
                    "start": point(a), "through": point(through[0]), "end": point(b),
                    "connect": True,
                })
            elif c["type"] == "circle":
                radii = [k for k in s["constraints"]
                         if k["type"] == "radius" and k["c"] == index]
                radius = self.name(radii[0]["param"]) if radii and radii[0].get("param") in self.expressions else c["r"]
                query(backend, "sketch.circle.center", {"center": point(c["c"]), "radius": radius})
            else:
                raise ValueError(f"Unexpected source curve {c['type']}")
        profiles = query(backend, "sketch.finish", {})["profiles"]
        if profiles != PROFILES[feature_id]:
            raise RuntimeError(f"Source sketch {feature_id}: expected {PROFILES[feature_id]}, got {profiles}")
        return identity

    def execute(self, backend, feature_id):
        f = self.features[feature_id]
        if f["component"] != self.component:
            raise ValueError("Foreign source component")
        op = "new" if f["operation"] == "new_body" else f["operation"]
        params = {"operation": op}
        if op == "new":
            params["body_name"] = "Retained"
        else:
            params["targets"] = ["Retained"]
        kind = f["type"]
        if kind == "extrude":
            # Our explicit XZ sketch has normal -Y, the stored XZ has +Y.
            if self.features[f["sketch"]]["plane"]["base"]["name"] != "XZ":
                raise ValueError("Expected XZ extrusion")
            params.update(sketch=self.sketch(backend, f["sketch"]),
                          distance=self.number(f["extent"]["distance"]),
                          direction={"positive": "negative", "negative": "positive"}[f["extent"]["direction"]])
        elif kind == "box":
            params.update(corner=self.world(f["corner"]),
                          **{k: self.number(f[k]) for k in ("length", "width", "height")})
        elif kind == "cylinder":
            params.update(base=self.world(f["base"]), axis=f["axis"],
                          diameter=2 * self.number(f["radius"]), height=self.number(f["height"]))
        elif kind == "loft":
            params["sections"] = [{"sketch": self.sketch(backend, section["sketch"])}
                                  for section in f["sections"]]
        elif kind == "revolve":
            axis = f["axis"]
            params.update(sketch=self.sketch(backend, f["sketch"]),
                          axis={"origin": self.world(axis["origin"]), "dir": axis["dir"]},
                          angle=self.number(f["angle"]))
        else:
            raise ValueError(f"Unexpected source feature {kind}")
        query(backend, f"solid.{kind}", params)


def generate(root):
    raw = SOURCE.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if blob != SOURCE_GIT_BLOB:
        raise RuntimeError(f"Retained source mismatch: {blob}")
    source = json.loads(raw)
    root.mkdir(parents=True, exist_ok=True)
    records = {}
    with SnapshotBatch(root) as batch:
        engine, backend = batch.session("reference")
        for component, side in ((90, "left"), (94, "right")):
            for row, (size, wall, base, guide, pin) in ROWS.items():
                if pin and component != 94:
                    continue
                label = f"{side}-{row}"
                reset_document(engine, backend)
                start = len(backend.trace)
                model = NumericSource(source, dict(zip(
                    ("mid_size", "mid_wall", "mid_base", "mid_guide"),
                    (size, wall, base, guide))), component)
                operations = (*OPERATIONS[component], 136) if pin else OPERATIONS[component]
                try:
                    stages = []
                    for feature_id in operations:
                        print(f"Corner source {label}: {feature_id}", flush=True)
                        model.execute(backend, feature_id)
                        stages.append({"feature": feature_id,
                            "bodies": [asdict(b) for b in engine.measure()]})
                    (body,) = engine.measure()
                    if not body.closed:
                        raise RuntimeError("Corner did not produce one closed body")
                    path = root / f"{label}.step"
                    query(backend, "file.export_step", {"path": str(path.resolve()), "bodies": ["Retained"]})
                    data = path.read_bytes()
                    if not data:
                        raise RuntimeError("Empty STEP")
                    records[label] = {"component": component, "values": [size, wall, base, guide],
                        "panel_pin": pin, "features": list(operations),
                        "body": asdict(body), "stages": stages,
                        "git_blob": hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest(),
                        "step_sha256": hashlib.sha256(data).hexdigest()}
                    print(f"Corner source evidence: {json.dumps({label: records[label]})}", flush=True)
                finally:
                    (root / f"{label}-session.json").write_text(json.dumps(backend.trace[start:], indent=2, default=str))
    report = {"source_git_blob": blob, "source_sha256": hashlib.sha256(raw).hexdigest(),
              "documented_upload_sha256": DOCUMENTED_UPLOAD_SHA256, "rows": records}
    (root / "reference-evidence.json").write_text(json.dumps(report, indent=2)+"\n")
    print(f"Corner source complete: {json.dumps(report)}", flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    generate(parser.parse_args().output)
