r"""Center HUB75 frame-coupler implementation.

Functional XZ layout -- schematic, not to scale.

The Center coupler is symmetric about both sketch axes. The current retained
source still supplies the complete profiles; Forge #678 is the later path to
author one quadrant and mirror it natively.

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

from scpf import component

from models.components.hub75_frame_coupler.scpf.features import (
    _apply_reference_pattern,
    _axis_y_cylinder,
    _join_tapered_seam_guide,
    _multi_profile_solid,
    _profile_solid,
    _replace_arc_through_with_centers,
)
from models.components.hub75_frame_coupler.scpf.parameters import (
    SOURCE_RED,
    _CONFIGURED_PARAMETERS,
    _ConfiguredCouplerRoot,
    _parameters,
    _source_profile,
)


def _center_base_profiles(p):
    r"""Replace the 12 retained base arcs with stable symbolic arc centers.

    The base is one closed, four-way-symmetric contour. The retained source
    walks that contour through twelve rounded transitions. The center list below
    follows that exact contour order.

    Schematic XZ walk (not to scale):

                             +Z
                              ^
                     11   12 | 1    2
                        \    |    /
                          \  |  /
                   10 -----\ | /----- 3
              -------------- + --------------> +X
                    9 -----/ | \----- 4
                          /  |  \
                        /    |    \
                       8   7 | 6    5

    Numbers are *arc-center order*, not dimensions. Opposite sectors are the
    same geometric pattern reflected through the origin.

    The first three entries show the top-to-upper-right transition:
      1: (-Ox, +oe)       left side of the top bar
      2: (+Ox, +oe)       right side of the top bar
      3: (+inner_x, +inner_z)  upper-right inner elbow

    Entries 4..12 continue clockwise around the right, bottom and left
    sectors using the same two-outer-rounds + one-inner-elbow pattern.
    Exact dimensions remain parameter-owned.
    """
    inner_x = p["mid_ix"] + p["mid_wall"] + p["mid_inner_r"]
    inner_z = p["mid_iz"] + p["mid_wall"] + p["mid_inner_r"]

    # Arc centers in retained contour order. Group comments mark the four
    # sectors of the symmetric base so the sign changes are visible.
    centers = ((
        # top sector
        (-p["mid_Ox"], p["mid_oe"]),       #  1
        (p["mid_Ox"], p["mid_oe"]),        #  2
        (inner_x, inner_z),                 #  3: inner elbow, +X/+Z

        # right / lower-right sector
        (p["mid_oe"], p["mid_Oz"]),        #  4
        (p["mid_oe"], -p["mid_Oz"]),       #  5
        (inner_x, -inner_z),                #  6: inner elbow, +X/-Z

        # bottom sector
        (p["mid_Ox"], -p["mid_oe"]),       #  7
        (-p["mid_Ox"], -p["mid_oe"]),      #  8
        (-inner_x, -inner_z),               #  9: inner elbow, -X/-Z

        # left / upper-left sector
        (-p["mid_oe"], -p["mid_Oz"]),      # 10
        (-p["mid_oe"], p["mid_Oz"]),       # 11
        (-inner_x, inner_z),                # 12: inner elbow, -X/+Z
    ),)

    # False/True is SolidCraft arc winding for the retained XZ contour.
    # Every sector repeats the same pattern: two outer rounds followed by one
    # inner elbow with opposite winding.
    clockwise = ((
        False, False, True,
        False, False, True,
        False, False, True,
        False, False, True,
    ),)
    return _replace_arc_through_with_centers(
        _source_profile("center", "base", p),
        centers,
        clockwise,
    )


def _center_guide_profiles(p):
    r"""Return four guide loops with explicit quadrant and arc-center mapping.

    Each guide island is the same six-arc pattern reflected into one XZ
    quadrant. The retained source currently stores all four loops separately;
    Forge #678 may later replace that duplication with native sketch mirrors.

    Quadrant order used by both `centers` and `clockwise`:

                             +Z
                              ^
                              |
                     Q-+      |      Q++
                   loop 2     |     loop 4
                              |
              ----------------+----------------> +X
                              |
                     Q--      |      Q+-
                   loop 1     |     loop 3
                              |

    Within *every* quadrant the six arc centers are listed in retained contour
    order A -> B -> C -> D -> E -> F:

      A = (Cx,      Gz)       guide transition
      B = (oe,      Oz)       outer round on one leg
      C = (inner_x, inner_z)  inner elbow
      D = (Ox,      oe)       outer round on the orthogonal leg
      E = (Gx,      Cz)       second guide transition
      F = (jx,      jz)       junction-side round

    The tuple signs below place A..F in the required quadrant. Reflection
    reverses 2D winding once; reflecting both X and Z reverses it twice and
    therefore restores the original winding pattern.
    """
    inner_x = p["mid_ix"] + p["mid_wall"] + p["mid_inner_r"]
    inner_z = p["mid_iz"] + p["mid_wall"] + p["mid_inner_r"]

    centers = (
        # Q-- / loop 1: lower-left
        (
            (-p["mid_Cx"], -p["mid_Gz"]),   # A
            (-p["mid_oe"], -p["mid_Oz"]),   # B
            (-inner_x, -inner_z),            # C
            (-p["mid_Ox"], -p["mid_oe"]),   # D
            (-p["mid_Gx"], -p["mid_Cz"]),   # E
            (-p["mid_jx"], -p["mid_jz"]),   # F
        ),

        # Q-+ / loop 2: upper-left
        (
            (-p["mid_Cx"], p["mid_Gz"]),    # A
            (-p["mid_oe"], p["mid_Oz"]),    # B
            (-inner_x, inner_z),             # C
            (-p["mid_Ox"], p["mid_oe"]),    # D
            (-p["mid_Gx"], p["mid_Cz"]),    # E
            (-p["mid_jx"], p["mid_jz"]),    # F
        ),

        # Q+- / loop 3: lower-right
        (
            (p["mid_Cx"], -p["mid_Gz"]),    # A
            (p["mid_oe"], -p["mid_Oz"]),    # B
            (inner_x, -inner_z),             # C
            (p["mid_Ox"], -p["mid_oe"]),    # D
            (p["mid_Gx"], -p["mid_Cz"]),    # E
            (p["mid_jx"], -p["mid_jz"]),    # F
        ),

        # Q++ / loop 4: upper-right
        (
            (p["mid_Cx"], p["mid_Gz"]),     # A
            (p["mid_oe"], p["mid_Oz"]),     # B
            (inner_x, inner_z),              # C
            (p["mid_Ox"], p["mid_oe"]),     # D
            (p["mid_Gx"], p["mid_Cz"]),     # E
            (p["mid_jx"], p["mid_jz"]),     # F
        ),
    )

    # Q-- and Q++ are related to the canonical pattern by an even number of
    # axis reflections. Q-+ and Q+- use one reflection, so every arc winding
    # is inverted.
    even_reflection_winding = (
        False, False, True, False, False, False,
    )
    one_reflection_winding = (
        True, True, False, True, True, True,
    )
    clockwise = (
        even_reflection_winding,  # Q--
        one_reflection_winding,   # Q-+
        one_reflection_winding,   # Q+-
        even_reflection_winding,  # Q++
    )
    return _replace_arc_through_with_centers(
        _source_profile("center", "guide", p),
        centers,
        clockwise,
    )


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
        p = _parameters(self)
        datum = p["mid_datum"]
        base_depth = p["mid_base"]
        guide_depth = p["mid_guide"]
        screw_d = p["mid_screw_d"]

        # Start with the accepted symmetric base contour and the four guide
        # regions. A later change may author these from mirrored source geometry;
        # this cleanup deliberately preserves the current history.
        base = _profile_solid(
            name="Center base profile",
            loops=_center_base_profiles(p),
            y=-datum,
            distance=-base_depth,
        )
        guide = _multi_profile_solid(
            name="Center guide profiles",
            loops=_center_guide_profiles(p),
            y=-datum - 0.05,
            distance=guide_depth + 0.05,
        )
        body = base + guide

        # Open the guide around the two panel-bushing positions.
        for x, z in (
            (-p["mid_screw_x"], p["mid_bushing_z"]),
            (p["mid_screw_x"], -p["mid_bushing_z"]),
        ):
            body = body - _axis_y_cylinder(
                diameter=2.0 * (p["mid_bushing_r"] + p["mid_bushing_gap"]),
                length=guide_depth + 0.1,
                x=x,
                y=-datum + guide_depth / 2.0,
                z=z,
            )

        # Drill the two mounting positions. The three coaxial cutters are:
        #
        #   rear / base side (-Y)                 panel datum
        #          <-----------------------------------|
        #       [rear relief]
        #       [--------- screw bore ---------------]
        #       [---------- tube clearance -----------]
        #
        # The drawing is schematic: exact depths remain parameter-owned.
        # Keeping the three cuts together makes the mechanical stack obvious.
        for x in (-p["mid_screw_x"], p["mid_screw_x"]):
            body = body - _axis_y_cylinder(
                diameter=screw_d,
                length=base_depth + 0.2,
                x=x,
                y=-datum - base_depth / 2.0 + (base_depth - base_depth) / 2.0,
                z=0.0,
            )
            body = body - _axis_y_cylinder(
                diameter=screw_d + 0.8,
                length=0.2,
                x=x,
                y=-datum - base_depth + 0.1,
                z=0.0,
            )
            body = body - _axis_y_cylinder(
                diameter=2.0 * (p["mid_tube_r"] + p["mid_tube_gap"]),
                length=p["mid_tube_depth"],
                x=x,
                y=-datum - p["mid_tube_depth"] / 2.0,
                z=0.0,
            )

        # Build the locator stack on the two diagonal bushing positions:
        #
        #   panel datum                          +Y
        #       |------------------------------->
        #       |==== pad ====|--- pin --->
        #
        # pad_h and pin_h remain the dimensional source of truth.
        for x, z in (
            (-p["mid_screw_x"], p["mid_bushing_z"]),
            (p["mid_screw_x"], -p["mid_bushing_z"]),
        ):
            body = body + _axis_y_cylinder(
                diameter=2.0 * p["mid_pad_r"],
                length=p["mid_pad_h"],
                x=x,
                y=-datum + p["mid_pad_h"] / 2.0,
                z=z,
            )
            body = body + _axis_y_cylinder(
                diameter=2.0 * p["mid_pin_r"],
                length=p["mid_pin_h"],
                x=x,
                y=-datum + p["mid_pad_h"] + p["mid_pin_h"] / 2.0,
                z=z,
            )

        # Join the shallow tapered seam key after the structural features.
        body = _join_tapered_seam_guide(
            body,
            p=p,
            profile_key="center",
            steps=8,
        )

        # Reference marks/holes are optional inspection aids, not base geometry.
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
