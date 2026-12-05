"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_tube_clamp.forge.female_component import Hub75TubeClampFreeDefinition


@component
class Hub75TubeClampFree(Hub75TubeClampFreeDefinition):
    pass


# Physical material and appearance are intentionally unspecified for the Free clamp.
model = Hub75TubeClampFree()
