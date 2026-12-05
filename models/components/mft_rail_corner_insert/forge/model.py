"""Standalone insert instance for the retained PETG prototype."""

from forge import Material, component
from models.components.mft_rail_corner_insert.forge.mft_rail_corner_insert import (
    MFTRailCornerInsertDefinition,
)


# S95 binds automatic native parameters only for a locally decorated root.
# Remove this adapter when Forge DEV #464 supports imported roots.
@component
class MFTRailCornerInsert(MFTRailCornerInsertDefinition):
    pass


PETG = Material("PETG prototype", density_g_cm3=1.27, color="#30343B")

model = MFTRailCornerInsert()
model.with_material(PETG)
