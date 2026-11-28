"""Shared geometry operations used by multiple HUB75 coupler types.

Coordinate conventions used by the diagrams in this module:

    XZ profile sketches               XY tube-interface sketches

             +Z                                +Y (front)
              ^                                 ^
              |                                 |
              +----> +X                         +----> +X

Diagrams are schematic and intentionally omit dimensions. Parameter values and
retained source profiles remain the only dimensional source of truth.
"""

from scpf import (
    Anchor,
    Axis,
    AxisLine,
    Cone,
    cadmath,
    Cylinder,
    Sketch,
    feature,
)

from models.components.hub75_frame_coupler.scpf.parameters import (
    _PANEL_PIN_FEATURE,
    _source_centers,
    _source_profile,
)

def _native_xz_point(point):
    """Map one physical local XZ point into SolidCraft's XZ sketch coordinates.

    The retained source stores geometry as ordinary physical `(X, Z)`.
    SolidCraft's native XZ sketch plane uses `U = X` but `V = -Z`.

        physical                    sketch
          +Z                          +V
           ^                           ^
           |                           |
           +----> +X                   +----> +U

        (x, z)  ------------------>  (x, -z)

    This is only a coordinate-frame conversion. It does not choose geometry,
    dimensions or winding.
    """
    x, z = point
    return (x, -z)


def _add_loop(sketch, loop):
    """Lower retained physical local coordinates through the native XZ frame.

    source_data.py stores the production geometry in physical local (X, Z).
    SolidCraft's native XZ plane uses sketch +V opposite physical +Z, so source
    points are reflected exactly once at this boundary. Primitive cylinders and
    pads remain authored directly in world XYZ.
    """
    contour = sketch.profile(start=_native_xz_point(loop["start"]))
    for segment in loop["segments"]:
        end = _native_xz_point(segment["end"])
        if segment["kind"] == "line":
            contour.line_to(end)
        elif segment["kind"] == "arc":
            contour.arc_center_to(
                end,
                center=_native_xz_point(segment["center"]),
                # Reflection reverses 2D winding.
                clockwise=not segment["clockwise"],
            )
        elif segment["kind"] == "arc_through":
            contour.arc_through_to(
                end,
                through=_native_xz_point(segment["through"]),
            )
        else:
            raise ValueError(f"unsupported source segment {segment['kind']!r}")
    contour.close()


def _profile_solid(*, name, loops, y, distance):
    """Extrude retained source loops separately and join their solids.

    This preserves the accepted history shape for callers that require one
    extrusion per retained loop. Use _multi_profile_solid when the accepted
    authoring flow intentionally combines disconnected loops in one Sketch.
    """
    result = None
    for index, loop in enumerate(loops, start=1):
        sketch_name = name if len(loops) == 1 else f"{name} {index}"
        with Sketch(name=sketch_name, plane="XZ", offset=y) as sketch:
            _add_loop(sketch, loop)
        part = sketch.extrude(distance)
        result = part if result is None else result + part
    if result is None:
        raise ValueError(f"{name}: source profile contains no closed loops")
    return result


def _multi_profile_solid(*, name, loops, y, distance):
    """Extrude several disconnected retained XZ loops in one Sketch feature.

    All loops share the same XZ sketch plane at physical Y=`y`:

                       +Z
                        ^
                 loop A | loop B
                  +--+  |  +--+
                  |  |  |  |  |
                  +--+  |  +--+
        --------------+-+--------------> +X
                       |
                       Y = y

    One `sketch.extrude(distance)` then produces all disconnected regions in
    the same SolidCraft history feature. Use `_profile_solid()` when accepted
    history requires one Sketch/extrude per retained loop.
    """
    if not loops:
        raise ValueError(f"{name}: source profile contains no closed loops")
    with Sketch(name=name, plane="XZ", offset=y) as sketch:
        for loop in loops:
            _add_loop(sketch, loop)
    return sketch.extrude(distance)


