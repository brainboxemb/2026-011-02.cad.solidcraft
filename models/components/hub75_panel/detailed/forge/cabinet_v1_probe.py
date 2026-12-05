"""Temporary default-layout diagnostic for the historical cabinet V1."""
from forge import component
from models.components.hub75_panel.detailed.forge.basic_envelope import CabinetPanelGridGeometry


@component
class CabinetPanels(CabinetPanelGridGeometry):
    _opening_bottom_mm=12.0


model=CabinetPanels()
