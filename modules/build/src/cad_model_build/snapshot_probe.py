"""Exploratory only: compare native MCP screenshot to existing CLI camera output."""

import base64
import hashlib
import io
import json
import struct
from pathlib import Path

from .snapshot_batch import query


def probe(backend, baseline: Path, camera: dict | None) -> None:
    session = backend._require_session()
    response = session._request("tools/list", {})
    tools = list(response["tools"])
    while response.get("nextCursor"):
        response = session._request("tools/list", {"cursor": response["nextCursor"]})
        tools.extend(response["tools"])
    screenshot = next((item for item in tools if item["name"] == "screenshot"), None)
    schema = screenshot["inputSchema"] if screenshot is not None else {}
    properties = schema.get("properties", {})
    original = baseline.read_bytes()
    width, height = struct.unpack(">II", original[16:24])
    args = {"width": width, "height": height, "grid": False, "axes": False}
    cases = []
    if camera is None:
        if "view" not in schema.get("required", []):
            cases.append(("default", args, False))
        cases.append(("iso", {**args, "view": "iso"}, False))
    else:
        if "camera" in properties:
            cases.append(("explicit-camera", {**args, "camera": camera}, False))
        cases.append(("current-camera", {**args, "view": "current"}, True))
    report = {"baseline": str(baseline), "camera": camera, "schema": schema,
              "tool_names": [item["name"] for item in tools],
              "image_tools": [item for item in tools if any(word in item["name"]
                              for word in ("snapshot", "screenshot", "render", "camera", "image", "view"))],
              "baseline_bytes": len(original), "cases": []}
    for label, params, set_camera in cases:
        row = {"case": label, "arguments": params}
        try:
            if set_camera:
                query(backend, "render.camera.set", {"camera": camera})
            result = session.call("screenshot", params)
            images = [item["data"] for item in result.get("content", [])
                      if item.get("type") == "image" and item.get("mimeType") == "image/png"]
            if len(images) != 1:
                raise RuntimeError("expected one PNG")
            png = base64.b64decode(images[0], validate=True)
            if not png.startswith(b"\x89PNG\r\n\x1a\n"):
                raise RuntimeError("invalid PNG")
            row["dimensions"] = struct.unpack(">II", png[16:24])
            row["bytes"] = len(png)
            row["sha256"] = hashlib.sha256(png).hexdigest()
            row["byte_equal"] = png == original
            baseline.with_name(baseline.stem + "-" + label + "-probe.png").write_bytes(png)
            try:
                from PIL import Image, ImageChops
            except ImportError:
                row["pixel_equal"] = None
            else:
                with Image.open(io.BytesIO(original)) as first, Image.open(io.BytesIO(png)) as second:
                    row["pixel_equal"] = first.size == second.size and ImageChops.difference(
                        first.convert("RGB"), second.convert("RGB")).getbbox() is None
        except Exception as exc:
            row["error"] = str(exc)
        report["cases"].append(row)
    report["baseline_sha256"] = hashlib.sha256(original).hexdigest()
    baseline.with_name(baseline.stem + "-probe.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Native snapshot probe: " + json.dumps(report), flush=True)
