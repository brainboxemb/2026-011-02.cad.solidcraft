# Plastic Enclosure Pi — staged native qualification

## First slice (not a complete enclosure)

S74 pin 37344ae8490c8d6da484f87a92f6954171767d55, SolidCraft 0.54.1.
Use one Box, native vertical fillet R5, native open-top shell t=2,
and five 5 x 28 floor vent rectangles at X=-22,-15,-8,-1,6,
Y=-16.5. Use the actual underside face for the finite native vent cut
and reverse local Y to preserve the production placement. This changes
the order and reference side of the vent cut, not its intended geometry.
Check one native sketch pattern rather than repeating cuts. PETG remains
an optional consumer material with density 1.27 g/cm³.

Independent rounded rectangle area A(w,d,r)=w*d-(4-pi)*r².
Volume = A(w,d,r)*h - A(w-2t,d-2t,r-t)*(h-t) - 5*5*28*t.
Five cumulative saved edits of width, depth, height, wall and radius
verify the native shell and vent dependency. The entire historical STEP
is retained, but is deliberately not compared to this incomplete slice.

## Remaining full-model operations

- One R1 rear outer rim edge (not a fillet of the entire open rim).
- Four native plastic.boss features, Ø6, height 4, Ø2.5 hole,
  centers (-39,-24.5), (19,-24.5), (-39,24.5), (19,24.5).
  S74 public Boss is absent. Restore the actual native feature rather than
  silently substitute a different geometry/history.
- Three front port rectangles, one right-end window, and Pi 4 engraving
  on the actual inner floor. S74 Face selects unique cardinal normals;
  after shell, multiple outward faces share those normals. Need explicit
  shell-generated and retained exterior face identity. No largest-area
  or guessed-coordinate fallback.
- Full independent STEP and saved-design qualification, then enable owner.

Source authority: scpf/model.py and actual historical native replay
build:main/models/plastic-enclosure-pi/solidcraft.json blob
3e40bc2825ac499647a3d8f7c9ecd5664da498ec. Actual replay rectangle centers
are front (-36.3,7.5), (-20.5,7.5), (-7,7.5) on XZ,
and end (-25,8) on YZ. Preserve those values, not the misleading
legacy offsets/comments. Full STEP blob f87bd1aee2550576a062562db10febfcb99bf8fd.
Do not declare the incomplete staging model qualified as the full enclosure.

## Full enclosure qualification (supersedes first slice)

Full S94 default geometry: run 47504387081. The R1 source point pick propagated
along the tangent outer rim; the public semantic edge selector uses explicit
`tangent_chain=True`. All nine independent operation-stage measurements match.
Run 47511134828 at commit 906bb689ef9229aef4f18df007292ac2a5276a25 then passed five cumulative
native saved parameter edits and the atomic restore, with independent freshly
replayed source geometry at every state and six reopened STEP comparisons.
The original STEP volume is 23821.895358879872 mm³; default max surface deviation
0.011689172961470913 mm. All edited STEP comparisons <=0.011689173 mm and
volume deltas below 0.000000001 mm³. Reference replay blob
3e40bc2825ac499647a3d8f7c9ecd5664da498ec preserved. The independent edit oracle
repositions only source support planes, boss floor positions and fillet picks
according to the edited envelope/wall; fixed profile stations are unchanged.
The exact measured source-derived bounds and volumes are stored in the normal
model.expected.json contract, with native history and material checks.
Diagnostic source and trace remain available at 906bb689ef9229aef4f18df007292ac2a5276a25;
no temporary CI/runtime hooks in the production candidate. Verify the complete
active catalog on S95 before enabling this existing owner in exp.

## Superseding geometry restoration (#448)

The preceding qualification proved migration parity with the already-regressed
SCPF output, not the original design intent. See restoration.md for the
approved corrections and new independent native reference.

## Restored geometry qualification — 2026-12-05

