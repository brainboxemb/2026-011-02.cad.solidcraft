# Independent geometry expectation

The existing production command document defines a centered cube of side
50 mm, a sphere of radius 50/1.5 mm and three centered cylinders of diameter
50/1.5 mm and length 50 mm on the principal axes. The new model retains
the original single editable size parameter, now named `size_mm` to declare
its unit explicitly. Both sphere and bore dimensions are authored as radii
(`r`): `size_mm / 1.5` and `size_mm / 3`, respectively. The public derived dimensions `sphere_radius_mm` and `bore_radius_mm`
express their dependency on `size_mm` directly. They must retain their
symbolic formulas rather than become independent numeric inputs. Qualify
this authoring contract again after the upcoming Forge parameter update.

The expected volume is obtained from the mathematical region, independently
of either Forge implementation: by octant and permutation symmetry multiply
by 48 the integral in the sector x >= y >= z >= 0. In that sector all
three bores are avoided if y² + z² >= (50/3)². Integrate the x interval
[y, min(25, sqrt((50/1.5)² - y² - z²))] over the remaining feasible
(y,z) region with y <= 25 and 0 <= z <= y. Numerical quadrature gives
36621.8354519 mm³. The native volume tolerance is 1 mm³ (about 0.003%).
The bounds remain ±25 mm on every axis. This is a geometry expectation,
not a claim of a native STEP-to-STEP comparison.
