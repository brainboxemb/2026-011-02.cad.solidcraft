"""Standalone fixed product envelope, geometry and material independent."""
from models.components.hub75_panel.basic.forge.component import (
    Hub75PanelBasic,
)
from models.components.hub75_panel.basic.forge.materials import LED_ENVELOPE

model = Hub75PanelBasic().with_material(LED_ENVELOPE)