Independent native diagnostic run 47521106617, exact source 1ca133af,
passed all seven STEP comparisons (default, five cumulative edits, atomic
restore), native material, command counts and saved parameters. Default
max surface deviation 0.0000018093083182 mm; all edited states <=
0.010657222249 mm (unchanged 0.05 mm tolerance); absolute volume delta
< 0.00000000005 mm³. Nominal solid volume 23844.172022030103 mm³.
New independent STEP blob f4da31253e08aed2ce2bd698beef67992d97cc4b
was exported from corrected source replay before Forge execution; retained
verbatim, verified by blob digest. Previous production STEP/replay remain
historical evidence, not the current acceptance target. No diagnostic runner
or workflow hooks remain in the integration candidate.

## Sketch-based mounting posts (#452; qualified)

Use a sketch pattern before extrusion, not a feature pattern after extrusion
(as in the recording). One inner-floor sketch, two concentric seed circles,
two 2 x 2 sketch patterns and one 4 mm join. Default extrusion of the
patterned concentric circles filled all four bores: run 47542385656 built
successfully but measured 23922.71183836985 rather than 23844.172022030103
mm³, a difference of exactly 4 × π × 1.25² × 4 mm³. Retain explicit annular
profile selection until the generic default-selection gap is resolved.
Preserve the floor below each bore. The first attempt (ba10afdc, run
47539609184) failed on ambiguous inner-floor shell lineage, plausibly at the
later engraving after the post bores split the floor into separate faces.
Detached XY text at wall_mm (60b4e025, run 47542239982) is rejected:
Text requires finite attached extrusion of one text entity. Try the unique
opening rim plane with an inward cut ending 0.6 mm below the floor, retaining
symbolic height and thickness. The letter outlines are within the opening
and away from posts; qualify against the same source geometry and saved edits.
The restored STEP, nominal and cumulative saved-edit expectations, material
and tolerances remain unchanged. Require zero plastic.boss, five extrusions
and three rectangular sketch patterns including ventilation. Qualification passed; no Forge pin change. Historical sections above retain provenance.

Final model source e348a923, CI run 47542648261: all 103 module tests,
one closed body, volume 23844.172022030103 mm³, nominal STEP maximum surface
deviation 0.0000018093083182089582 mm against the unchanged restored reference,
all six saved parameter edits including restore, and native command-count
contract passed. Native wall time 21.38 s (execute 2.16 s). The three fixed
connector rectangles are explicitly authored without a Python loop. The
engraving uses the unique rim face with depth height_mm - wall_mm + 0.6;
all saved geometry checks passed. Explicit annular profile selection remains
a known limitation of patterned concentric circles, not an API redesign.

## Native applied extrusion pattern — S98 candidate

The accepted upstream S98 #490 adds applied annular extrusion patterns.
Use the recorded source sequence (sketch one annular post, join once, pattern
that applied extrusion). No Boss, coordinate profile selection or new API.
Only the history contract changes: one rectangular solid feature pattern and
one sketch pattern for the floor vents instead of three sketch patterns.
All reference geometry, original five parameters, six saved edits, material
and acceptance tolerances remain unchanged. The S97 sketch-pattern version
above remains qualified until the complete new candidate passes.

## S100 consumer requalification

Accepted S100 a9668ebd contains the bounded #493 shell lineage repair. Requalify the actual Pi model (including subsequent OUTER_FRONT, OUTER_RIGHT, OUTER_BOTTOM and RIM_TOP operations) with the existing independent STEP and six saved-edit contracts. No tolerance or geometry changes; no new Forge dependency beyond the approved S100 pin migration #464.

Focused exact S100 run 47558756535 passed: five parameters, six saved edits, independent restored STEP (same bounds and volume 23844.172022030103 mm³), one native solid.pattern.rectangular and one sketch.pattern.rectangular. Native 13.67 s, host 31.30 s. Reconcile accepted pin-only squash 6f1f881d; re-run focused gate on this head before merge.
