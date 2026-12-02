r"""Center HUB75 frame-coupler implementation.

Functional XZ layout -- schematic, not to scale.

The Center coupler is symmetric about both sketch axes. The base and four guide
regions are now authored explicitly in drawing order so the shape can be read
from this file. Forge #678 is the later path to reduce the four repeated guide
quadrants to one authored quadrant plus native mirrors.

Base / guide regions:

                    +Z
                     ^
                     |
               [ guide ] [ guide ]
                     \   /
              ---------+---------> +X
                     /   \
               [ guide ] [ guide ]

Important feature axes:

                    +Z
                     ^
                     |
          G/L  o     |                 o = mounting bore axis
                     |                 G = guide-clearance axis
       o-------------+-------------o   L = locator pad/pin axis
                     |
                     |     o  G/L
                     +-----------------> +X

The mounting bores lie on z=0 at +/-mid_screw_x. Guide clearances and locator
bosses share the diagonal bushing positions:
(-mid_screw_x, +mid_bushing_z) and
(+mid_screw_x, -mid_bushing_z).

Y is panel depth. Base material is extruded behind the panel datum (-Y);
guide/locator geometry grows toward the panel/guide side (+Y).
"""

from dataclasses import dataclass

from scpf import Anchor, Axis, Cylinder, Sketch, component

from models.components.hub75_frame_coupler.scpf.features import (
    _apply_reference_pattern,
    _join_tapered_seam_guide,
)
from models.components.hub75_frame_coupler.scpf.parameters import (
    SOURCE_RED,
    _CONFIGURED_PARAMETERS,
    _ConfiguredCouplerRoot,
    _parameters,
)


def _physical_xz_to_sketch_point(x, z):
    """Convert one physical (X, Z) point to the XZ Sketch point (X, -Z).

    SolidCraft's XZ sketch plane flips physical Z into sketch V. Keeping that
    conversion in one clearly named local helper prevents every contour point
    from hiding the same sign convention.
    """
    return (x, -z)


def _author_center_base(sketch, p):
    """Draw the rounded-plus base as one connected contour in drawing order."""
    half = p["mid_size"] / 2.0
    x = p["mid_x"]
    z = p["mid_z"]
    outer_r = p["mid_outer_r"]
    inner_r = p["mid_inner_r"]
    inner_x = x + inner_r
    inner_z = z + inner_r

    # Start on the upper-left arm and walk clockwise around the complete plus.
    start = _physical_xz_to_sketch_point(-x, half - outer_r)
    contour = sketch.profile(start=start)

    # Top arm: outer corner -> straight top -> outer corner.
    contour.arc_center_to(
        _physical_xz_to_sketch_point(-x + outer_r, half),
        center=_physical_xz_to_sketch_point(-p["mid_Ox"], p["mid_oe"]),
        clockwise=False,
    )
    contour.line_to(_physical_xz_to_sketch_point(x - outer_r, half))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(x, half - outer_r),
        center=_physical_xz_to_sketch_point(p["mid_Ox"], p["mid_oe"]),
        clockwise=False,
    )

    # Upper-right re-entrant corner into the right arm.
    contour.line_to(_physical_xz_to_sketch_point(x, z + inner_r))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(x + inner_r, z),
        center=_physical_xz_to_sketch_point(inner_x, inner_z),
        clockwise=True,
    )

    # Right arm: top shoulder -> outside end -> bottom shoulder.
    contour.line_to(_physical_xz_to_sketch_point(half - outer_r, z))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(half, z - outer_r),
        center=_physical_xz_to_sketch_point(p["mid_oe"], p["mid_Oz"]),
        clockwise=False,
    )
    contour.line_to(_physical_xz_to_sketch_point(half, -z + outer_r))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(half - outer_r, -z),
        center=_physical_xz_to_sketch_point(p["mid_oe"], -p["mid_Oz"]),
        clockwise=False,
    )

    # Lower-right re-entrant corner into the bottom arm.
    contour.line_to(_physical_xz_to_sketch_point(x + inner_r, -z))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(x, -z - inner_r),
        center=_physical_xz_to_sketch_point(inner_x, -inner_z),
        clockwise=True,
    )

    # Bottom arm.
    contour.line_to(_physical_xz_to_sketch_point(x, -half + outer_r))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(x - outer_r, -half),
        center=_physical_xz_to_sketch_point(p["mid_Ox"], -p["mid_oe"]),
        clockwise=False,
    )
    contour.line_to(_physical_xz_to_sketch_point(-x + outer_r, -half))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(-x, -half + outer_r),
        center=_physical_xz_to_sketch_point(-p["mid_Ox"], -p["mid_oe"]),
        clockwise=False,
    )

    # Lower-left re-entrant corner into the left arm.
    contour.line_to(_physical_xz_to_sketch_point(-x, -z - inner_r))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(-x - inner_r, -z),
        center=_physical_xz_to_sketch_point(-inner_x, -inner_z),
        clockwise=True,
    )

    # Left arm.
    contour.line_to(_physical_xz_to_sketch_point(-half + outer_r, -z))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(-half, -z + outer_r),
        center=_physical_xz_to_sketch_point(-p["mid_oe"], -p["mid_Oz"]),
        clockwise=False,
    )
    contour.line_to(_physical_xz_to_sketch_point(-half, z - outer_r))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(-half + outer_r, z),
        center=_physical_xz_to_sketch_point(-p["mid_oe"], p["mid_Oz"]),
        clockwise=False,
    )

    # Upper-left re-entrant corner closes the walk back into the top arm.
    contour.line_to(_physical_xz_to_sketch_point(-x - inner_r, z))
    contour.arc_center_to(
        _physical_xz_to_sketch_point(-x, z + inner_r),
        center=_physical_xz_to_sketch_point(-inner_x, inner_z),
        clockwise=True,
    )
    contour.line_to(start)
    contour.close()


