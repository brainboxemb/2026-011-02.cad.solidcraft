"""Female-slot clamp: original Free/print geometry, including parent chamfer."""
from forge import Direction, Plane, Polygon2D, RoundedRectangle2D, Sketch, component, num
from models.components.hub75_tube_clamp.forge.common import (
    CLAMP_WIDTH_MM, DOVE_DEPTH_MM, DOVE_RUN_MM, FreeClampGeometry,
)

SLOT_DEPTH_MM = 1.75
SLOT_LAND_MM = 0.5
SLOT_MOUTH_MM = 5.8
SLOT_FLOOR_MM = SLOT_MOUTH_MM + 2*(SLOT_DEPTH_MM-2*SLOT_LAND_MM)
SLOT_STOP_MM = 1
SLOT_ROUND_MM = 0.15
SLOT_BACK_ROUND_MM = 0.3
SLOT_ENTRY_EXTENSION_MM = 0.2
SLOT_ENTRY_CHAMFER_MM = 0.14


class Hub75TubeClampFreeDefinition(FreeClampGeometry):
    def build(self):
        body = self.ring()
        slot_back = self.dovetail_datum()+DOVE_DEPTH_MM
        web_front = self.web_front()
        # Forge XZ normal is -Y; reverse extrusion from Y=-8 to +8.
        with Sketch("Rounded slide back", plane=Plane.XZ, offset=DOVE_RUN_MM/2) as back:
            RoundedRectangle2D(slot_back-web_front, CLAMP_WIDTH_MM,
                               radius=SLOT_BACK_ROUND_MM).move(x=-(slot_back+web_front)/2)
        body = body + back.extrude(DOVE_RUN_MM, dir=Direction.NEGATIVE)
        mouth, floor = SLOT_MOUTH_MM/2, SLOT_FLOOR_MM/2
        a, b = SLOT_LAND_MM, SLOT_DEPTH_MM-SLOT_LAND_MM
        # The retained eight theoretical vertices all carry the same R0.15.
        with Sketch("Rounded slide slot", plane=Plane.XZ, offset=DOVE_RUN_MM/2+0.05) as slot:
            Polygon2D([(x-slot_back, z, SLOT_ROUND_MM) for x,z in (
                (-SLOT_ENTRY_EXTENSION_MM,-mouth), (a,-mouth), (b,-floor),
                (SLOT_DEPTH_MM,-floor), (SLOT_DEPTH_MM,floor), (b,floor),
                (a,mouth), (-SLOT_ENTRY_EXTENSION_MM,mouth),
            )])
        body = body - slot.extrude(DOVE_RUN_MM-SLOT_STOP_MM+0.05, dir=Direction.NEGATIVE)
        # The source amendment picks the three straight slot-entry edges.
        # Resolve at authoring; saved native topology must survive parameter edits.
        flank_x = num(-slot_back+(a+b)/2)
        end_x = num(-slot_back+SLOT_DEPTH_MM)
        z = (mouth+floor)/2
        return body.chamfer(SLOT_ENTRY_CHAMFER_MM, edges=[
            tuple(num(v) for v in point) for point in (
                (flank_x,-DOVE_RUN_MM/2,z), (end_x,-DOVE_RUN_MM/2,0),
                (flank_x,-DOVE_RUN_MM/2,-z),
            )
        ], tangent_chain=True, name="Slot entry chamfer")


Hub75TubeClampFree = component(name="Hub75TubeClampFree")(Hub75TubeClampFreeDefinition)
