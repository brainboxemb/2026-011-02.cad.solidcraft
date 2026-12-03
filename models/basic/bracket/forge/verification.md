# Bracket qualification

Preserve the production default L-section and R2 outer edge fillet.
At maintainer request, center the extrusion on world Y=0 instead of the
historical negative-Y extent. Plane.XZ is right-handed: local sketch X
maps to world +X, local Up to world +Z, and the normal to world -Y
from Step0066 onward (Forge DEV #268). Replace both Up calls with Down
to preserve the original negative-Z profile; symmetric extrusion and
hole positions are unchanged.
The ASCII profile follows the sketch-local drawing directions.
Close draws the final line back to Start.

Use Path2D, Edges.between, symmetric extrusion of total width, and two
separate through-all holes with inferred direction. Absolute placement
uses the actual top entry plane z=0. Both holes retain editable x and
edge offset; derived hole_y_mm = half(width_mm) - hole_offset_mm and
the two entries at +/-hole_y_mm keep them symmetric. No new native
parameter should be published for the derived value. No patterns,
loops, vectors or fixed edge picks.

Independent section area = thickness*(length+height-thickness) -
fillet^2*(1-pi/4). Volume = area*width - 2*pi*(hole_diameter/2)^2*thickness.
Bounds are (0,-width/2,-height) to (length,width/2,0). Default volume is
22385.309769726144 mm³. Require eight mm user parameters, one native
extrusion, one native fillet, two native holes, closed body and native
bore positions. Save/reopen edits exercise length, width, thickness, hole
diameter, symmetric offset, x location and fillet radius. The geometry
changes only by a Y translation of half the current width.

Original asymmetric extent qualified in S58 run 47068561456 (seven edits)
and S62 run 47090727571. Centered version qualified in S62 run 47092775938 against the translated
bounds and hole coordinates at every edit.

Step0066 candidate: independent native qualification pending; geometry
and parameter expectations are unchanged from the centered S62 version.
