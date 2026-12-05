"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_tube_clamp.forge.male_component import Hub75TubeClampMaleFreeDefinition


@component
class Hub75TubeClampMaleFree(Hub75TubeClampMaleFreeDefinition):
    pass


# Physical material and appearance are intentionally unspecified for the Free clamp.
model = Hub75TubeClampMaleFree()
