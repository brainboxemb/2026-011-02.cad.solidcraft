"""Standalone bracket instance for the retained PETG prototype."""

from forge import Material, component
from models.components.mft_rail_corner_bracket.forge.mft_rail_corner_bracket import (
    MFTRailCornerBracketDefinition,
)


# S95 binds automatic native parameters only for a locally decorated root.
# Remove this adapter when Forge DEV #464 supports imported roots.
@component
class MFTRailCornerBracket(MFTRailCornerBracketDefinition):
    pass


PETG = Material("PETG prototype", density_g_cm3=1.27, color="#30343B")

model = MFTRailCornerBracket()
model.with_material(PETG)
