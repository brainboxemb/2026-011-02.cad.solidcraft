"""Independent retained cross-sectional area and profile envelope."""
from models.components.guide_rail.forge.verification import verify_length

def test_rail_length(model):
    verify_length(model, width=184.2, height=10.5, area=446.77369999999996)
