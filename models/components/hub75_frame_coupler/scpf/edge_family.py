"""Edge HUB75 frame-coupler implementation and tube variants.

Functional XZ layout -- schematic, not to scale.

The retained source starts from a rounded cross-like outline. Edge removes the
outside (+Z) stem and keeps the transverse bar with the inward (-Z) stem:

        retained source                 Edge body after clip

              |                              xxxxx
          ----+----                       ----+----
              |                                |
              |                                |
              v -Z                             v -Z

        xxxxx = region removed by _clip_edge_to_top_t()

The two mounting positions are symmetric in X. Their support/locator axes are
offset in Z from the mounting-bore axes:

             x = -mid_screw_x        x = +mid_screw_x

 mount_z             o----------------------o
 support_z           L----------------------L

 o = mounting bore / rear relief / tube-clearance axis
 L = guide-clearance + locator pad/pin axis

The exact vertical relation of mount_z and support_z remains parameter-owned;
the diagram only shows the two functional rows.

Tube variants use a paired XY interface at the same two rail centers:

                    +Y (front)
                     ^
                     |
              [ rail/receiver ]   [ rail/receiver ]
                     |                   |
        -------------+---------+---------+---------> +X
                   -20        0        +20

Foot/bow clearances surround those same two interface centers before the rail
or female receiver is added.
"""

from dataclasses import dataclass

from scpf import Anchor, Axis, Cylinder, Sketch, cadmath, component

from models.components.hub75_frame_coupler.scpf.features import (
    _add_rail,
    _chamfer_rail_entries,
    _add_receiver_interface,
    _apply_reference_pattern,
    _cut_panel_pin_pass_through,
    _cut_tapered_rail_relief,
    _extrude_profiles,
    _extrude_profiles_together,
    _join_tapered_seam_guide,
)
from models.components.hub75_frame_coupler.scpf.parameters import (
    CLAMP_BOW_CLEARANCE_DEPTH,
    CLAMP_BOW_CLEARANCE_WIDTH,
    CLAMP_BOW_CLEARANCE_Y_FRONT,
    CLAMP_BOW_CLEARANCE_Y_REAR,
    CLAMP_BOW_CLEARANCE_Z,
    CLAMP_FOOT_CLEARANCE_DEPTH,
    CLAMP_FOOT_CLEARANCE_WIDTH,
    CLAMP_FOOT_CLEARANCE_Y_REAR,
    CLAMP_FOOT_CLEARANCE_Z,
    EDGE_CLAMP_FOOT_CLEARANCE_Y_FRONT,
    EDGE_RAIL_CENTERS,
    SOURCE_RED,
    _CONFIGURED_PARAMETERS,
    _ConfiguredCouplerRoot,
    _parameters,
    _source_profile,
)
from models.components.hub75_frame_coupler.scpf.source_data import (
    TUBE_EDGE_BASE_PLATE_PROFILES,
    TUBE_EDGE_REAR_REFERENCE_MARK_INDICES,
    TUBE_EDGE_REAR_SUPPORT_PROFILES,
)


