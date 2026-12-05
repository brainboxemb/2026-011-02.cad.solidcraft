"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_frame_tube.forge.component import Hub75FrameTube10mmDefinition
from models.components.hub75_frame_tube.forge.materials import ALUMINIUM


@component
class Hub75FrameTube10mm(Hub75FrameTube10mmDefinition):
    pass


model = Hub75FrameTube10mm()
model.with_material(ALUMINIUM)
