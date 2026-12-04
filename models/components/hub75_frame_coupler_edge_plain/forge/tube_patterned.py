"""Native Medium edge-rail-patterned candidate (temporary qualification)."""
from forge import component
from models.components.hub75_frame_coupler_edge_plain.forge.edge_geometry import EdgeGeometry
from models.components.hub75_frame_coupler_edge_plain.forge.tube_interfaces import edge_tube_interface


@component
class Coupler(EdgeGeometry):
    def _tube_interface(self, body):
        return edge_tube_interface(
            body, receiver=False, fit_mm=0.2,
            base_depth_mm=self.base_depth_mm, reference_pattern=self.reference_pattern,
        )


model = Coupler(reference_pattern=True)
