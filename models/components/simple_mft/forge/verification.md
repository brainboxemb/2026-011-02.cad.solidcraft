# Simple MFT independent qualification

Step0074 37344ae8490c8d6da484f87a92f6954171767d55 / SolidCraft 0.54.1. Port only the existing worktop, not the
future measured underside screw holes. Keep legacy scpf and production
assembly unchanged. Local bottom Z=0, XY centered.

Independent nominal envelope 805 x 555 x 18 mm; subtract four 20 x 20/2
corner triangles, 51 surviving circular holes of radius 10, eight capsule slots
of straight length 80 and radius 12. Volume =
(width*depth - 2*chamfer² - 51*pi*(diameter/2)² -
8*(80*24+pi*12²))*thickness. Verify all 51 surviving cylindrical dog-hole walls
with open axial rays, plus all 16 semicircular slot-cap surfaces (radius,
center, axial extent, area and quadrant direction). Slot cap centers in
each mirrored quadrant are pitch, pitch+80/sqrt(2), 3*pitch-80/sqrt(2),
3*pitch on the diagonal. Independent reference is the retained main build
STEP blob 75527c31906361eb5e5d85c9cb5cbc9d41e1cc2c. Geometry comparison
must not change the original tolerance. MDF density 0.70 g/cm³, #C8A46A.

One complete associative 9x7 sketch grid, exact exclusion of four ring-2
profiles, one selective cut. One native slot seed, one diagonal linear
pattern and three mirrors. Symbolic slot translation is an improvement
over the old frozen numeric seed positions; native support and six
cumulative saved parameter edits are to be qualified, not assumed.
No guessed screw-hole locations; follow-up after measurement.

## S74 consumer qualification candidate

Forge DEV #313 accepted at 37344ae8490c8d6da484f87a92f6954171767d55. The exact pinned consumer
source (blob da8f0de9b5413107197d27e167bf87f85b044ce9) and the original
production STEP passed upstream native comparison and all six saved edits.
Correct the original additive test oracle: of the 59 selected dog-hole disks,
eight are wholly contained in the larger slot caps at grid rings 1 and 3.
They contribute no additional cut volume and leave no separate cylinder wall.
The physical worktop has 51 round holes and eight slots, with 67 surviving
cylindrical surfaces (51 full, 16 half). At every edit verify containment and
absence of other overlaps from the independent centers/radii; add back the
eight double-counted disk volumes, retain all existing tolerances and STEP
bytes. This correction is derived from geometry, not fitted to measurements.
Keep the existing source exactly unchanged for this first catalog qualification.
S74 also fixes mirror handles to return copies only, so the existing three
explicit mirrors give precisely four quadrants. No frozen coordinates.
Requalify all previously enabled owners on the shared dependency pin before
activation; leave underside holes deferred until measurements.

## Native catalog evidence

CI 47155033134 on 589003c passed all twelve build variants on S74, including
all six saved MFT edits, 67 cylinder walls at each state and material/mass
checks. Nominal volume 7397527.729135618 mm³, mass 5.178269410394932 kg,
production STEP maximum deviation 3.4692298313008456e-9 mm and signed volume
difference -3.725290298461914e-9 mm³ (unchanged 0.05 mm / mm³ limits).
Exactly one native box, two native cuts, one chamfer, two rectangular
patterns (grid and diagonal linear repeat), three native mirrors, one
native diagonal slot drawing and six parameters. No underside holes added.
The regression includes the previously accepted CornerBracket variants;
its separate no-wedge redesign #375 remains blocked on Forge #317 and is
not integrated by this dependency update. Enable the qualified worktop;
rerun exact-head CI before merge.
