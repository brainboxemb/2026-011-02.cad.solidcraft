"""Retained independent volumes for this Free dovetail interface."""
from models.components.hub75_tube_clamp.forge.verification import verify_clamp

def test_clamp_bore(model):
    verify_clamp(model, [1074.6992947060894,1053.8052958359685,1118.179541489648,1064.3148626078569])
