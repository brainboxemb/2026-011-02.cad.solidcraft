"""Standalone bracket instance for the retained PETG prototype."""

from forge import Material
from models.components.mft_rail_corner_bracket.forge.mft_rail_corner_bracket import (
    MFTRailCornerBracket,
)

PETG = Material("PETG prototype", density_g_cm3=1.27, color="#30343B")

model = MFTRailCornerBracket().with_material(PETG)
