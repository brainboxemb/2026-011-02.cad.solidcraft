"""Source cabinet materials, selected by assembly role."""
from forge import Material

BOTTOM_PLY = Material("LIGHTPLY bottom", density_g_cm3=0.55, color="#CBA36B")
SIDE_PLY = Material("LIGHTPLY side board", density_g_cm3=0.55, color="#CBA36B")
ROOF_PLY = Material("LIGHTPLY roof", density_g_cm3=0.55, color="#CBA36B")
REAR_PLY = Material("LIGHTPLY rear", density_g_cm3=0.55, color="#A87D4D")
GLAZING_HORIZONTAL = Material("PINE glazing horizontal", density_g_cm3=0.55, color="#E3BF80")
GLAZING_VERTICAL = Material("PINE glazing vertical", density_g_cm3=0.55, color="#A9793E")
PLEXIGLASS = Material("Plexiglass", density_g_cm3=1.19, color="#B7DAEF")
PANEL_ENVELOPE = Material("LED panel envelope", density_g_cm3=1.2, color="#242B32")
