# Bracket qualification

Preserve the production default L-section, negative world Y extrusion and R2
outer edge fillet. The native source uses Path2D from (0,0), Edges.between,
and two separate through-all holes with inferred direction. Absolute placement
uses the actual top entry plane z=0. Unlike the upstream S56 example with
literal locations, both holes retain editable x and edge offset; the second
Y coordinate is -width_mm + hole_offset_mm. The two holes therefore remain
symmetric on width and offset edits. No patterns, loops, vectors or fixed edge
picks are used. The S56 cardinal local datum on an extrusion is not qualified;
absolute entry is the approved alternative (Forge DEV #234).

Independent section area = thickness*(length+height-thickness) -
fillet^2*(1-pi/4). Volume = area*width - 2*pi*(hole_diameter/2)^2*thickness.
Bounds are (0,-width,-height) to (length,0,0). Default volume is
22385.309769726144 mm³. Require eight mm user parameters, one
native extrusion, one native fillet, two native holes, closed body and native
bore positions. Save/reopen edits exercise length, width, thickness, hole
diameter, symmetric offset, x location and fillet radius. The default saved
artifact must remain unchanged.

Upstream S56 run 47054287284 was green; catalog qualification passed in S58 run 47068561456 (seven reopen edits).