def _author_center_guides(sketch, p):
    r"""Draw the four disconnected guide contours, quadrant by quadrant.

    Read any one quadrant as the same contour walk. Using the +X/+Z guide as
    the canonical example:

                              +Z
                               ^
                               |
                       J2 o----+----o S
                           \       /
                            o J   o T
                            |      \
                            o C     o O
                             \     |
                              o U   o I1
                               \   /
                                o P
                                |
                                o I2
                               |
                               +------------> +X

      S  = start at (Cx, iz)
      T  = first guide transition (Tx, Tz)
      O  = outer arm contact at (oe, z)
      I1 = straight approach to the inner elbow
      I2 = end of the inner elbow
      P  = straight shoulder point at (x, oe)
      U  = outer-guide transition (Ux, Uz)
      C  = second guide transition at (ix, Cz)
      J  = straight junction approach at (ix, jz)
      J2 = junction round end at (jx, iz)

    Drawing order is therefore:

        S --arc--> T --arc--> O --line--> I1 --arc--> I2
          --line--> P --arc--> U --arc--> C --line--> J
          --arc--> J2 --line--> S

    The other three guide profiles use the same path with X and/or Z signs reflected.
    Their arc winding changes accordingly. This explicit duplication is
    temporary until Forge #678 can mirror one authored quadrant natively.

    Diagram and labels are schematic; the parameter expressions below remain
    the dimensional source of truth.
    """
    x = p["mid_x"]
    z = p["mid_z"]
    inner_r = p["mid_inner_r"]
    inner_x = x + inner_r
    inner_z = z + inner_r

    # Bottom-left guide (-X, -Z).
    start = _physical_xz_to_sketch_point(-p["mid_Cx"], -p["mid_iz"])
    guide = sketch.profile(start=start)
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_Tx"], -p["mid_Tz"]),
        center=_physical_xz_to_sketch_point(-p["mid_Cx"], -p["mid_Gz"]),
        clockwise=True,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_oe"], -z),
        center=_physical_xz_to_sketch_point(-p["mid_oe"], -p["mid_Oz"]),
        clockwise=True,
    )
    guide.line_to(_physical_xz_to_sketch_point(-x - inner_r, -z))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-x, -z - inner_r),
        center=_physical_xz_to_sketch_point(-inner_x, -inner_z),
        clockwise=False,
    )
    guide.line_to(_physical_xz_to_sketch_point(-x, -p["mid_oe"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_Ux"], -p["mid_Uz"]),
        center=_physical_xz_to_sketch_point(-p["mid_Ox"], -p["mid_oe"]),
        clockwise=True,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_ix"], -p["mid_Cz"]),
        center=_physical_xz_to_sketch_point(-p["mid_Gx"], -p["mid_Cz"]),
        clockwise=True,
    )
    guide.line_to(_physical_xz_to_sketch_point(-p["mid_ix"], -p["mid_jz"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_jx"], -p["mid_iz"]),
        center=_physical_xz_to_sketch_point(-p["mid_jx"], -p["mid_jz"]),
        clockwise=True,
    )
    guide.line_to(start)
    guide.close()

    # Top-left guide (-X, +Z).
    start = _physical_xz_to_sketch_point(-p["mid_Cx"], p["mid_iz"])
    guide = sketch.profile(start=start)
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_Tx"], p["mid_Tz"]),
        center=_physical_xz_to_sketch_point(-p["mid_Cx"], p["mid_Gz"]),
        clockwise=False,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_oe"], z),
        center=_physical_xz_to_sketch_point(-p["mid_oe"], p["mid_Oz"]),
        clockwise=False,
    )
    guide.line_to(_physical_xz_to_sketch_point(-x - inner_r, z))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-x, z + inner_r),
        center=_physical_xz_to_sketch_point(-inner_x, inner_z),
        clockwise=True,
    )
    guide.line_to(_physical_xz_to_sketch_point(-x, p["mid_oe"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_Ux"], p["mid_Uz"]),
        center=_physical_xz_to_sketch_point(-p["mid_Ox"], p["mid_oe"]),
        clockwise=False,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_ix"], p["mid_Cz"]),
        center=_physical_xz_to_sketch_point(-p["mid_Gx"], p["mid_Cz"]),
        clockwise=False,
    )
    guide.line_to(_physical_xz_to_sketch_point(-p["mid_ix"], p["mid_jz"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(-p["mid_jx"], p["mid_iz"]),
        center=_physical_xz_to_sketch_point(-p["mid_jx"], p["mid_jz"]),
        clockwise=False,
    )
    guide.line_to(start)
    guide.close()

    # Bottom-right guide (+X, -Z).
    start = _physical_xz_to_sketch_point(p["mid_Cx"], -p["mid_iz"])
    guide = sketch.profile(start=start)
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_Tx"], -p["mid_Tz"]),
        center=_physical_xz_to_sketch_point(p["mid_Cx"], -p["mid_Gz"]),
        clockwise=False,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_oe"], -z),
        center=_physical_xz_to_sketch_point(p["mid_oe"], -p["mid_Oz"]),
        clockwise=False,
    )
    guide.line_to(_physical_xz_to_sketch_point(x + inner_r, -z))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(x, -z - inner_r),
        center=_physical_xz_to_sketch_point(inner_x, -inner_z),
        clockwise=True,
    )
    guide.line_to(_physical_xz_to_sketch_point(x, -p["mid_oe"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_Ux"], -p["mid_Uz"]),
        center=_physical_xz_to_sketch_point(p["mid_Ox"], -p["mid_oe"]),
        clockwise=False,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_ix"], -p["mid_Cz"]),
        center=_physical_xz_to_sketch_point(p["mid_Gx"], -p["mid_Cz"]),
        clockwise=False,
    )
    guide.line_to(_physical_xz_to_sketch_point(p["mid_ix"], -p["mid_jz"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_jx"], -p["mid_iz"]),
        center=_physical_xz_to_sketch_point(p["mid_jx"], -p["mid_jz"]),
        clockwise=False,
    )
    guide.line_to(start)
    guide.close()

    # Top-right guide (+X, +Z).
    start = _physical_xz_to_sketch_point(p["mid_Cx"], p["mid_iz"])
    guide = sketch.profile(start=start)
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_Tx"], p["mid_Tz"]),
        center=_physical_xz_to_sketch_point(p["mid_Cx"], p["mid_Gz"]),
        clockwise=True,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_oe"], z),
        center=_physical_xz_to_sketch_point(p["mid_oe"], p["mid_Oz"]),
        clockwise=True,
    )
    guide.line_to(_physical_xz_to_sketch_point(x + inner_r, z))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(x, z + inner_r),
        center=_physical_xz_to_sketch_point(inner_x, inner_z),
        clockwise=False,
    )
    guide.line_to(_physical_xz_to_sketch_point(x, p["mid_oe"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_Ux"], p["mid_Uz"]),
        center=_physical_xz_to_sketch_point(p["mid_Ox"], p["mid_oe"]),
        clockwise=True,
    )
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_ix"], p["mid_Cz"]),
        center=_physical_xz_to_sketch_point(p["mid_Gx"], p["mid_Cz"]),
        clockwise=True,
    )
    guide.line_to(_physical_xz_to_sketch_point(p["mid_ix"], p["mid_jz"]))
    guide.arc_center_to(
        _physical_xz_to_sketch_point(p["mid_jx"], p["mid_iz"]),
        center=_physical_xz_to_sketch_point(p["mid_jx"], p["mid_jz"]),
        clockwise=True,
    )
    guide.line_to(start)
    guide.close()


@component(include=_CONFIGURED_PARAMETERS)
@dataclass
class Hub75FrameCouplerCenter:
    """Reusable frame-coupler component at the panel seam midpoint."""

    mid_size: float = 80.0
    mid_wall: float = 4.0
    mid_base: float = 3.0
    mid_guide: float = 6.0
    reference_ticks: bool = False
    reference_holes: bool = False

    def build(self):
        """Build the Center coupler in physical construction order.

        1. Draw and extrude the base profile.
        2. Draw and extrude the separate guide profiles.
        3. Cut clearance around the two locator/bushing positions.
        4. Drill the two mounting-hole stacks.
        5. Add the locator bosses and pins.
        6. Add the tapered seam guide.
        7. Add optional reference marks/holes.
        """
        p = _parameters(self)
        datum = p["mid_datum"]
        base_depth = p["mid_base"]
        guide_depth = p["mid_guide"]
        screw_d = p["mid_screw_d"]

        # 1. Base profile -> base extrusion.
        with Sketch(name="Center base profile", plane="XZ", offset=-datum) as sketch:
            _author_center_base(sketch, p)
        base = sketch.extrude(-base_depth)

        # 2. Separate guide profiles -> guide extrusion.
        # The four guide regions are intentionally explicit until Forge #678 can
        # replace these repeated quadrants with one profile plus native mirrors.
        with Sketch(
            name="Center guide profiles",
            plane="XZ",
            offset=-datum - 0.05,
        ) as sketch:
            _author_center_guides(sketch, p)
        guide = sketch.extrude(guide_depth + 0.05)
        body = base + guide

        # 3. Cut the circular guide clearances around the locator/bushing axes.
        # This is a true two-instance diagonal repeat, but both X and Z come
        # from retained source expressions. Forge v0.27 accepts only a fixed
        # numeric pattern direction, so keep the two positions explicit rather
        # than freeze that source relation into duplicated constants.
        for x, z in (
            (-p["mid_screw_x"], p["mid_bushing_z"]),
            (p["mid_screw_x"], -p["mid_bushing_z"]),
        ):
            body = body - Cylinder(
                d=2.0 * (p["mid_bushing_r"] + p["mid_bushing_gap"]),
                h=guide_depth + 0.1,
                axis=Axis.Y,
                anchor=Anchor.CENTER,
            ).at(
                x,
                -datum + guide_depth / 2.0,
                z,
                anchor=Anchor.CENTER,
            )

        # 4. Drill the two mounting-hole stacks. Each position has three
        # coaxial cutters:
        #
        #   rear / base side (-Y)                 panel datum
        #          <-----------------------------------|
        #       [rear relief]
        #       [--------- screw bore ---------------]
        #       [---------- tube clearance -----------]
        #
        # The drawing is schematic: exact depths remain parameter-owned.
        # Keeping the three cuts together makes the mechanical stack obvious.
        left_screw_x = -p["mid_screw_x"]
        mount_spacing = 2.0 * p["mid_screw_x"]

        screw_bore = Cylinder(
            d=screw_d,
            h=base_depth + 0.2,
            axis=Axis.Y,
            anchor=Anchor.CENTER,
        ).at(
            left_screw_x,
            -datum - base_depth / 2.0,
            0.0,
            anchor=Anchor.CENTER,
        )
        rear_relief = Cylinder(
            d=screw_d + 0.8,
            h=0.2,
            axis=Axis.Y,
            anchor=Anchor.CENTER,
        ).at(
            left_screw_x,
            -datum - base_depth + 0.1,
            0.0,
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
            0.0,
            anchor=Anchor.CENTER,
        )
        body = body - screw_bore
        body = body - rear_relief
        body = body - tube_clearance
        body = body.rectangular_pattern(
            (screw_bore, rear_relief, tube_clearance),
            count=2,
            spacing=mount_spacing,
            direction=Axis.X,
        )

        # 5. Add the locator boss + pin at both diagonal guide positions:
        #
        #   panel datum                          +Y
        #       |------------------------------->
        #       |==== pad ====|--- pin --->
        #
        # pad_h and pin_h remain the dimensional source of truth.
        # This uses the same source-derived diagonal pair as step 3 and stays
        # explicit for the same pattern-direction reason.
        for x, z in (
            (-p["mid_screw_x"], p["mid_bushing_z"]),
            (p["mid_screw_x"], -p["mid_bushing_z"]),
        ):
            body = body + Cylinder(
                d=2.0 * p["mid_pad_r"],
                h=p["mid_pad_h"],
                axis=Axis.Y,
                anchor=Anchor.CENTER,
            ).at(
                x,
                -datum + p["mid_pad_h"] / 2.0,
                z,
                anchor=Anchor.CENTER,
            )
            body = body + Cylinder(
                d=2.0 * p["mid_pin_r"],
                h=p["mid_pin_h"],
                axis=Axis.Y,
                anchor=Anchor.CENTER,
            ).at(
                x,
                -datum + p["mid_pad_h"] + p["mid_pin_h"] / 2.0,
                z,
                anchor=Anchor.CENTER,
            )

        # 6. Add the shallow tapered seam guide.
        body = _join_tapered_seam_guide(
            body,
            p=p,
            profile_key="center",
            steps=8,
        )

        # 7. Optional reference marks/holes; these are inspection aids.
        body = _apply_reference_pattern(
            body,
            p=p,
            profile_key="center",
            reference_ticks=self.reference_ticks,
            reference_holes=self.reference_holes,
        )
        return body.with_appearance(SOURCE_RED)


class Hub75FrameCouplerCenterModel(_ConfiguredCouplerRoot):
    component_type = staticmethod(Hub75FrameCouplerCenter)
