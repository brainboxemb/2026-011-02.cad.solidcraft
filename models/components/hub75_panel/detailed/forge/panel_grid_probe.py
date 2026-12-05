"""Temporary fixed-grid root; no symbolic occurrence placement yet."""
from forge import component
from models.components.hub75_panel.detailed.forge.panel_grid_geometry import ScreenFiveGeometry


@component
class Hub75ScreenFive(ScreenFiveGeometry):
    pass


model=Hub75ScreenFive()
