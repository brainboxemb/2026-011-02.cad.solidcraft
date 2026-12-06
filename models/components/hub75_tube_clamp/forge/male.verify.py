"""Retained independent volumes for this Free dovetail interface."""
from models.components.hub75_tube_clamp.forge.verification import verify_clamp

def test_clamp_bore(model):
    verify_clamp(model, [1227.7084876808228,1206.8287750864758,1271.184673020642,1217.3311350184908])