def _edge_guide_end_profiles(p):
    """Return six retained Edge end cuts with their two arc centers explained.

    The source stores six small guide-end cutter profiles. They occur as three
    mirrored left/right pairs. This pairing diagram is *not* a spatial stack;
    it only documents which profile mirrors which:

        pair A:   profile 1  <------ X=0 ------>  profile 2
        pair B:   profile 3  <------ X=0 ------>  profile 4
        pair C:   profile 5  <------ X=0 ------>  profile 6

    Every profile contains exactly two `arc_through` segments. The `centers`
    table below therefore has the shape:

        centers[profile_index] = (arc A center, arc B center)

    The two arcs round the two ends of that cutter profile. Left/right mirrors
    swap the winding direction, which is why each pair has complementary
    `clockwise` values.

    Exact positions remain parameter-owned; this function only replaces the
    retained three-point arcs with stable symbolic center-point arcs.
    """
    profiles = _source_profile("edge", "guide_end", p)

    u = p["edge_end_u"]
    run = p["edge_end_run"]
    g = p["edge_end_g"]
    outer_offset = p["edge_or"] - p["mid_wall"]
    inner_level = p["edge_end_inner"] + p["mid_fit"]
    ix = p["mid_ix"]
    rear_level = p["mid_fit"] - p["edge_end_rear"]

    centers = (
        # Pair A: horizontal inner-level end cuts.
        (
            (-u, -(inner_level - outer_offset)),          # profile 1, arc A
            (-(u + run), -(inner_level + g)),             # profile 1, arc B
        ),
        (
            (u, -(inner_level - outer_offset)),           # profile 2, arc A
            ((u + run), -(inner_level + g)),              # profile 2, arc B
        ),

        # Pair B: orthogonal stem end cuts.
        (
            (-(ix - outer_offset), -u),                   # profile 3, arc A
            (-(ix + g), -(u + run)),                      # profile 3, arc B
        ),
        (
            ((ix - outer_offset), -u),                    # profile 4, arc A
            ((ix + g), -(u + run)),                       # profile 4, arc B
        ),

        # Pair C: rear-level end cuts.
        (
            (-u, rear_level - outer_offset),              # profile 5, arc A
            (-(u + run), rear_level + g),                 # profile 5, arc B
        ),
        (
            (u, rear_level - outer_offset),               # profile 6, arc A
            ((u + run), rear_level + g),                  # profile 6, arc B
        ),
    )

    # Mirroring a 2D arc reverses winding. Each right-hand profile therefore uses
    # the complementary winding of its left-hand partner.
    clockwise = (
        (False, True),   # profile 1
        (True, False),   # profile 2 = mirror of profile 1
        (True, False),   # profile 3
        (False, True),   # profile 4 = mirror of profile 3
        (True, False),   # profile 5
        (False, True),   # profile 6 = mirror of profile 5
    )

    converted = []
    for profile_index, profile in enumerate(profiles):
        arc_index = 0
        segments = []
        for segment in profile["segments"]:
            if segment["kind"] != "arc_through":
                segments.append(segment)
                continue
            row = dict(segment)
            row["kind"] = "arc"
            row.pop("through", None)
            row["center"] = centers[profile_index][arc_index]
            row["clockwise"] = clockwise[profile_index][arc_index]
            arc_index += 1
            segments.append(row)
        converted.append({"start": profile["start"], "segments": segments})
    return converted


def _cut_edge_guide_end_rounding(body, *, p):
    """Apply the three retained left/right guide-end mirror pairs.

    These six cutters are mirror geometry, not an ordinary rectangular pattern.
    Forge #678 tracks standalone connected-profile Sketch mirror support; until
    that is available the retained source pairs stay explicit.
    """
    for index, profile in enumerate(_edge_guide_end_profiles(p), start=1):
        cut = _extrude_profiles(
            name=f"Edge guide-end rounding {index}",
            profiles=[profile],
            y=-p["mid_datum"],
            distance=p["mid_guide"],
        )
        body = body - cut
    return body



def _clip_edge_to_top_t(body, *, p):
    """Apply the historical/native TOP-edge T window to the rounded plus."""
    bar_top = p["mid_wall"] + p["mid_fit"] - p["edge_end_rear"]
    clip_z = bar_top + 1.0

    half_width = p["mid_size"] / 2.0 + 10.0
    top = p["mid_size"] + 40.0
    profile = {
        "start": [-half_width, clip_z],
        "segments": [
            {"kind": "line", "end": [half_width, clip_z]},
            {"kind": "line", "end": [half_width, top]},
            {"kind": "line", "end": [-half_width, top]},
            {"kind": "line", "end": [-half_width, clip_z]},
        ],
    }
    cutter = _extrude_profiles(
        name="Edge outside-stem T clip",
        profiles=[profile],
        y=-p["mid_datum"] - p["mid_base"] - 1.0,
        distance=p["mid_base"] + p["mid_guide"] + 2.0,
    )
    return body - cutter


