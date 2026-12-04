"""Standalone native component with locally bound root parameters."""
from forge import component
from models.components.hub75_tube_clamp.forge.male_component import Hub75TubeClampMaleFreeDefinition


@component
class Hub75TubeClampMaleFree(Hub75TubeClampMaleFreeDefinition):
    pass


model = Hub75TubeClampMaleFree()
