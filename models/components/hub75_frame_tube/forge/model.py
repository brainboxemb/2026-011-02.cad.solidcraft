"""Standalone native tube with the selected aluminium material."""
from models.components.hub75_frame_tube.forge.component import Hub75FrameTube10mm
from models.components.hub75_frame_tube.forge.materials import ALUMINIUM

model = Hub75FrameTube10mm().with_material(ALUMINIUM)
