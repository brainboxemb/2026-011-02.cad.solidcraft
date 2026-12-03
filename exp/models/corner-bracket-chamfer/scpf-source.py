"""CornerBracket catalog entry (chamfer inner corner)."""

from forge import component
from models.components.corner_bracket.forge.corner_bracket import CornerBracketGeometry, CornerType


@component
class CornerBracket(CornerBracketGeometry):
    pass


model = CornerBracket(inner_corner_type=CornerType.CHAMFER)
