"""Fixed source-measured diagnostic; imported constants remain non-editable."""
from forge import component
from models.components.hub75_panel.detailed.forge.detail_layout import PanelDetailsGeometry


@component
class PanelDetails(PanelDetailsGeometry):
    pass


model=PanelDetails()
