"""Standalone insert instance for the retained PETG prototype."""

from forge import Material
from models.components.mft_rail_corner_insert.forge.mft_rail_corner_insert import (
    MFTRailCornerInsert,
)

PETG = Material("PETG prototype", density_g_cm3=1.27, color="#30343B")

model = MFTRailCornerInsert().with_material(PETG)
