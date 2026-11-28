"""Corner HUB75 frame-coupler implementation and tube variants.

Functional orientation -- schematic, not to scale.

Corner Left and Corner Right currently retain their own accepted source
profiles. Their functional side is selected by the sign of the mounting X
coordinate:

                         +X
                          ->

    Corner Right                     Corner Left

       o-----------+                 +-----------o
   -mid_screw_x    0                 0     +mid_screw_x

    o = mounting bore
        guide-clearance axis
        locator pad/pin axis

The right-hand family additionally carries the suppressible panel-pin
pass-through feature. Left-hand variants do not.

For tube variants the interface follows the same sign convention in XY:

                         +X
                          ->

    Right receiver/rail               Left receiver/rail

          [R]-----------+             +-----------[R]
        center=-7       0             0          center=+7

The long tube-clearance cutter runs along X. The rail/receiver profile itself
is authored in XY and extruded in Z; see features.py for those profile diagrams.
"""

from dataclasses import dataclass

from scpf import Anchor, Axis, Cylinder, Sketch, component

from models.components.hub75_frame_coupler.scpf.features import (
    _add_rail,
    _chamfer_rail_entries,
    _add_receiver_interface,
    _apply_reference_pattern,
    _cut_panel_pin_pass_through,
    _cut_tapered_rail_relief,
    _extrude_profiles,
)
from models.components.hub75_frame_coupler.scpf.parameters import (
    CLAMP_FOOT_CLEARANCE_WIDTH,
    CLAMP_FOOT_CLEARANCE_Y_REAR,
    CLAMP_FOOT_CLEARANCE_Z,
    CORNER_CLAMP_FOOT_CLEARANCE_Y_FRONT,
    CORNER_LEFT_RAIL_CENTER,
    CORNER_RIGHT_RAIL_CENTER,
    SOURCE_RED,
    TUBE_AXIS_Y,
    TUBE_AXIS_Z,
    TUBE_CLEARANCE_DIAMETER,
    TUBE_CLEARANCE_LENGTH,
    _CONFIGURED_PARAMETERS,
    _ConfiguredCouplerRoot,
    _parameters,
    _source_profile,
)


