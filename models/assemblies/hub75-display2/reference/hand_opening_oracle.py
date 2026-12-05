"""Independent V2 hand openings: primitive CSG in CadQuery 2.8.0, no Forge imports."""
from math import isclose, pi
from pathlib import Path
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface


def axes(body, radius, axial):
    """Project analytic cylindrical axes to the transverse coordinate pair."""
    result = set()
    for face in body.Faces():
        if face.geomType() != "CYLINDER":
            continue
        cylinder = BRepAdaptor_Surface(face.wrapped).Cylinder()
        if not isclose(cylinder.Radius(), radius, abs_tol=1e-8):
            continue
        point = cylinder.Axis().Location()
        result.add(tuple(round(v, 8) for i, v in enumerate((point.X(), point.Y(), point.Z()))
                         if i != axial))
    return result


def side_board(t, depth, height):
    body = cq.Solid.makeBox(t, depth, height, cq.Vector(-t / 2, 0, 0))
    y, lo, hi, r = 85, 177, 349, 15
    slot = cq.Solid.makeBox(t + 2, 2 * r, hi - lo, cq.Vector(-t / 2 - 1, y - r, lo))
    for z in (lo, hi):
        slot = slot.fuse(cq.Solid.makeCylinder(
            r, t + 2, cq.Vector(-t / 2 - 1, y, z), cq.Vector(1, 0, 0)))
    return body.cut(slot).clean()


def rear_board(w, t, h, lower):
    body = cq.Solid.makeBox(w, t, h, cq.Vector(-w / 2, 0, 0))
    z0, z1, r = 162 - lower, 364 - lower, 20
    for sign in (-1, 1):
        cx = sign * (w / 2 - 15)
        left, right = cx - 35, cx + 35
        cut = cq.Solid.makeBox(70 - 2 * r, t + 2, z1 - z0, cq.Vector(left + r, -1, z0))
        cut = cut.fuse(cq.Solid.makeBox(70, t + 2, z1 - z0 - 2 * r,
                                      cq.Vector(left, -1, z0 + r)))
        for x in (left + r, right - r):
            for z in (z0 + r, z1 - r):
                cut = cut.fuse(cq.Solid.makeCylinder(
                    r, t + 2, cq.Vector(x, -1, z), cq.Vector(0, 1, 0)))
        body = body.cut(cut).clean()
    return body


def main():
    for t, depth, h in ((12, 120, 444), (13, 120, 445), (12, 122, 444), (12, 120, 449)):
        body = side_board(t, depth, h)
        volume = (depth * h - (172 * 30 + 225 * pi)) * t
        assert body.isValid() and isclose(body.Volume(), volume, abs_tol=1e-6)
        assert axes(body, 15, 0) == {(85, 177), (85, 349)}
        print("side", t, depth, h, body.Volume())
    for w, t, h, lower in ((844, 9, 374, 70), (854, 9, 374, 70), (844, 10, 374, 70),
                           (844, 9, 375, 70), (844, 9, 374, 75)):
        body = rear_board(w, t, h, lower)
        volume = (w * h - 2 * (50 * 202 - 2 * (400 - 100 * pi))) * t
        assert body.isValid() and isclose(body.Volume(), volume, abs_tol=1e-6)
        expected = {(x, z) for x in (-(w / 2 - 30), w / 2 - 30)
                    for z in (162 - lower + 20, 364 - lower - 20)}
        assert axes(body, 20, 1) == expected
        print("rear", w, t, h, lower, body.Volume())


def export_rear_reference(path: Path):
    """Export the independently rebuilt baseline rear board at its original pose."""
    from OCP.Interface import Interface_Static
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer

    body = rear_board(844, 9, 374, 70).translate((0, 111, 82))
    assert body.isValid() and len(body.Faces()) == 18
    writer = STEPControl_Writer()
    assert Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    writer.Transfer(body.wrapped, STEPControl_AsIs)
    writer.Write(str(path))
    reread = cq.importers.importStep(str(path)).val()
    assert reread.isValid() and len(reread.Faces()) == 18
    assert isclose(reread.Volume(), body.Volume(), rel_tol=0, abs_tol=1e-6)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-rear-reference", type=Path)
    args = parser.parse_args()
    main()
    if args.export_rear_reference:
        export_rear_reference(args.export_rear_reference)