def _build_edge_coupler(*, p, reference_ticks=False, reference_holes=False):
    """Build the Edge coupler in physical construction order.

    1. Extrude the base profile.
    2. Extrude the guide stock from the same outline.
    3. Add support around the two locator/bushing positions.
    4. Remove the outside stem to obtain the Edge T shape.
    5. Drill the two mounting-hole stacks.
    6. Add optional reference marks/holes.
    7. Shape the guide relief/end rounds and open bushing clearances.
    8. Add the locator bosses and pins.
    9. Add the tapered seam guide.

    Unlike Center, the source does not provide separate Edge guide islands.
    Edge starts from the same outline for base and guide stock; later relief
    cuts turn that stock into the final guide geometry.
    """
    datum = p["mid_datum"]
    base_depth = p["mid_base"]
    guide_depth = p["mid_guide"]
    mount_z = -p["edge_screw_in"]
    support_z = mount_z - p["mid_bushing_z"]
    support_r = p["mid_bushing_r"] + p["mid_bushing_gap"] + p["mid_wall"]
    left_screw_x = -p["mid_screw_x"]
    pair_spacing = 2.0 * p["mid_screw_x"]

    # 1. Base profile -> base extrusion.
    # 2. The same profile -> guide stock extrusion.
    # 3. Reinforce the two locator/bushing positions with one source stack
    #    patterned to the symmetric X position.
    profiles = _source_profile("edge", "base", p)
    body = _extrude_profiles(
        name="edge base profile",
        profiles=profiles,
        y=-datum,
        distance=-base_depth,
    )
    guide = _extrude_profiles(
        name="edge guide stock",
        profiles=profiles,
        y=-datum,
        distance=guide_depth,
    )
    body = body + guide

    support_base = Cylinder(
        d=2.0 * support_r,
        h=base_depth,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum - base_depth / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body + support_base

    support_guide = Cylinder(
        d=2.0 * support_r,
        h=guide_depth,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum + guide_depth / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body + support_guide
    body = body.rectangular_pattern(
        (support_base, support_guide),
        count=2,
        spacing=pair_spacing,
        direction=Axis.X,
    )
    # 4. Remove the outside (+Z) stem from the rounded cross:
    #
    #          source                 retained Edge
    #             |                     xxxxx
    #         ----+----              ----+----
    #             |                     |
    #
    # The cutter is deliberately much larger than the stem so this is a
    # topological "keep the inward T" operation, not a dimensioned trim.
    body = _clip_edge_to_top_t(body, p=p)

    # 5. Drill both symmetric mounting-hole stacks. Each X position gets the same
    # coaxial Y stack:
    #
    #   rear (-Y)                              panel datum
    #       <---------------------------------------|
    #     [relief]
    #     [----------- screw bore ----------------]
    #     [---------- tube clearance -------------]
    #
    # Exact diameters/depths remain parameter-owned.
    screw_bore = Cylinder(
        d=p["mid_screw_d"],
        h=base_depth + 0.2,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum - base_depth / 2.0,
        mount_z,
        anchor=Anchor.CENTER,
    )
    rear_relief = Cylinder(
        d=p["mid_screw_d"] + 0.8,
        h=0.2,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum - base_depth + 0.1,
        mount_z,
        anchor=Anchor.CENTER,
    )
    tube_clearance = Cylinder(
        d=2.0 * (p["mid_tube_r"] + p["mid_tube_gap"]),
        h=p["mid_tube_depth"],
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum - p["mid_tube_depth"] / 2.0,
        mount_z,
        anchor=Anchor.CENTER,
    )
    body = body - screw_bore
    body = body - rear_relief
    body = body - tube_clearance
    body = body.rectangular_pattern(
        (screw_bore, rear_relief, tube_clearance),
        count=2,
        spacing=pair_spacing,
        direction=Axis.X,
    )

    # 6. Optional reference marks/holes on the rear base face.
    body = _apply_reference_pattern(
        body,
        p=p,
        profile_key="edge",
        reference_ticks=reference_ticks,
        reference_holes=reference_holes,
    )

    # 7. Shape the guide: tapered relief, rounded ends, then bushing clearances.
    body = _cut_tapered_rail_relief(
        body,
        p=p,
        profile_key="edge",
    )
    body = _cut_edge_guide_end_rounding(body, p=p)
    bushing_clearance = Cylinder(
        d=2.0 * (p["mid_bushing_r"] + p["mid_bushing_gap"]),
        h=guide_depth + 0.1,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum + guide_depth / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body - bushing_clearance
    body = body.rectangular_pattern(
        bushing_clearance,
        count=2,
        spacing=pair_spacing,
        direction=Axis.X,
    )

    # 8. Add the paired locator boss + pin stacks on the panel side:
    #
    #      x=-screw_x                         x=+screw_x
    #          |                                  |
    #      [pad]-[pin]                        [pad]-[pin]    -> +Y
    #
    # Both use support_z, matching the guide-clearance axes above.
    locator_pad = Cylinder(
        d=2.0 * p["mid_pad_r"],
        h=p["mid_pad_h"],
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum + p["mid_pad_h"] / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body + locator_pad

    locator_pin = Cylinder(
        d=2.0 * p["mid_pin_r"],
        h=p["mid_pin_h"],
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        left_screw_x,
        -datum + p["mid_pad_h"] + p["mid_pin_h"] / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body + locator_pin
    body = body.rectangular_pattern(
        (locator_pad, locator_pin),
        count=2,
        spacing=pair_spacing,
        direction=Axis.X,
    )

    # 9. Add the shallow tapered seam guide.
    return _join_tapered_seam_guide(
        body,
        p=p,
        profile_key="edge",
    )


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerEdge:
    """Reusable straight frame-edge coupler."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_edge_coupler(
            p=p,
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        body = _cut_panel_pin_pass_through(body, p)
        return body.with_appearance(SOURCE_RED)



def _cut_edge_clamp_foot_clearances(body):
    """Cut the two rectangular clamp-foot insertion clearances.

    XY sketch, schematic:

                         +Y
                          ^
              +------+    |    +------+
              |      |    |    |      |
              +------+    |    +------+
                 -20      0       +20      -> +X

    This is a true fixed two-instance CAD pattern. Forge #698 tracks stable
    pattern-source identity for standalone Sketch extrusions; until then both
    profiles stay explicit in one extrusion.
    """
    half = CLAMP_FOOT_CLEARANCE_WIDTH / 2.0
    with Sketch(
        name="Vrijloop voor naar binnen geplaatste klemmen",
        plane="XY",
        offset=CLAMP_FOOT_CLEARANCE_Z,
    ) as sketch:
        for center_x in EDGE_RAIL_CENTERS:
            p0 = (center_x - half, CLAMP_FOOT_CLEARANCE_Y_REAR)
            contour = sketch.profile(start=p0)
            contour.line_to((center_x + half, CLAMP_FOOT_CLEARANCE_Y_REAR))
            contour.line_to((center_x + half, EDGE_CLAMP_FOOT_CLEARANCE_Y_FRONT))
            contour.line_to((center_x - half, EDGE_CLAMP_FOOT_CLEARANCE_Y_FRONT))
            contour.line_to(p0)
            contour.close()
    return body - sketch.extrude(CLAMP_FOOT_CLEARANCE_DEPTH)


def _cut_edge_clamp_bow_clearances(body):
    """Cut the shallow paired clearances for the inside clamp bows.

    The layout matches the foot-clearance pair above, but this Sketch sits
    higher in Z and spans the much shallower bow-clearance depth. It is also a
    true fixed CAD pattern and remains expanded only because of Forge #698.
    """
    half = CLAMP_BOW_CLEARANCE_WIDTH / 2.0
    with Sketch(
        name="Vrijloop voor klemboog aan de binnenzijde",
        plane="XY",
        offset=CLAMP_BOW_CLEARANCE_Z,
    ) as sketch:
        for center_x in EDGE_RAIL_CENTERS:
            p0 = (center_x - half, CLAMP_BOW_CLEARANCE_Y_REAR)
            contour = sketch.profile(start=p0)
            contour.line_to((center_x + half, CLAMP_BOW_CLEARANCE_Y_REAR))
            contour.line_to((center_x + half, CLAMP_BOW_CLEARANCE_Y_FRONT))
            contour.line_to((center_x - half, CLAMP_BOW_CLEARANCE_Y_FRONT))
            contour.line_to(p0)
            contour.close()
    return body - sketch.extrude(CLAMP_BOW_CLEARANCE_DEPTH)


def _add_edge_tube_rear_support(body, *, p, reference_ticks=False):
    """Final active Edge rear support/base/reference chain #226-230."""
    rear_support = _extrude_profiles_together(
        name="Symmetrische bulten met R5-overgangen",
        profiles=TUBE_EDGE_REAR_SUPPORT_PROFILES,
        y=-17.5,
        distance=2.45,
    )
    body = body + rear_support

    base_plate = _extrude_profiles_together(
        name="Doorgetrokken basisplaat rondom de twee klemmen",
        profiles=TUBE_EDGE_BASE_PLATE_PROFILES,
        y=-15.15,
        distance=3.9,
    )
    body = body + base_plate

    if reference_ticks:
        # These two retained loops are part of the same reference-mark pattern.
        # Keep the source-owned expansion until derived pattern counts are
        # supported by Forge #694.
        rear_marks = [
            _source_profile("edge", "marks", p)[index]
            for index in TUBE_EDGE_REAR_REFERENCE_MARK_INDICES
        ]
        reference_cut = _extrude_profiles_together(
            name="Referentiepatroon op symmetrische rug",
            profiles=rear_marks,
            y=-(p["mid_datum"] + p["mid_base"] + 0.05),
            distance=cadmath.min(p["ref_mark_depth"], p["mid_base"] - 0.2) + 0.05,
        )
        body = body - reference_cut
    return body



def _add_edge_rail_interface(body, *, p, reference_ticks=False):
    """Existing active rail interface #189/#191/#195/#198 plus #226-230."""
    body = _cut_edge_clamp_foot_clearances(body)

    body = _add_rail(body, *EDGE_RAIL_CENTERS)

    body = _cut_edge_clamp_bow_clearances(body)

    body = _chamfer_rail_entries(body, *EDGE_RAIL_CENTERS)
    return _add_edge_tube_rear_support(
        body,
        p=p,
        reference_ticks=reference_ticks,
    )


def _add_edge_receiver_interface(body, *, p, reference_ticks=False):
    """Alternate source interface with female receivers instead of rails."""
    body = _cut_edge_clamp_foot_clearances(body)
    body = _cut_edge_clamp_bow_clearances(body)
    body = _add_edge_tube_rear_support(
        body,
        p=p,
        reference_ticks=reference_ticks,
    )
    return _add_receiver_interface(body, *EDGE_RAIL_CENTERS)


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerEdgeTube:
    """Configured Edge coupler with the final active two-clamp tube interface."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_edge_coupler(
            p=p,
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        body = _cut_panel_pin_pass_through(body, p)
        return _add_edge_rail_interface(
            body,
            p=p,
            reference_ticks=self.reference_ticks,
        ).with_appearance(SOURCE_RED)




@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerEdgeTubeReceiver:
    """Configured Edge tube coupler with two female dovetail receivers."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_edge_coupler(
            p=p,
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        body = _cut_panel_pin_pass_through(body, p)
        return _add_edge_receiver_interface(
            body,
            p=p,
            reference_ticks=self.reference_ticks,
        ).with_appearance(SOURCE_RED)



class Hub75FrameCouplerEdgeModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerEdge)
    suppress_panel_pin = True

class Hub75FrameCouplerEdgeTubeModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerEdgeTube)
    suppress_panel_pin = True


class Hub75FrameCouplerEdgeTubeReceiverModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerEdgeTubeReceiver)
    suppress_panel_pin = True