def _build_corner_coupler(
    *,
    p,
    profile_key,
    relief_key,
    screw_x,
    reference_ticks=False,
    reference_holes=False,
):
    """Build one left/right Corner coupler in construction order.

    1. Extrude the Corner base profile.
    2. Extrude guide stock from the same outline.
    3. Add support around the side-owned locator/bushing position.
    4. Drill the mounting-hole stack.
    5. Add optional reference marks/holes.
    6. Shape the guide relief and open its bushing clearance.
    7. Add the locator boss and pin.

    Left and Right use the same sequence; `screw_x` selects which side owns
    the mounting/guide/locator stack.
    """
    datum = p["mid_datum"]
    base_depth = p["mid_base"]
    guide_depth = p["mid_guide"]
    mount_z = -p["edge_screw_in"]
    support_z = mount_z - p["mid_bushing_z"]
    support_r = p["mid_bushing_r"] + p["mid_bushing_gap"] + p["mid_wall"]

    # 1. Base profile -> base extrusion.
    # 2. The same outline -> guide stock extrusion.
    # 3. Reinforce the single side-owned locator/bushing position:
    #
    #       Right                           Left
    #
    #         o----------+              +----------o
    #      screw_x < 0   0              0   screw_x > 0
    #
    # The same sign is reused by the bore, guide clearance and locator stack.
    profiles = _source_profile(profile_key, "base", p)
    body = _extrude_profiles(
        name=f"{profile_key} base profile",
        profiles=profiles,
        y=-datum,
        distance=-base_depth,
    )
    guide = _extrude_profiles(
        name=f"{profile_key} guide stock",
        profiles=profiles,
        y=-datum,
        distance=guide_depth,
    )
    body = body + guide
    body = body + Cylinder(
        d=2.0 * support_r,
        h=base_depth,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum - base_depth / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body + Cylinder(
        d=2.0 * support_r,
        h=guide_depth,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum + guide_depth / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )

    # 4. Drill the one Corner mounting-hole stack along Y:
    #
    #   rear/base side (-Y)                  panel datum
    #          <----------------------------------|
    #       [rear relief]
    #       [--------- screw bore --------------]
    #       [---------- tube clearance ---------]
    #
    # The later locator stack is on support_z, not on this mount_z row.
    body = body - Cylinder(
        d=p["mid_screw_d"],
        h=base_depth + 0.2,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum - base_depth / 2.0 + (base_depth - base_depth) / 2.0,
        mount_z,
        anchor=Anchor.CENTER,
    )
    body = body - Cylinder(
        d=p["mid_screw_d"] + 0.8,
        h=0.2,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum - base_depth + 0.1,
        mount_z,
        anchor=Anchor.CENTER,
    )
    body = body - Cylinder(
        d=2.0 * (p["mid_tube_r"] + p["mid_tube_gap"]),
        h=p["mid_tube_depth"],
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum - p["mid_tube_depth"] / 2.0,
        mount_z,
        anchor=Anchor.CENTER,
    )

    # 5. Optional reference marks/holes on the rear face.
    body = _apply_reference_pattern(
        body,
        p=p,
        profile_key=profile_key,
        reference_ticks=reference_ticks,
        reference_holes=reference_holes,
    )

    # 6. Shape the guide relief, then open its bushing clearance.
    body = _cut_tapered_rail_relief(
        body,
        p=p,
        profile_key=relief_key,
    )
    body = body - Cylinder(
        d=2.0 * (p["mid_bushing_r"] + p["mid_bushing_gap"]),
        h=guide_depth + 0.1,
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum + guide_depth / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )

    # 7. Add the locator boss + pin on the panel side:
    #
    #       panel datum                      +Y
    #           |----------------------------->
    #           |==== pad ====|--- pin --->
    #
    # This sits on the same support_z axis as the guide-clearance cutter.
    body = body + Cylinder(
        d=2.0 * p["mid_pad_r"],
        h=p["mid_pad_h"],
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum + p["mid_pad_h"] / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    body = body + Cylinder(
        d=2.0 * p["mid_pin_r"],
        h=p["mid_pin_h"],
        axis=Axis.Y,
        anchor=Anchor.CENTER,
    ).at(
        screw_x,
        -datum + p["mid_pad_h"] + p["mid_pin_h"] / 2.0,
        support_z,
        anchor=Anchor.CENTER,
    )
    return body


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCornerLeft:
    """Reusable left frame-corner coupler."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        return _build_corner_coupler(
            p=p,
            profile_key="corner_left",
            relief_key="corner_left",
            screw_x=p["mid_screw_x"],
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        ).with_appearance(SOURCE_RED)


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCornerRight:
    """Reusable right frame-corner coupler."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_corner_coupler(
            p=p,
            profile_key="corner_right",
            relief_key="corner_right",
            screw_x=-p["mid_screw_x"],
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        body = _cut_panel_pin_pass_through(body, p)
        return body.with_appearance(SOURCE_RED)


def _cut_corner_tube_interface_clearances(body, *, side):
    """Shared Corner insertion/tube clearances before selecting an interface.

    XY placement, schematic:

                         +X
                          ->

        right side                          left side
    tube cutter <<<<<< [R] ---- + ---- [R] >>>>>> tube cutter
                          -7    0    +7

    Only one [R] is active for a given Corner. The tube cutter is deliberately
    long along X so the same cylindrical clearance recipe can serve either
    side; side selects which half of that cutter intersects the Corner body.
    """
    if side == "left":
        interface_center = CORNER_LEFT_RAIL_CENTER
        tube_cutter_center_x = 160.0
    elif side == "right":
        interface_center = CORNER_RIGHT_RAIL_CENTER
        tube_cutter_center_x = -160.0
    else:
        raise ValueError(f"unsupported corner side {side!r}")

    # Cut the rectangular insertion pocket directly in XY. There is only one
    # active pocket for a Corner, centered on the selected left/right interface.
    half = CLAMP_FOOT_CLEARANCE_WIDTH / 2.0
    p0 = (
        interface_center - half,
        CLAMP_FOOT_CLEARANCE_Y_REAR,
    )
    with Sketch(
        name="Inschuifuitsparing voor hoekschuifklem",
        plane="XY",
        offset=CLAMP_FOOT_CLEARANCE_Z,
    ) as sketch:
        contour = sketch.profile(start=p0)
        contour.line_to((
            interface_center + half,
            CLAMP_FOOT_CLEARANCE_Y_REAR,
        ))
        contour.line_to((
            interface_center + half,
            CORNER_CLAMP_FOOT_CLEARANCE_Y_FRONT,
        ))
        contour.line_to((
            interface_center - half,
            CORNER_CLAMP_FOOT_CLEARANCE_Y_FRONT,
        ))
        contour.line_to(p0)
        contour.close()
    body = body - sketch.extrude(18.2)

    # The long tube bore runs along X. Its center is placed far outside the
    # Corner so only the relevant half of the cutter intersects the body.
    tube_clearance = Cylinder(
        d=TUBE_CLEARANCE_DIAMETER,
        h=TUBE_CLEARANCE_LENGTH,
        axis=Axis.X,
        anchor=Anchor.CENTER,
    ).at(
        tube_cutter_center_x,
        TUBE_AXIS_Y,
        TUBE_AXIS_Z,
        anchor=Anchor.CENTER,
    )
    return body - tube_clearance, interface_center


def _add_corner_rail_interface(body, *, side):
    """Existing active Corner rail interface #213/#214/#216/#217/#218."""
    body, rail_center = _cut_corner_tube_interface_clearances(body, side=side)

    body = _add_rail(body, rail_center)
    return _chamfer_rail_entries(body, rail_center)


def _add_corner_receiver_interface(body, *, side):
    """Alternate Corner interface #234-237 using one female receiver."""
    body, center = _cut_corner_tube_interface_clearances(body, side=side)
    return _add_receiver_interface(body, center)


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCornerLeftTube:
    """Configured left Corner coupler with the final active tube interface."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_corner_coupler(
            p=p,
            profile_key="corner_left",
            relief_key="corner_left",
            screw_x=p["mid_screw_x"],
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        return _add_corner_rail_interface(
            body,
            side="left",
        ).with_appearance(SOURCE_RED)


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCornerRightTube:
    """Configured right Corner coupler with the final active tube interface."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_corner_coupler(
            p=p,
            profile_key="corner_right",
            relief_key="corner_right",
            screw_x=-p["mid_screw_x"],
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        body = _cut_panel_pin_pass_through(body, p)
        return _add_corner_rail_interface(
            body,
            side="right",
        ).with_appearance(SOURCE_RED)



@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCornerLeftTubeReceiver:
    """Configured left Corner tube coupler with one female dovetail receiver."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_corner_coupler(
            p=p,
            profile_key="corner_left",
            relief_key="corner_left",
            screw_x=p["mid_screw_x"],
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        return _add_corner_receiver_interface(
            body,
            side="left",
        ).with_appearance(SOURCE_RED)


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCornerRightTubeReceiver:
    """Configured right Corner tube coupler with one female dovetail receiver."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        p = _parameters(self)
        body = _build_corner_coupler(
            p=p,
            profile_key="corner_right",
            relief_key="corner_right",
            screw_x=-p["mid_screw_x"],
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        body = _cut_panel_pin_pass_through(body, p)
        return _add_corner_receiver_interface(
            body,
            side="right",
        ).with_appearance(SOURCE_RED)


class Hub75FrameCouplerCornerLeftModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCornerLeft)


class Hub75FrameCouplerCornerRightModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCornerRight)
    suppress_panel_pin = True

class Hub75FrameCouplerCornerLeftTubeModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCornerLeftTube)


class Hub75FrameCouplerCornerRightTubeModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCornerRightTube)
    suppress_panel_pin = True

class Hub75FrameCouplerCornerLeftTubeReceiverModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCornerLeftTubeReceiver)


class Hub75FrameCouplerCornerRightTubeReceiverModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCornerRightTubeReceiver)
    suppress_panel_pin = True
