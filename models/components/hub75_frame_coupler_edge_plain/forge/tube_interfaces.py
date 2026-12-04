"""Native tube interfaces in the coupler-local mounting frame.

The male rail accepts the female-slot clamp; the female receiver accepts
the male-dovetail clamp. Fixed source datums describe the Medium interface.
"""
from forge import (
    Anchor, ArcTo, Axis, Box, Close, Cylinder, Direction, LineTo, Path2D,
    Plane, Sketch, Start, cadmath,
)

EDGE_STATIONS_MM = (-20, 20)
CORNER_STATIONS_MM = (7,)
TUBE_AXIS_Y_MM = 8.5
TUBE_AXIS_Z_MM = 10
TUBE_CLEARANCE_D_MM = 10.5
FOOT_WIDTH_MM = 12.5
FOOT_REAR_Y_MM = -0.55
EDGE_FOOT_FRONT_Y_MM = 3.1
CORNER_FOOT_FRONT_Y_MM = 6.1
FOOT_START_Z_MM = 1.8
RAIL_START_Z_MM = 2
RAIL_LENGTH_MM = 14.75
RAIL_ENTRY_MM = 0.18
RAIL_ENTRY_SECONDARY_MM = 0.65
RECEIVER_START_Z_MM = TUBE_AXIS_Z_MM-8.8
RECEIVER_LENGTH_MM = 15.55
GROOVE_START_Z_MM = TUBE_AXIS_Z_MM-8.2
GROOVE_LENGTH_MM = 18.7
RECEIVER_WIDTH_MM = 16
RECEIVER_REAR_Y_MM = TUBE_AXIS_Y_MM-11
RECEIVER_FRONT_Y_MM = TUBE_AXIS_Y_MM-6.95

# Exact retained R5 rear-support tangent points. The very short vertical
# shoulder at the outer edge is not a tangent fillet: keep the exact arcs.
OUTER_X_MM = 33.99584408607707
OUTER_TOP_Z_MM = 2.6
OUTER_ARC_Z_MM = 2.855
SHOULDER_TOP = (29.0232346092357, 7.3323576836617)
SHOULDER_BOTTOM = (28.372609476841365, 13.52264231633825)
OUTER_ARC_MID = (30.6501910543, 4.1392758726)
LOWER_ARC_MID = (26.7456530318, 16.7157241274)
INNER_ARC_END = (12.269872981077809, 15.5)
INNER_SLOPE_END = (12.15440292723989, 15.3)
NOTCH_END = (7.824275908317697, 12.8)
NOTCH_ARC_MID = (10.3242759083, 13.4698729811)
REAR_CUT_Z_MM = 17.10822346032927


def _path(start, segments):
    elements = [Start(*start)]
    for end, through in segments:
        if through is not None:
            elements.append(ArcTo(through=through, end=end))
        else:
            elements.append(LineTo(*end))
    return Path2D([*elements, Close()])


def _line(end):
    return end, None


def _arc(end, through):
    return end, through


def _mirror_point(p, sign):
    return (sign*p[0], p[1])


def _symmetric_path(start, right):
    """Join the two symmetric boundary chains, without a sketch seam."""
    left_start = _mirror_point(start, -1)
    points = [start, *(end for end, _ in right)]
    left = [
        (_mirror_point(points[i], -1),
         None if through is None else _mirror_point(through, -1))
        for i, (_, through) in reversed(list(enumerate(right)))
    ]
    return _path(left_start, [
        _line(start), *right, _line(_mirror_point(points[-1], -1)), *left[:-1],
    ])


def _rear_support():
    return _symmetric_path((25, 3.1), [
        _line((OUTER_X_MM, OUTER_TOP_Z_MM)),
        _line((OUTER_X_MM, OUTER_ARC_Z_MM)),
        _arc(SHOULDER_TOP, OUTER_ARC_MID),
        _line(SHOULDER_BOTTOM),
        _arc((23.4, 18), LOWER_ARC_MID),
        _line((16.6, 18)),
        _arc(INNER_ARC_END, (14.1, 17.3301270189)),
        _line(INNER_SLOPE_END),
        _arc(NOTCH_END, NOTCH_ARC_MID),
    ])


def _rear_middle():
    return _symmetric_path((13.75, 3.1), [
        _line((13.75, REAR_CUT_Z_MM)),
        _arc(INNER_ARC_END, (12.9209849584, 16.385978193)),
        _line(INNER_SLOPE_END),
        _arc(NOTCH_END, NOTCH_ARC_MID),
    ])


def _rear_wing(sign):
    start = (26.25, REAR_CUT_Z_MM)
    segments = [
        _arc(SHOULDER_BOTTOM, (27.7026041872, 15.5470762078)),
        _line(SHOULDER_TOP),
        _arc((OUTER_X_MM, OUTER_ARC_Z_MM), OUTER_ARC_MID),
        _line((OUTER_X_MM, OUTER_TOP_Z_MM)),
        _line((26.25, 3.065956502017)),
    ]
    return _path(_mirror_point(start, sign), [
        (_mirror_point(end, sign),
         None if mid is None else _mirror_point(mid, sign))
        for end, mid in segments
    ])


