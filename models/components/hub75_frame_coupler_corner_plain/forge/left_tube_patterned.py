"""Native Medium corner-left-rail-patterned candidate (temporary qualification)."""
from forge import component
from models.components.hub75_frame_coupler_corner_plain.forge.corner_geometry import CornerGeometry
from models.components.hub75_frame_coupler_edge_plain.forge.tube_interfaces import corner_tube_interface


@component
class Coupler(CornerGeometry):
    def _tube_interface(self, body):
        return corner_tube_interface(
            body, receiver=False, fit_mm=0.2,
        )


model = Coupler(right=False, reference_pattern=True)
