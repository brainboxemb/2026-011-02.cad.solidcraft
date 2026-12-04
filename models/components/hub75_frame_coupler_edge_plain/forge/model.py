"""Plain Edge Coupler."""
from forge import component
from models.components.hub75_frame_coupler_edge_plain.forge.edge_geometry import EdgeGeometry


@component
class EdgeCoupler(EdgeGeometry):
    pass


model = EdgeCoupler()
