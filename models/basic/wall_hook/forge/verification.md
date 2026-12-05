# Wall Hook migration candidate

Preserve the accepted production geometry and manufacturing requirements.
This first probe is a flat, sixteen-parameter model on Step0060. Its source is
not yet approved or qualified. The original scpf/model.py, reference images
and metadata are retained.

The sharp outer polygon is extruded symmetrically and its nine Y-parallel
sweep edges filleted natively. The sharp triangular window is subtracted
directly and its three internal sweep edges filleted separately, matching
production's feature order. DEV named edge selection currently traces the
material extrusion rather than cut-generated edges, so the three initial
native pick points use num() only for edge selection. The underlying sketch
and extrusion retain symbolic parameters; saved-design edge persistence
requires proof. No replacement with hand-authored rounded sketch geometry.
The rear and front countersinks retain explicit opposing directions and a
finite 6 mm depth: the already open bore center is not a planar face interior,
and through-all would not express the rear-spine-only intent.

Reference: published main model.sc blob 72d9961eef9990259af7875d5e43245dcfa8051c,
STEP blob 21eb544aef8ff4e80de28eb5db09ba4c9ea92eed and STL blob
9755f5605b26c079b9344dca71c1d6bd207279e3. Independently measured from all
32,946 triangles of the existing STL: approximate volume 10143.69471677 mm³,
bounds (0,-7.5,0)..(32,7.5,57). This mesh volume is diagnostic only, not a
BRep tolerance or acceptance baseline. Exact independent native reference
and saved-parameter/topology checks remain required.

The initial probe is geometry only. Public yellow appearance (#FFD21A) and
native A4 drawing are not available in S60. Keep process:false; do not treat
a green artifact-only probe as full qualification. Preserve original STL
and extra camera requirements.

## First native probe

S60 run 47081073158 passed 110 module tests and loaded the full model, then
failed in the native edge selector for the FRONT/BACK chamfer after the Ø8
access cut. The observed repeated adjacency name is
`F5:side:l3|F7:blend(F5:side:l1|F5:side:l3)~1`; both base face names are
present. The current Forge selector requires literal full-name decomposition,
while the SolidCraft 0.53 and 0.54.1 model.edges contract permits numbered
repeated names. Reported upstream Forge DEV #253 with production replay's
existing face-boundary implementation as reference. No geometry workaround;
final chamfer, countersinks, exact comparison and saved edits remain unproven.

## S94 independent consumer retest

Reconcile this draft on accepted S94, preserve exact prior source history and
use upstream's unchanged consumer geometry fixture (Git blob
c3999106c2f17f558967256c2f7c3fd246b50824) with S66 XZ sign correction and
restore source-only display color #FFD21A. Pinned original build/main STEP
blob 21eb544aef8ff4e80de28eb5db09ba4c9ea92eed is retained byte-for-byte.
The 2 mm³ first-pass mesh sanity bound is not the final BRep volume contract;
exact independent STEP comparison separately requires <=0.05 mm deviation
and <=0.05 mm³ difference. Tighten expected volume from independent STEP
measurement and qualify saved edit/restore before proposing activation.
Drawing parity remains outstanding; no geometry or drawing workaround.

S94 first consumer run 47500943347 passed: independent pinned STEP
volume 10142.262488640554 mm³; candidate 10142.262488640548 mm³; max
surface deviation 0.004175354684813317 mm (limit 0.05), all sixteen native
inputs and original yellow appearance. The provisional mesh sanity bound
is now replaced by the independent BRep volume and strict 0.05 mm³ limit.

Saved-hole edit oracle: for each 6 mm spine bore of radius r and 90-degree
front/rear countersinks with radial depths f and b, removed volume is
pi*(6*r² + r*(f²+b²) + (f³+b³)/3). Subtract both hole-volume deltas from
the independent default STEP. Cylindrical wall spans X=b..6-f at both
Y=0 axes; assert full wall area/axial centroid and clear rays in both X
directions. Qualify 4.4/4.2 diameter, 0.8/1.0 entry, 0.4/0.3 wall relief,
upper hole offset 11/10, and restore. Face chamfer edit and drawing parity
remain separate; owner stays parked.

## S100 requalification

The already qualified S94 candidate c411f888 / 47504285862 is retained
without geometry changes, including original STEP and eight saved edits.
Reconcile with accepted S100 exp and run the actual consumer before
activation. No new upstream issue; the independent #253 evidence already
shows the numbered edge-adjacency blocker resolved. Native drawing parity
is separate and the original source drawing remains retained in production
history. Do not claim a new drawing is generated.

Exact S100 run 47561127291 green: sixteen native parameters, eight saved
hole edits and restorations, native chamfer/countersinks, original yellow
appearance, exact production STEP, volume 10142.262488640548 mm³. Native
23.39 s, host 38.07 s. Preserve the existing geometry and output cameras.
The prior page text describing generated drawings is corrected for exp;
retain the byte-identical production drawing inspection as reference.
