# S100 guide rail migration candidate

Keep the two original catalog variants and the single measured/reference profile
data set from scpf/profiles. Those files contain only fixed cross-section data,
not production Forge code. No duplicate geometry or new measured dimensions.
One reusable GuideRail component, ordinary profile enum and thin material
variant instance wrappers; only length_mm (old production length) is editable.
The local X/Z coordinates and symmetric extrusion along Y are unchanged.

Independent expected volumes use the shoelace area of the retained source
polygon times extrusion length; expected bounds use its exact extrema and
±length/2 along Y. Not generated from the candidate IR or backend.
- festool: 59 points; area 446.773700000 mm²; volume 268064.220000000 mm³ at 600 mm; X/Z 184.2 × 10.5 mm
- makita: 99 points; area 461.281795500 mm²; volume 276769.077300000 mm³ at 600 mm; X/Z 182.5 × 10.28 mm

Require one closed body, the original material density and color, one native
extrusion, exact bounds and volume at 600, 400, 1000, and restored 600 mm,
with saved edit/reopen checks. Third-party original STEP files are absent
from the repository; this qualifies the retained measured approximation,
not official manufacturing geometry. Leave the existing owner parked
until independent qualification and activation review. No upstream change.

Focused S100 run 47559670250 passed both variants, all six saved length edits, original aluminium material/appearance, native command counts (one extrusion each), exact default volumes 268064.22 / 276769.0773 mm³, one parameter per variant. Native 2.49 s, host 17.86 s, 120 build / 28 Pages tests. Reconcile accepted display integration 45d028a3 before activation gate. No geometry changes.
