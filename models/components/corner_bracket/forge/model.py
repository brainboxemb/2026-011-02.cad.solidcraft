"""CornerBracket catalog entry (fillet inner corner)."""

from forge import component
from models.components.corner_bracket.forge.corner_bracket import CornerBracketGeometry, CornerType


@component
class CornerBracket(CornerBracketGeometry):
    pass


model = CornerBracket()