def _interpolate_loop(start, end, t):
    """Interpolate one retained XZ profile between matching loft end sections.

    `start` and `end` must have the same segment sequence. For each point,
    arc center or arc-through point, `t` selects the linear position between
    the two sections:

        t=0.0          t=0.5          t=1.0
        start ---------- mid ---------- end

    Segment kinds and arc winding are preserved. This helper creates only the
    intermediate 2D loop data used by the tapered relief/seam algorithms; it
    does not create a Sketch or Solid itself.
    """
    if len(start["segments"]) != len(end["segments"]):
        raise ValueError("source loft sections have different segment counts")

    def point(a, b):
        return [
            a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
        ]

    segments = []
    for a, b in zip(start["segments"], end["segments"]):
        if a["kind"] != b["kind"]:
            raise ValueError("source loft sections have different segment kinds")
        row = {
            "kind": a["kind"],
            "end": point(a["end"], b["end"]),
        }
        if a["kind"] == "arc":
            row["center"] = point(a["center"], b["center"])
            row["clockwise"] = a["clockwise"]
        elif a["kind"] == "arc_through":
            row["through"] = point(a["through"], b["through"])
        segments.append(row)
    return {
        "start": point(start["start"], end["start"]),
        "segments": segments,
    }


def _cut_tapered_rail_relief(body, *, p, profile_key, steps=12):
    r"""Approximate the native two-section cut loft without leaving phase-1 fins.

    The retained source supplies a rear and front XZ section. Until Forge has a
    public solid loft, the shallow taper is sampled into overlapping slices:

        rear section                         front section
             A0                                  A1
              \                                  /
               \  [1][2][3] ... [N-1][N]       /
                \______________________________/
                           +Y depth

    Each thin prism uses the interpolated *far* section of its slice. That
    slightly under-approximates the true loft and avoids a residual fin on the
    final face.

    Released Forge v0.27 has no public solid-loft feature. The source loft is
    shallow: its two XZ sections are 6.05 mm apart and differ only slightly.
    Twelve overlapping source-interpolated slices retain both native sections.
    """
    starts = _source_profile(profile_key, "relief", p)
    ends = _source_profile(profile_key, "relief_end", p)
    if len(starts) != 1 or len(ends) != 1:
        raise ValueError("rail relief expects one source loop per loft section")

    depth = p["mid_guide"] + 0.05
    slice_depth = depth / steps
    for index in range(steps):
        # Use the far section of each thin slice.  The native cut grows
        # slightly toward insertion depth; using the midpoint left a hairline
        # residual fin at the final face in Edge/Corner previews.
        t = (index + 1.0) / steps
        loop = _interpolate_loop(starts[0], ends[0], t)
        relief = _profile_solid(
            name=f"{profile_key} rail relief slice {index + 1}",
            loops=[loop],
            y=-p["mid_datum"] + index * slice_depth,
            distance=slice_depth + 0.01,
        )
        body = body - relief
    return body



def _join_tapered_seam_guide(body, *, p, profile_key, steps=16):
    r"""Approximate the native seam-guide loft using exact foot/tip sections.

    Side view along the shallow +Y taper, schematic:

        foot / wide section                 tip / narrow section
              _______
             /       \
            / [1][2][3]\...[N]---------------->
           /___________\
                         +Y

    Center deliberately uses fewer slices than the historic baseline; the exact
    accepted count is supplied by the caller. The foot and tip source sections
    remain exact.
    """
    starts = _source_profile(profile_key, "seam", p)
    ends = _source_profile(profile_key, "seam_tip", p)
    if len(starts) != 1 or len(ends) != 1:
        raise ValueError("seam guide expects one source loop per loft section")

    depth = p["mid_key_h"] + 0.05
    slice_depth = depth / steps
    for index in range(steps):
        # Use the far/end section of each slice. This under-approximates the
        # true taper very slightly and avoids the broad-foot fins created by
        # the former straight prism.
        t = (index + 1.0) / steps
        loop = _interpolate_loop(starts[0], ends[0], t)
        part = _profile_solid(
            name=f"{profile_key} seam guide slice {index + 1}",
            loops=[loop],
            y=-p["mid_datum"] - 0.05 + index * slice_depth,
            distance=slice_depth + 0.01,
        )
        body = body + part
    return body


