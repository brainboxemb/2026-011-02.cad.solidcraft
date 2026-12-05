"""Edge with opt-in rear reference pattern."""
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.edge_geometry import EdgeCoupler

model = EdgeCoupler(reference_pattern=True).with_appearance(SOURCE_RED)