def _rear_geometry(body, *, base_depth_mm, reference_pattern):
    # Source #227/#229 use fixed mounting datums. Each of the three
    # disconnected #229 regions is joined directly to the existing body.
    with Sketch("R5 rear support", plane=Plane.XZ, offset=3) as sketch:
        _rear_support()
    body = body + sketch.extrude(2.45, dir=Direction.NEGATIVE)
    for name, profile in (
        ("Middle rear plate", _rear_middle),
        ("Left rear plate", lambda: _rear_wing(-1)),
        ("Right rear plate", lambda: _rear_wing(1)),
    ):
        with Sketch(name, plane=Plane.XZ, offset=0.65) as sketch:
            profile()
        body = body + sketch.extrude(3.9, dir=Direction.NEGATIVE)
    if reference_pattern:
        depth = cadmath.min(0.4, base_depth_mm-0.2)+0.05
        for z, width in ((5, 2.2), (10, 4)):
            body = body - Box(width, depth, 0.8, anchor=Anchor.CENTER).move(
                y=-base_depth_mm-0.05+depth/2, z=z,
            )
    return body


def _box_cut(body, stations, width, y0, y1, z0, depth):
    for center in stations:
        cutter = Box(width, y1-y0, depth, anchor=Anchor.BOTTOM).move(
            x=center, y=(y0+y1)/2, z=z0,
        )
        body = body - cutter
    return body


def _foot_clearances(body, stations, *, corner):
    return _box_cut(body, stations, FOOT_WIDTH_MM, FOOT_REAR_Y_MM,
                    CORNER_FOOT_FRONT_Y_MM if corner else EDGE_FOOT_FRONT_Y_MM,
                    FOOT_START_Z_MM, 18.2 if corner else 3)


def _rail_points(center):
    return [(center+x, y) for x, y in (
        (-2.45,-1.5), (2.45,-1.5), (2.45,-0.25), (3.3,0.75),
        (3.3,1.15), (-3.3,1.15), (-3.3,0.75), (-2.45,-0.25),
    )]


def _rails(body, stations, prefix=""):
    for center in stations:
        points = _rail_points(center)
        with Sketch(prefix+f"Male slide rail {center}", plane=Plane.XY, offset=RAIL_START_Z_MM) as sketch:
            _path(points[0], [_line(p) for p in points[1:]])
        body = body + sketch.extrude(RAIL_LENGTH_MM)
    return body


def _rail_entries(body, stations):
    picks = []
    for center in stations:
        points = _rail_points(center)
        for i in range(2, 7):
            a, b = points[i], points[i+1]
            picks.append(((a[0]+b[0])/2, (a[1]+b[1])/2, RAIL_START_Z_MM+RAIL_LENGTH_MM))
    return body.chamfer(RAIL_ENTRY_MM, distance2=RAIL_ENTRY_SECONDARY_MM, edges=picks)


def _receiver(body, stations, fit_mm, prefix=""):
    # Source #235 adds solid feet, #237 removes the open female profile.
    for center in stations:
        foot = Box(RECEIVER_WIDTH_MM, RECEIVER_FRONT_Y_MM-RECEIVER_REAR_Y_MM,
                   RECEIVER_LENGTH_MM, anchor=Anchor.BOTTOM).move(
            x=center, y=(RECEIVER_FRONT_Y_MM+RECEIVER_REAR_Y_MM)/2,
            z=RECEIVER_START_Z_MM,
        )
        body = body + foot
    h, n = 6+fit_mm, 5.4+fit_mm
    y = TUBE_AXIS_Y_MM
    points = [
        (-h,y-9.1), (h,y-9.1), (h,y-8.05),
        (n,y-7.45), (n,y-7.05), (h,y-6.45),
        (h,y+6), (-h,y+6), (-h,y-6.45),
        (-n,y-7.05), (-n,y-7.45), (-h,y-8.05),
    ]
    for center in stations:
        loop = [(center+x, y) for x,y in points]
        with Sketch(prefix+f"Female dovetail groove {center}", plane=Plane.XY, offset=GROOVE_START_Z_MM) as sketch:
            _path(loop[0], [_line(p) for p in loop[1:]])
        body = body - sketch.extrude(GROOVE_LENGTH_MM)
    return body


def edge_tube_interface(body, *, receiver, fit_mm, base_depth_mm, reference_pattern, prefix=""):
    body = _foot_clearances(body, EDGE_STATIONS_MM, corner=False)
    if not receiver:
        body = _rails(body, EDGE_STATIONS_MM, prefix)
    body = _box_cut(body, EDGE_STATIONS_MM, 12.4, 5.4, 6.1, 3.55, 0.45)
    if not receiver:
        body = _rail_entries(body, EDGE_STATIONS_MM)
    body = _rear_geometry(body, base_depth_mm=base_depth_mm, reference_pattern=reference_pattern)
    if receiver:
        body = _receiver(body, EDGE_STATIONS_MM, fit_mm, prefix)
    return body


def corner_tube_interface(body, *, receiver, fit_mm, prefix=""):
    body = _foot_clearances(body, CORNER_STATIONS_MM, corner=True)
    body = body - Cylinder(d=TUBE_CLEARANCE_D_MM, h=364, axis=Axis.X,
                           anchor=Anchor.CENTER).move(
        x=160, y=TUBE_AXIS_Y_MM, z=TUBE_AXIS_Z_MM,
    )
    if receiver:
        return _receiver(body, CORNER_STATIONS_MM, fit_mm, prefix)
    body = _rails(body, CORNER_STATIONS_MM, prefix)
    return _rail_entries(body, CORNER_STATIONS_MM)
