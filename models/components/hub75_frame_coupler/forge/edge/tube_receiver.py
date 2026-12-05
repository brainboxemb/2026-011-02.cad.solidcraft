"""Standalone tube-interface Edge Coupler."""
from models.components.hub75_frame_coupler.forge.appearance import SOURCE_RED
from models.components.hub75_frame_coupler.forge.edge.tube_components import EdgeTubeReceiver

model = EdgeTubeReceiver(reference_pattern=False).with_appearance(SOURCE_RED)