def _reference_pattern_y_rear(p):
    """Return the common Y plane just behind the coupler base rear face.

    Y section, schematic:

        rear (-Y)                         panel side (+Y)
            <----------------------------------------->
                 ^ marks/holes start
                 |
             ----|========================|----
                 |       base depth       |
                 + 0.05 mm overlap

    The small overlap ensures the reference cutters enter the rear face rather
    than ending exactly coplanar with it.
    """
    return (
        -p["mid_datum"]
        - p["mid_base"]
        - 0.05
    )


def _cut_reference_ticks(body, *, p, profile_key):
    """Cut the optional native reference tick/stripe pattern."""
    y_rear = _reference_pattern_y_rear(p)
    for index, loop in enumerate(_source_profile(profile_key, "marks", p), start=1):
        mark = _profile_solid(
            name=f"{profile_key} reference mark {index}",
            loops=[loop],
            y=y_rear,
            distance=cadmath.min(p["ref_mark_depth"], p["mid_base"] - 0.2) + 0.05,
        )
        body = body - mark
    return body


def _cut_reference_holes(body, *, p, profile_key):
    """Cut the optional blind tapered reference-hole pattern."""
    y_rear = _reference_pattern_y_rear(p)
    straight = p["ref_straight_h"] + 0.05
    tip = p["ref_tip_h"]
    for x, z in _source_centers(profile_key, p):
        body = body - Cylinder(
            d=p["ref_d"],
            h=straight,
            axis=Axis.Y,
            anchor=Anchor.CENTER,
        ).at(
            x,
            y_rear + straight / 2.0,
            z,
            anchor=Anchor.CENTER,
        )
        body = body - Cone(
            d=p["ref_d"],
            top_d=p["ref_tip_d"],
            h=tip,
            axis=Axis.Y,
            anchor=Anchor.CENTER,
        ).at(
            x,
            y_rear + straight + tip / 2.0,
            z,
            anchor=Anchor.CENTER,
        )
    return body


def _apply_reference_pattern(
    body,
    *,
    p,
    profile_key,
    reference_ticks=False,
    reference_holes=False,
):
    """Apply independently optional native reference features.

    Rear-face XZ view, schematic only:

             tick marks                    blind tapered holes
             |  |  |  |                        o   o
        -----|--|--|--|-----              -----o---o-----
             |  |  |  |                        o   o

    The actual positions come from the retained source feature map for Center,
    Edge or Corner. This helper only controls whether the source-owned mark and
    hole patterns are cut.
    """
    if reference_ticks:
        body = _cut_reference_ticks(body, p=p, profile_key=profile_key)
    if reference_holes:
        body = _cut_reference_holes(body, p=p, profile_key=profile_key)
    return body



def _cut_panel_pin_pass_through(body, p):
    """Author the exact stepped shifted-axis revolve as one named cut feature.

    The XY sketch is a radial half-section around a shifted Y axis. Revolving
    this stepped profile produces a narrow core passage with short wider
    reliefs at both ends:

        radial distance from Axis.Y
                ^
     relief_r   |    +----+                 +----+
                |    |    |                 |    |
       core_r   |    |    +-----------------+    |
                |    |       core passage        |
        axis    +----+----------------------------+----> Y
                    rear                      front

    The whole revolve is one suppressible history feature so saved
    configurations can switch this pass-through on/off without rebuilding the
    surrounding coupler.
    """
    axis_x = -p["mid_screw_x"] + 3.0
    axis_z = -p["edge_screw_in"] - 42.0
    relief_r = p["edge_pin_r"] + p["mid_screw_relief_r"]
    core_r = p["edge_pin_r"]

    rear = -p["mid_datum"] - p["mid_base"] - 0.1
    rear_step = -p["mid_datum"] - p["mid_base"] + p["mid_screw_relief_d"]
    front_step = -p["mid_datum"] - p["mid_screw_relief_d"]
    front = -p["mid_datum"] + 0.025

    with Sketch(
        name="Panel-pin pass-through section",
        plane="XY",
        offset=axis_z,
    ) as sketch:
        start = (axis_x, rear)
        contour = sketch.profile(start=start)
        contour.line_to((axis_x + relief_r, rear))
        contour.line_to((axis_x + relief_r, rear_step))
        contour.line_to((axis_x + core_r, rear_step))
        contour.line_to((axis_x + core_r, front_step))
        contour.line_to((axis_x + relief_r, front_step))
        contour.line_to((axis_x + relief_r, front))
        contour.line_to((axis_x, front))
        contour.line_to(start)
        contour.close()

    with feature(_PANEL_PIN_FEATURE, suppressed=True):
        body = body - sketch.revolve(
            axis=AxisLine(Axis.Y, origin=(axis_x, 0, axis_z)),
        )
    return body

