"""Check model-owned native geometry expectations."""
from __future__ import annotations

from math import isclose


def verify_measurements(measured: list[dict], expected: dict) -> None:
    """Compare ordered native bodies against explicit geometry expectations."""
    bodies = expected["bodies"]
    if len(measured) != len(bodies):
        raise RuntimeError(f"Expected {len(bodies)} bodies, got {len(measured)}")
    for index, (actual, wanted) in enumerate(zip(measured, bodies, strict=True)):
        if actual["closed"] is not wanted["closed"]:
            raise RuntimeError(f"Body {index}: closure differs")
        for key in ("minimum", "maximum"):
            if len(actual[key]) != 3 or len(wanted[key]) != 3 or not all(
                isclose(a, e, rel_tol=0, abs_tol=expected["tolerance_mm"])
                for a, e in zip(actual[key], wanted[key], strict=True)
            ):
                raise RuntimeError(f"Body {index}: {key} {actual[key]} != {wanted[key]}")
        if not isclose(
            actual["volume_mm3"], wanted["volume_mm3"],
            rel_tol=0, abs_tol=expected["tolerance_mm3"],
        ):
            raise RuntimeError(f"Body {index}: volume {actual['volume_mm3']} != {wanted['volume_mm3']}")
