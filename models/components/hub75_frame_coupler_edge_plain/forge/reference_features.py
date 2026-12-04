"""Native rear reference features shared by Edge and Corner."""
from forge import Anchor, Axis, Cone, Cylinder, Direction, Plane, Rectangle2D, Sketch, cadmath
from models.components.hub75_frame_coupler_center.forge.center_coupler import (
    REF_PITCH_MM, REF_MARGIN_MM, REF_WIDTH_MM, REF_MINOR_MM, REF_MAJOR_MM,
    REF_CROSS_MM, REF_MARK_DEPTH_MM, REF_D_MM, REF_TIP_D_MM, REF_DEPTH_MM,
    REF_TIP_HEIGHT_MM, REF_FLOOR_MM, REF_LANE_GRID_MM,
)


def cut_reference_marks(body, rear_face, base_depth_mm, rays, *, prefix=""):
    """Fixed retained tick profiles, clipped by the actual stock."""
    with Sketch(prefix+"Rear reference marks", plane=rear_face) as marks:
        Rectangle2D(REF_CROSS_MM, REF_WIDTH_MM)
        Rectangle2D(REF_WIDTH_MM, REF_CROSS_MM)
        for axis, sign, last_tick_index in rays:
            for index, length_mm in ((1, REF_MINOR_MM), (2, REF_MAJOR_MM)):
                count = (last_tick_index-index)//2+1
                position_mm = sign*index*REF_PITCH_MM/2
                if axis is Axis.X:
                    tick = Rectangle2D(REF_WIDTH_MM, length_mm).move(x=position_mm)
                else:
                    tick = Rectangle2D(length_mm, REF_WIDTH_MM).move(y=position_mm)
                if count > 1:
                    marks.linear_pattern(
                        tick, count=count, spacing=REF_PITCH_MM,
                        direction=axis, reversed=sign < 0,
                    )
    return body - marks.extrude(
        cadmath.min(REF_MARK_DEPTH_MM, base_depth_mm-0.2),
        dir=Direction.NEGATIVE,
    )


def reference_hole(base_depth_mm):
    depth_mm = cadmath.min(REF_DEPTH_MM, base_depth_mm-REF_FLOOR_MM)
    tip_mm = cadmath.min(REF_TIP_HEIGHT_MM, depth_mm)
    straight_mm = depth_mm-tip_mm
    return Cylinder(d=REF_D_MM, h=straight_mm, axis=Axis.Y, anchor=Anchor.FRONT) + Cone(
        d=REF_D_MM, top_d=REF_TIP_D_MM, h=tip_mm,
        axis=Axis.Y, anchor=Anchor.FRONT,
    ).move(y=straight_mm)


def station_count(size_mm):
    return cadmath.min(3, cadmath.floor(
        (size_mm/2-REF_MARGIN_MM-REF_D_MM/2)/REF_PITCH_MM
    )-1)


def cut_hole_pattern(body, hole, *, x_mm, z_mm, base_depth_mm, count, spacing, reversed_axes):
    bore = hole.move(x=x_mm, y=-base_depth_mm, z=z_mm)
    body = body - bore
    return body.rectangular_pattern(
        bore, count=count, spacing=spacing, plane=Plane.XZ, reversed=reversed_axes,
    )


def cut_edge_reference_holes(body, size_mm, base_depth_mm, arm_x_mm, arm_z_mm):
    lane_mm = cadmath.round(arm_x_mm/2/REF_LANE_GRID_MM)*REF_LANE_GRID_MM
    count = station_count(size_mm)
    hole = reference_hole(base_depth_mm)
    for sign in (-1, 1):
        body = cut_hole_pattern(
            body, hole, x_mm=sign*2*REF_PITCH_MM,
            z_mm=-(arm_z_mm-arm_x_mm+lane_mm), base_depth_mm=base_depth_mm,
            count=(count, 1), spacing=(REF_PITCH_MM, REF_PITCH_MM),
            reversed_axes=(sign < 0, False),
        )
    return cut_hole_pattern(
        body, hole, x_mm=-lane_mm, z_mm=-2*REF_PITCH_MM, base_depth_mm=base_depth_mm,
        count=(2, count), spacing=(2*lane_mm, REF_PITCH_MM),
        reversed_axes=(False, True),
    )


def cut_corner_reference_holes(body, size_mm, base_depth_mm, arm_x_mm, arm_z_mm):
    min_arm_mm = cadmath.min(arm_x_mm, arm_z_mm)
    lane_mm = cadmath.round(min_arm_mm/2/REF_LANE_GRID_MM)*REF_LANE_GRID_MM
    count = station_count(size_mm)
    hole = reference_hole(base_depth_mm)
    body = cut_hole_pattern(
        body, hole, x_mm=2*REF_PITCH_MM, z_mm=-(lane_mm+arm_z_mm-min_arm_mm),
        base_depth_mm=base_depth_mm, count=(count, 1),
        spacing=(REF_PITCH_MM, REF_PITCH_MM), reversed_axes=(False, False),
    )
    return cut_hole_pattern(
        body, hole, x_mm=lane_mm+arm_x_mm-min_arm_mm, z_mm=-2*REF_PITCH_MM,
        base_depth_mm=base_depth_mm, count=(1, count),
        spacing=(REF_PITCH_MM, REF_PITCH_MM), reversed_axes=(False, True),
    )