# Final active tube-interface geometry from the retained SolidCraft assembly.
#
# The source authors these features on the top Edge/Corner occurrences at
# world Z=320. This owner is normalized around that datum, so the authored
# sketch offsets 321.8 / 322 / 323.55 become local Z=1.8 / 2 / 3.55.
TUBE_AXIS_Y = -6.0
TUBE_AXIS_Z = 10.0
TUBE_CLEARANCE_DIAMETER = 10.5
TUBE_CLEARANCE_LENGTH = 364.0

EDGE_RAIL_CENTERS = (-20.0, 20.0)
CORNER_LEFT_RAIL_CENTER = 7.0
CORNER_RIGHT_RAIL_CENTER = -7.0

RAIL_REAR_Y = -16.0
RAIL_NECK_Y = -14.75
RAIL_FLANK_Y = -13.75
RAIL_FRONT_Y = -13.35
RAIL_HALF_TOP = 2.45
RAIL_HALF_FLANK = 3.3

RAIL_PLANE_Z = 2.0
RAIL_HEIGHT = 14.75
RAIL_ENTRY_CHAMFER = 0.18
RAIL_ENTRY_CHAMFER_SECONDARY = 0.65

CLAMP_FOOT_CLEARANCE_Z = 1.8
CLAMP_FOOT_CLEARANCE_DEPTH = 3.0
CLAMP_FOOT_CLEARANCE_WIDTH = 12.5
CLAMP_FOOT_CLEARANCE_Y_REAR = -15.05
EDGE_CLAMP_FOOT_CLEARANCE_Y_FRONT = -11.4
CORNER_CLAMP_FOOT_CLEARANCE_Y_FRONT = -8.4

CLAMP_BOW_CLEARANCE_Z = 3.55
CLAMP_BOW_CLEARANCE_DEPTH = 0.45
CLAMP_BOW_CLEARANCE_WIDTH = 12.4
CLAMP_BOW_CLEARANCE_Y_REAR = -9.1
CLAMP_BOW_CLEARANCE_Y_FRONT = -8.4

# Alternate female receiver interface from the newly supplied total-model source.
DOVE_FIT = 0.2
RECEIVER_SUPPORT_Z = 1.2
RECEIVER_SUPPORT_HEIGHT = 15.55
RECEIVER_SUPPORT_WIDTH = 16.0
RECEIVER_SUPPORT_Y_REAR = TUBE_AXIS_Y - 11.0
RECEIVER_SUPPORT_Y_FRONT = TUBE_AXIS_Y - 6.95

RECEIVER_GROOVE_Z = 1.8
RECEIVER_GROOVE_DEPTH = 18.7
RECEIVER_HEAD_HALF = 6.0 + DOVE_FIT
RECEIVER_NECK_HALF = 5.4 + DOVE_FIT
RECEIVER_REAR_Y = TUBE_AXIS_Y - 9.1
RECEIVER_REAR_LAND_Y = TUBE_AXIS_Y - 8.05
RECEIVER_FLANK_REAR_Y = TUBE_AXIS_Y - 7.45
RECEIVER_FLANK_FRONT_Y = TUBE_AXIS_Y - 7.05
RECEIVER_FRONT_LAND_Y = TUBE_AXIS_Y - 6.45
RECEIVER_FRONT_Y = TUBE_AXIS_Y + 6.0


def _xy_loop(sketch, points):
    """Draw one closed polygonal XY loop in the supplied Sketch.

    `points` is already in physical local XY order. The first point is both
    the contour start and the final close target:

        p0 -------- p1
        |            |
        |            |
        p3 -------- p2

    Drawing order is therefore:

        p0 -> p1 -> p2 -> ... -> pN -> p0

    This helper deliberately does no offsetting, mirroring or dimension
    calculation. It only lowers an already-defined XY polygon into Forge
    sketch entities.
    """
    contour = sketch.profile(start=points[0])
    for point in points[1:]:
        contour.line_to(point)
    contour.line_to(points[0])
    contour.close()


