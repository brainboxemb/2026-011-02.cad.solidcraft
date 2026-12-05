"""Replaceable MFT corner insert with its own bottom-origin frame."""

from math import sqrt

from forge import (
    ArcTo, Close, Down, Edges, Faces, Left, LineBy, LineTo, Path2D, Plane,
    Right, Sketch, Start, Up, component, half,
)

# Fixed rail and clip interface datums from hoek_assembly_v2.
DIAGONAL = 1 / sqrt(2)

LIP_OVERLAP_MM = 1
LIP_REACH_MM = 5.5
LIP_OUTER_Y_MM = -16.5
LIP_INNER_Y_MM = -13.3
LIP_LEAD_IN_MM = 1

LUG_INNER_X_MM = 0.5
LUG_OUTER_X_MM = 4.5
LUG_INNER_Y_MM = -16
LUG_OUTER_Y_MM = -18.25
LUG_BEVEL_X_MM = 1.2
LUG_BEVEL_Y_MM = 1.75


@component
class MFTRailCornerInsert:
    material = None
    appearance = None

    outer_radius_mm = 18
    body_height_mm = 26.6

    notch_entry_mm = 3.2
    notch_length_mm = 10
    notch_radius_mm = 1.2

    lip_height_mm = 17.5
    lug_height_mm = 12
    lip_root_fillet_mm = 0.8

    def build(self):
        radius_mm = self.outer_radius_mm
        # Project the diagonal notch dimensions onto the XY axes.
        entry_xy_mm = self.notch_entry_mm * DIAGONAL
        end_xy_mm = (self.notch_entry_mm + self.notch_length_mm) * DIAGONAL
        relief_xy_mm = self.notch_radius_mm * DIAGONAL

        # Exact outside quarter circle with a diagonal rounded notch.
        with Sketch("Corner outline", plane=Plane.XY) as sketch:
            Path2D([
                Start(-radius_mm, 0),
                LineTo(-2 * entry_xy_mm, 0),
                LineTo(-entry_xy_mm - relief_xy_mm, -entry_xy_mm + relief_xy_mm),
                LineTo(-end_xy_mm - relief_xy_mm, -end_xy_mm + relief_xy_mm),
                ArcTo(
                    through=(-end_xy_mm - relief_xy_mm, -end_xy_mm - relief_xy_mm),
                    end=(-end_xy_mm + relief_xy_mm, -end_xy_mm - relief_xy_mm),
                ),
                LineTo(-entry_xy_mm + relief_xy_mm, -entry_xy_mm - relief_xy_mm),
                LineTo(0, -2 * entry_xy_mm),
                LineTo(0, -radius_mm),
                ArcTo(
                    through=(-radius_mm * DIAGONAL, -radius_mm * DIAGONAL),
                    end=(-radius_mm, 0),
                ),
                Close(),
            ])

        body = sketch.extrude(self.body_height_mm, name="CornerInsert")

        # One retaining lip, mirrored to the perpendicular rail.
        # Lead-in is a straight 1 mm x 1 mm chamfer in the profile.
        with Sketch("Retaining lip", plane=Plane.XY) as sketch:
            Path2D([
                Start(-LIP_OVERLAP_MM, LIP_OUTER_Y_MM),
                Right(LIP_OVERLAP_MM + LIP_REACH_MM - LIP_LEAD_IN_MM),
                LineBy(LIP_LEAD_IN_MM, LIP_LEAD_IN_MM),
                Up(LIP_INNER_Y_MM - LIP_OUTER_Y_MM - LIP_LEAD_IN_MM),
                Left(LIP_OVERLAP_MM + LIP_REACH_MM),
                Close(),
            ])

        # Center the retaining lip over the body height.
        # Positioned sketch planes are pending Forge DEV #291.
        lip_y = sketch.extrude(self.lip_height_mm, name="LipY").move(
            z=half(self.body_height_mm - self.lip_height_mm)
        )
        lip_x = lip_y.copy(name="LipX").rotate(z=90).mirror(Plane.YZ)
        body = body + lip_y + lip_x

        # One upright click lug, again mirrored to the other rail.
        with Sketch("Click lug", plane=Plane.XY) as sketch:
            Path2D([
                Start(LUG_INNER_X_MM, LUG_INNER_Y_MM),
                Down(LUG_INNER_Y_MM - LUG_OUTER_Y_MM),
                Right(LUG_OUTER_X_MM - LUG_INNER_X_MM - LUG_BEVEL_X_MM),
                LineBy(LUG_BEVEL_X_MM, LUG_BEVEL_Y_MM),
                Up(LUG_INNER_Y_MM - LUG_OUTER_Y_MM - LUG_BEVEL_Y_MM),
                Close(),
            ])

        # Center the click lug over the same body height.
        lug_y = sketch.extrude(self.lug_height_mm, name="LugY").move(
            z=half(self.body_height_mm - self.lug_height_mm)
        )
        lug_x = lug_y.copy(name="LugX").rotate(z=90).mirror(Plane.YZ)
        body = body + lug_y + lug_x

        # Select the actual surviving concave root edges from the named
        # receiver and the two retaining lips, including the mirrored copy.
        # The later lug joins do not change these edge identities.
        body = body.fillet(
            self.lip_root_fillet_mm,
            edges=(
                Edges.between("CornerInsert", "LipY", faces=(Faces.RIGHT, Faces.BACK))
                + Edges.between("CornerInsert", "LipX", faces=(Faces.BACK, Faces.RIGHT))
            ),
        )

        if self.material is not None:
            body = body.with_material(**self.material)
        if self.appearance is not None:
            body = body.with_appearance(self.appearance)
        return body


# Material selection belongs to the standalone consumer, not the geometry.
PETG = {
    "name": "PETG prototype",
    "density_g_cm3": 1.27,
    "color": "#30343B",
}

model = MFTRailCornerInsert(material=PETG)
