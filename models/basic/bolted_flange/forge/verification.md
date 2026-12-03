# Bolted Flange candidate

Approved geometry-relative authoring: drill and pattern the flange first,
place the hub on its top, then drill the central bore on the highest top.
No absolute placement or feature context. Keep process disabled until qualified.

Independent expected volume 87289.15187999241 mm³, one closed
body with bounds (-50,-50,0) to (50,50,26). Check six bolt centers at radius
35 mm, eight user parameters, two native cylinders/holes and one circular
pattern, and eight sequential save/reopen edits. The expanded contract independently checks coaxial cylindrical surface area,
axial centroid and clear axial rays in both directions for every through bore;
also checks outer hub and flange wall height and position, before and after each
edit. This is supplementary to the existing closed-body, volume, bounds,
parameter and bolt-center checks. Native evidence is still required.

Step0058 CI 47076270686 failed at the hub .on(flange.top) during model load:
AttachmentIR.effective_geometry -> orientation_frame -> Composite references
are deferred. No native model commands executed; the subsequent highest top
bore remains untested. Reported upstream Forge DEV #249, linked to #210.
The approved model source is intentionally unchanged.
