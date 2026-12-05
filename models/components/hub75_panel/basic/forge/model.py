"""Standalone fixed product envelope, geometry and material independent."""
from forge import component
from models.components.hub75_panel.basic.forge.component import (
    Hub75PanelBasicDefinition,
)
from models.components.hub75_panel.basic.forge.materials import LED_ENVELOPE


@component
class Hub75PanelBasic(Hub75PanelBasicDefinition):
    pass


model = Hub75PanelBasic()
model.with_material(LED_ENVELOPE)
