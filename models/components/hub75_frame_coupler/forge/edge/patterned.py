"""Edge with opt-in rear reference pattern."""
from forge import component
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.edge_geometry import EdgeGeometry


@component
class EdgeCoupler(EdgeGeometry):
    pass


model = EdgeCoupler(reference_pattern=True)
model.with_appearance(SOURCE_RED)
