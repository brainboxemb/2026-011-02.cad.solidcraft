"""Independent retained cross-sectional area and profile envelope."""
from models.components.guide_rail.forge.verification import verify_length

def test_rail_length(model):
    verify_length(model, width=182.5, height=10.28, area=461.28179549999993)
