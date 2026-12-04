"""Exact symbolic geometry for the rounded cross and tangent guide wall.

The two guide tips are the same planar construction, with their local axes
exchanged. This module owns the circle intersection/tangency math; the model
only supplies dimensions and mirrors the resulting profile.
"""

from typing import NamedTuple

from forge import ArcBy, ArcTo, Close, LineTo, Start, cadmath
from forge.frontend.parameters import Scalar

Point = tuple[Scalar, Scalar]
DIAGONAL = 0.7071067811865476


class _TipPoints(NamedTuple):
    inner_start: Point
    tip_through: Point
    contact: Point
    outer_through: Point
    outer_end: Point


def rounded_cross_quadrant(
    *,
    half_size_mm: Scalar,
    arm_half_width_x_mm: Scalar,
    arm_half_width_z_mm: Scalar,
    outer_radius_mm: Scalar,
    inner_radius_mm: Scalar,
):
    """Expand three specified corner radii into exact quarter-circle arcs.

    In the positive quadrant, the theoretical corners are
    (arm_half_width_x, half_size), (arm_half_width_x, arm_half_width_z),
    and (half_size, arm_half_width_z). Each 90-degree arc trims the two
    adjacent straight segments by its radius. Its halfway point is at
    45 degrees: the radial projection is r/sqrt(2).

    The model only supplies radius intent. This exact three-point lowering
    is temporary until Forge DEV #369 supports native corner-radius fillets
    followed by mirrored, saved size edits. It is not a polygon approximation.
    """
    outer = outer_radius_mm
    inner = inner_radius_mm
    inset = 1 - DIAGONAL
    return [
        Start(0, 0),
        LineTo(0, half_size_mm),
        LineTo(arm_half_width_x_mm - outer, half_size_mm),
        ArcBy(through=(DIAGONAL * outer, -inset * outer), end=(outer, -outer)),
        LineTo(arm_half_width_x_mm, arm_half_width_z_mm + inner),
        ArcBy(through=(inset * inner, -DIAGONAL * inner), end=(inner, -inner)),
        LineTo(half_size_mm - outer, arm_half_width_z_mm),
        ArcBy(through=(DIAGONAL * outer, -inset * outer), end=(outer, -outer)),
        LineTo(half_size_mm, 0),
        Close(),
    ]


def guide_wall_path(
    *,
    half_size_mm: Scalar,
    rib_x_mm: Scalar,
    rib_z_mm: Scalar,
    bay_radius_mm: Scalar,
    fit_mm: Scalar,
    wall_mm: Scalar,
    outer_radius_mm: Scalar,
    inner_radius_mm: Scalar,
    tip_radius_mm: Scalar,
):
    """Return one closed guide contour in the negative sketch quadrant.

    The outside is the rounded cross; the inside clears the panel rib and
    its rounded bay. Each arm tip has two tangent arcs. The two remaining
    arcs are simple quarter circles. Dimensions remain symbolic so native
    parameter edits update the actual points, not a frozen numeric profile.

    Local sketch coordinates (u right, v up), not world X/Z:

       negative v
            |
            |    vertical tip
            |   /---.
            |   |   |
            |   |   |
            |   |   '----.
            |   '---.     '----. horizontal tip
            |       '----------'
            +-------------------------- negative u

    The contour begins at the horizontal tip's inner edge, follows the
    outside toward the vertical tip, and returns along the rib clearance.
    """
    inside_x = rib_x_mm + fit_mm
    inside_z = rib_z_mm + fit_mm
    outside_x = inside_x + wall_mm
    outside_z = inside_z + wall_mm
    horizontal = _tangent_tip(
        half_size_mm, outside_z, wall_mm, outer_radius_mm, tip_radius_mm
    )
    vertical = _tangent_tip(
        half_size_mm, outside_x, wall_mm, outer_radius_mm, tip_radius_mm
    )
    bay_x = rib_x_mm + bay_radius_mm
    bay_z = rib_z_mm + bay_radius_mm
    bay_clearance = bay_radius_mm - fit_mm
    inner_inset = inner_radius_mm * (1 - DIAGONAL)

    return [
        Start(*horizontal.inner_start),
        ArcTo(through=horizontal.tip_through, end=horizontal.contact),
        ArcTo(through=horizontal.outer_through, end=horizontal.outer_end),
        LineTo(-outside_x - inner_radius_mm, -outside_z),
        ArcTo(
            through=(-outside_x - inner_inset, -outside_z - inner_inset),
            end=(-outside_x, -outside_z - inner_radius_mm),
        ),
        LineTo(*_swap(vertical.outer_end)),
        ArcTo(through=_swap(vertical.outer_through), end=_swap(vertical.contact)),
        ArcTo(through=_swap(vertical.tip_through), end=_swap(vertical.inner_start)),
        LineTo(-inside_x, -bay_z),
        ArcTo(
            through=(-bay_x + bay_clearance * DIAGONAL,
                     -bay_z + bay_clearance * DIAGONAL),
            end=(-bay_x, -inside_z),
        ),
        Close(),
    ]


def _tangent_tip(
    half_size: Scalar,
    outside_width: Scalar,
    wall: Scalar,
    outer_radius: Scalar,
    tip_radius: Scalar,
) -> _TipPoints:
    """Calculate five points for two internally tangent circular arcs.

    Use a positive local frame for the calculation: s along the arm,
    t across its wall. The outside circle has center O; the rounded guide
    tip has center G. They touch at T, on the line O-G:

                     T
                    /|
                   G |
                  /  |  transverse center separation
                 O---+
                    longitudinal separation

    |OG| = R - r because the smaller circle lies inside the outer circle.
    The transverse separation is R - wall + r. Dividing by R - r gives
    cos(theta); Pythagoras supplies sin(theta). This single angle locates
    both centers and T. Half-angle identities give one exact point on each
    arc, because Forge ArcTo accepts start/through/end rather than centers.

    Return negative sketch coordinates for the horizontal arm. Exchanging
    the two coordinates and traversing in reverse constructs the other tip.
    No approximation or conversion to a numeric value is performed.
    """
    inside_width = outside_width - wall
    outer_center_s = half_size - outer_radius
    outer_center_t = outside_width - outer_radius
    center_distance = outer_radius - tip_radius
    cos_theta = (outer_radius - wall + tip_radius) / center_distance
    sin_theta = cadmath.sqrt(1 - cos_theta * cos_theta)
    tip_center_s = outer_center_s + center_distance * sin_theta

    contact_s = outer_center_s + outer_radius * sin_theta
    contact_t = outer_center_t + outer_radius * cos_theta

    sin_half = cadmath.sqrt((1 - cos_theta) / 2)
    cos_half = cadmath.sqrt((1 + cos_theta) / 2)
    return _TipPoints(
        inner_start=(-tip_center_s, -inside_width),
        tip_through=(
            -tip_center_s - tip_radius * cos_half,
            -(inside_width + tip_radius) + tip_radius * sin_half,
        ),
        contact=(-contact_s, -contact_t),
        outer_through=(
            -outer_center_s - outer_radius * sin_half,
            -outer_center_t - outer_radius * cos_half,
        ),
        outer_end=(-outer_center_s, -outside_width),
    )


def _swap(point: Point) -> Point:
    """Exchange arm-local coordinates for the perpendicular arm."""
    return point[1], point[0]