def _xy_profile_solid(*, name, loops, z, distance):
    r"""Extrude one or more disconnected XY profiles together in one Sketch.

    This is the common lowering step used by the shared tube rail/receiver
    concepts. Each item in `loops` is one closed XY polygon. All polygons are
    authored in the *same* Sketch at local Z=`z`, then one extrusion creates
    the 3D solid.

    Coordinate convention:

                         +Y
                          ^
                          |
                 loop A   |   loop B
                +------+  |  +------+
                |      |  |  |      |
                +------+  |  +------+
                          |
          ----------------+----------------> +X

                         sketch plane
                           Z = z

                              |
                              | extrusion distance
                              v / ^  along sketch normal (+Z for positive)

    Example with two clamp rails:
    - `loops` contains two translated rail polygons;
    - both are placed in one XY Sketch;
    - `sketch.extrude(distance)` creates both disconnected solids in one
      SolidCraft feature.

    This function does not define the profile shape itself. Rail, receiver and
    clearance geometry must be defined by the owning semantic feature before
    calling this lowering helper.
    """
    with Sketch(name=name, plane="XY", offset=z) as sketch:
        for points in loops:
            _xy_loop(sketch, points)
    return sketch.extrude(distance)


def _rectangle_xy(*, center_x, width, y_rear, y_front):
    """Return one axis-aligned XY rectangle around a supplied X center.

                         +Y
                          ^
             y_front  +-------+
                      |   |   |
                      | center_x
              y_rear  +-------+
                          |
                          +------------> +X
                     <--- width --->

    This is an internal polygon recipe used by semantic rail/receiver features;
    callers outside `features.py` should author simple rectangles directly.
    """
    half = width / 2.0
    return [
        (center_x - half, y_rear),
        (center_x + half, y_rear),
        (center_x + half, y_front),
        (center_x - half, y_front),
    ]


def _rail_xy(center_x):
    r"""One source Z-slide rail profile translated to its local X datum.

    XY profile, schematic. The rail is narrow at the rear/neck and flares
    toward the front; extrusion is upward in +Z.

                         +Y (front)
                          ^
                          |
                 +-----------------+
                 |                 |
                  \               /
                   +-------------+
                   |             |
                   +-------------+
                          |
                          +------------> +X
                       center_x

                         rear (-Y)

    The five top edges along the flared/front side are the later chamfer picks.
    """
    return [
        (center_x - RAIL_HALF_TOP, RAIL_REAR_Y),
        (center_x + RAIL_HALF_TOP, RAIL_REAR_Y),
        (center_x + RAIL_HALF_TOP, RAIL_NECK_Y),
        (center_x + RAIL_HALF_FLANK, RAIL_FLANK_Y),
        (center_x + RAIL_HALF_FLANK, RAIL_FRONT_Y),
        (center_x - RAIL_HALF_FLANK, RAIL_FRONT_Y),
        (center_x - RAIL_HALF_FLANK, RAIL_FLANK_Y),
        (center_x - RAIL_HALF_TOP, RAIL_NECK_Y),
    ]


def _rail_entry_edges(*centers):
    """Derive the five source chamfer picks per rail from its authored profile."""
    picks = []
    top_z = RAIL_PLANE_Z + RAIL_HEIGHT
    for center_x in centers:
        points = _rail_xy(center_x)
        # Native source features #198/#217/#218 select the top edges created by
        # profile segments l3..l7. Midpoints are stable authoring picks.
        for index in range(2, 7):
            a = points[index]
            b = points[(index + 1) % len(points)]
            picks.append(
                (
                    (a[0] + b[0]) / 2.0,
                    (a[1] + b[1]) / 2.0,
                    top_z,
                )
            )
    return picks


