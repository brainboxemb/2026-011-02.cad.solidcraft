# Vent Plate qualification

Preserve the original 120 × 80 × 4 mm shape, R8 vertical fillets and
18 through openings of 6 × 14 mm. At maintainer request, use Anchor.BOTTOM
only: the plate is centered in XY with bounds (-60,-40,0) to (60,40,4).
The seed offsets (21,19) remain measured from the left/front plate edges;
subtract half the plate dimensions to get the centered seed (-39,-21).
Pitch remains 16 × 22 mm. Geometry is unchanged apart from the deliberate
XY origin translation. The independent wall-coordinate expectations are
translated by (-60,-40) for the default and all nine existing edit states.
Centered-frame native qualification passed in S62 run 47092295904
and again in 47092775938.

One rectangle, one through-all cut, and one native solid feature pattern
referencing the applied cut. No feature context and no sketch pattern.
Independent volume = thickness * (length*width - (4-pi)*fillet² -
columns*rows*vent_length*vent_width). Default volume 32132.247719318984 mm³.
Check bounds, closed body, native command counts, user parameters and
sequential save/reopen edits. Volume alone does not distinguish translated
openings or equal-volume pitch changes; the exact upstream S58 native
direct-vent regression additionally checks all vent side-face coordinates,
pattern feature binding and through-all cut flags. The catalog now independently checks native axis-normal internal wall
positions and multiplicity, before and after each of nine parameter edits.

Upstream S58 permanent dev CI 47066036902 passed. Independent catalog
CI 47067665303 passed default volume, command counts, twelve user
parameters and nine reopen edits. Expanded wall-position gate passed in 47068561456: 36 X-normal and 36 Y-normal internal faces at default; all nine edit states passed.
