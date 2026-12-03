# Bolted Flange qualification

Approved geometry-relative authoring: drill and pattern the flange first,
place the hub on its top, then drill the central bore on the highest top.
No absolute placement or feature context. Native qualification passed on Step0062.

Independent expected volume 87289.15187999241 mm³, one closed
body with bounds (-50,-50,0) to (50,50,26). Check six bolt centers at radius
35 mm, eight user parameters, two native cylinders/holes and one circular
pattern, and eight sequential save/reopen edits. The expanded contract independently checks coaxial cylindrical surface area,
axial centroid and clear axial rays in both directions for every through bore;
also checks outer hub and flange wall height and position, before and after each
edit. This is supplementary to the existing closed-body, volume, bounds,
parameter and bolt-center checks. Native evidence is recorded below.

Step0058 CI 47076270686 failed at the hub .on(flange.top) during model load:
AttachmentIR.effective_geometry -> orientation_frame -> Composite references
are deferred. No native model commands executed; the subsequent highest top
bore remains untested. Reported upstream Forge DEV #249, linked to #210.
The approved model source is intentionally unchanged.

Step0062 candidate 0b957540b305c4ccd0b278bf9af8e20b4372ca3c (Forge DEV #254,
permanent dev run 47087013451 passed) addresses composite TOP and associative
join. Independent consumer CI 47090727571 passed on SolidCraft 0.54.1 / runtime
v0.3.11, with all six models and 113 module tests. Measured volume
87289.15187999237 mm³, one closed body, bounds (-50,-50,0) to (50,50,26)
within tolerance. All eight native edits, cylindrical walls and through-ray
checks passed; native commands include two cylinders, two holes, one circular
pattern, one align and one combine. Enable this owner; approved source and
contract remain unchanged.