def _add_rail_interface(body, *centers):
    r"""Add one or more shared male Z-slide rails and chamfer their entries.

    Each `center` is the X location of one identical XY rail profile:

                         +Y (front)
                          ^
                          |
                 +-----------------+
                 |                 |
                  \               /
                   +-------------+
                   |             |
                   +-------------+
                          |
                       center_x
                          +------------> +X

    The profile is extruded from `RAIL_PLANE_Z` through `RAIL_HEIGHT`.
    After joining the rail solids, the five source-owned top entry edges per
    rail receive the same two-distance chamfer.

    Edge uses two centers; Corner uses one. Type files should call this semantic
    operation rather than importing the polygon or chamfer-pick helpers.
    """
    rails = _xy_profile_solid(
        name=(
            "Z-schuifrails op 40 mm hartafstand"
            if len(centers) > 1
            else "Zwaluwstaartrail voor hoekschuifklem"
        ),
        loops=[_rail_xy(center_x) for center_x in centers],
        z=RAIL_PLANE_Z,
        distance=RAIL_HEIGHT,
    )
    body = body + rails
    return body.chamfer(
        RAIL_ENTRY_CHAMFER,
        distance2=RAIL_ENTRY_CHAMFER_SECONDARY,
        edges=_rail_entry_edges(*centers),
    )


def _receiver_xy(center_x):
    """Source feature #236 receiver profile translated to one clamp center.

    Female receiver groove in XY, schematic:

                         +Y (front)
                          ^
                          |
                +-------------------+
                |                   |
                |    +---------+    |
                +----+         +----+
                     |         |
                +----+         +----+
                |                   |
                +-------------------+
                          |
                          +------------> +X
                       center_x

                         rear (-Y)

    The wider head regions retain the mating clamp while the narrower neck
    provides the dovetail capture. _add_receiver_interface() first adds the
    surrounding support foot, then subtracts this groove through it.
    """
    h = RECEIVER_HEAD_HALF
    n = RECEIVER_NECK_HALF
    return [
        (center_x - h, RECEIVER_REAR_Y),
        (center_x + h, RECEIVER_REAR_Y),
        (center_x + h, RECEIVER_REAR_LAND_Y),
        (center_x + n, RECEIVER_FLANK_REAR_Y),
        (center_x + n, RECEIVER_FLANK_FRONT_Y),
        (center_x + h, RECEIVER_FRONT_LAND_Y),
        (center_x + h, RECEIVER_FRONT_Y),
        (center_x - h, RECEIVER_FRONT_Y),
        (center_x - h, RECEIVER_FRONT_LAND_Y),
        (center_x - n, RECEIVER_FLANK_FRONT_Y),
        (center_x - n, RECEIVER_FLANK_REAR_Y),
        (center_x - h, RECEIVER_REAR_LAND_Y),
    ]


def _add_receiver_interface(body, *centers):
    r"""Add one or more shared female dovetail receiver interfaces.

    For each X center this semantic feature performs two operations:

        1. ADD support foot                 2. CUT receiver groove

              +---------+                       +---------+
              | support |                       | \     / |
              |         |                       |  \___/  |
              +---------+                       +---------+
                    +Y                                +Y

    All supports for the requested centers are authored in one XY Sketch and
    extruded together. A second XY Sketch contains the matching female groove
    polygons and cuts them through those supports.

    Edge passes two centers; Corner passes one. Type files should call this
    function directly instead of assembling support rectangles and receiver
    polygons themselves.
    """
    support = _xy_profile_solid(
        name="Voeten voor ontvangende zwaluwstaarten",
        loops=[
            _rectangle_xy(
                center_x=center_x,
                width=RECEIVER_SUPPORT_WIDTH,
                y_rear=RECEIVER_SUPPORT_Y_REAR,
                y_front=RECEIVER_SUPPORT_Y_FRONT,
            )
            for center_x in centers
        ],
        z=RECEIVER_SUPPORT_Z,
        distance=RECEIVER_SUPPORT_HEIGHT,
    )
    body = body + support

    grooves = _xy_profile_solid(
        name="Zwaluwstaartprofielen met speling",
        loops=[_receiver_xy(center_x) for center_x in centers],
        z=RECEIVER_GROOVE_Z,
        distance=RECEIVER_GROOVE_DEPTH,
    )
    return body - grooves


