# Independent geometry expectation

The existing production command document defines a centered cube of side
50 mm, a sphere of radius 50/1.5 mm and three centered cylinders of diameter
50/1.5 mm and length 50 mm on the principal axes. The new model retains
the original single editable size parameter, now named `size_mm` to declare
its unit explicitly. Both sphere and bore dimensions are authored as radii
(`r`): `size_mm / 1.5` and `size_mm / 3`, respectively. The derived Python variables `sphere_radius_mm` and `bore_radius_mm`
are symbolic expressions, not native named parameters. Exactly one entry
must be visible in the SolidCraft parameter table: `size_mm` (50 mm).
Both radius formulas must be lowered into geometry expressions referencing
`size_mm`, without additional visible or hidden named radius parameters.
After save/reopen, changing `size_mm` to 60 mm must update the sphere radius
to 40 mm and bore radius to 20 mm, retain a single closed body, yield bounds
[-30,-30,-30] to [30,30,30] and volume 36621.8354519 * (60/50)^3 mm³,
and leave exactly one native parameter. These are acceptance requirements,
not yet verified results. Qualify the exact source without underscores after
the upcoming Forge parameter update.

The expected volume is obtained from the mathematical region, independently
of either Forge implementation: by octant and permutation symmetry multiply
by 48 the integral in the sector x >= y >= z >= 0. In that sector all
three bores are avoided if y² + z² >= (50/3)². Integrate the x interval
[y, min(25, sqrt((50/1.5)² - y² - z²))] over the remaining feasible
(y,z) region with y <= 25 and 0 <= z <= y. Numerical quadrature gives
36621.8354519 mm³. The native volume tolerance is 1 mm³ (about 0.003%).
The bounds remain ±25 mm on every axis. This is a geometry expectation,
not a claim of a native STEP-to-STEP comparison.
