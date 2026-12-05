"""Plain Edge Coupler."""
from forge import component
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.edge_geometry import EdgeGeometry


@component
class EdgeCoupler(EdgeGeometry):
    pass


model = EdgeCoupler()
model.with_appearance(SOURCE_RED)
