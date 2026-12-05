# Historical migration evidence (through S100 pin preparation)

Archived from the previous repository plan to keep the live plan restricted to unfinished work. Historical baselines and statuses below are retained as evidence, not current instructions. Current execution order is in [plan.md](plan.md).

## S100 catalog activation — December 5, 2026

- #464 pin-only squash 6f1f881d, full candidate 47558712818 and permanent
  47559032347 green. Pi #458 squash 1d7edc8b, permanent 47559420931 green;
  native applied annular post pattern and later shell-relative cuts pass
  six saved edits and independent STEP. HUB75 panel #463 accepted, with one
  eight-body definition; no remaining dependency on Forge DEV #494.
- GuideRail #466 and screen #465 accepted; #466 squash 8174d3ab permanent
  47560792394 and both GuideRail Pages entries verified.
- HUB75 frames #467 squash 81ab79e5, exact full gate 47560862498 and permanent
  47561410074 green. 35 public variants, two internal patterned cases,
  137 saved edits and 15 STEP comparisons. All three canonical frame
  Pages entries verified. Installed/elastic preload is separate.
- SamplePlate #468 squash 5839c995, full gate 47561487035 and permanent
  47562587539 green; generated inventory 36 public variants and SamplePlate
  Pages entry verified. Four saved edits and exact independent STEP
  volume 34793.840372908795 mm³. Drawing reference retained.
- Wall Hook #349 squash 6f52c756, combined exact-head gate 47562666886
  passed 39 native variants, 38 parameter contracts, 149 saved edits,
  17 independent STEP comparisons; original S60 edge-adjacency blocker
  resolved. Eight saved edits and retained drawing reference. Permanent
  publication (47563380674) and exp Pages verified.
- FlexBenchDog #469 squash c7d76180, exact full gate 47563546933 green:
  40 total variants, 39 parameter contracts, 159 saved edits, 18 STEP
  comparisons. Ten edits/restores and original STEP parity independently
  passed; STL, underside snapshot and exp Pages present.
- Benchdog Clamp #470 squash 92f0bae5, exact full gate 47565259156:
  41 variants, 40 native parameter contracts, 167 saved edit/restore
  states, 19 STEP reference contracts / 24 physical-body comparisons.
  Six physical solids with five linked definitions; all six production
  STEP comparisons pass, max deviation 3.881e-13 mm. Eight reopened
  edit/restore states, two tracked #494 telemetry discrepancies with
  independently verified frame changes. Permanent 47565887437 and Pages
  (top/side views) verified. Generic multi-body STEP comparator integrated.
- Wooden HUB75 cabinet #471 focused correction a9ac2958, run 47568537585:
  original instance order, all twelve root inputs / 24 saved edit states,
  23 independent STEP bodies, all four local bore axes on each of eight
  linked brackets after edits and reopens. Independent CadQuery 2.8.0
  confirms thickness 12→13 changes seat axes 24/42→25/43 without volume
  change (solid symmetric difference 607.0081295418605 mm³).
  Full catalog gate 47569237916 green; squash 013517b3, permanent
  build 47572709441 and exact-source exp Pages verified (42 variants,
  41 parameter contracts, 191 edit/restore states, 20 STEP contracts).
- CornerBracket #350 closed after three public variants, 35 saved edits
  and six tip views were verified.

# Repository plan

This file contains unfinished work only.

## Now

### Step0100 migration — maintainer approved

Accepted Forge DEV S100 a9668ebd386b1858b1803d767fb71b290a026807, permanent run 47557561044 and extended 47558063234 green; immutable archive b17d46787812aecd44dfc4d9e02e8a6fe316f5cc has the identical tree e05974fe306bcf7d4a54667f64d76b35d68bd8d8. First qualify pin-only against all active models on exp, then reconcile Pi #458 (native annular extrusion pattern after shell, upstream #493) and HUB75 #461 with the public instance() and immutable presentation-variant API. Keep independent geometry and strict edit/reopen checks. No change to production branches or Forge DEV. No activation of unqualified Installed configurations.

### #331 — Forge DEV catalog migration (exp only)

Accepted Step0098 `3ae10e9d2c098ee1ea34cee33d9f3141cd362a55`, catalog #457 squash 192a6bf0, full candidate 47550824982 and permanent 47551156603 passed: 27 variants, 26 parameter contracts, 125 saved edits, 15 independent STEP comparisons. Step0099 candidate `2b3370586b79c9652eacb8a42074c186b431c8ee` (upstream permanent 47551523473 and archive f1b7eb3e). Full active catalog gate before integration. Full HUB75 Free diagnostic on S98 passes 33 bodies/11 definitions for four variants (47550917696); upstream S99 #491 and consumer #456 independently pass original interleaved model authoring without a CAD ordering workaround. Full detailed panel eleven-input source parity passes all four edited states and reopen (47551506239), but two atomic changes report zero native counters (#494); strict gate retained. Pi accepted sketch-pattern model unchanged; native applied pattern candidate #458 blocked by shell provenance (#493). No Installed or Small/Large activation.

Current accepted exp baseline: Forge DEV Step0095
`1597f3dd5772375eb880a06a366954407173b295`, SolidCraft 0.54.1 / runtime
v0.3.11. Pin-only #440 merged at e1417e50; full catalog 47510847528
passed 26 variants, 25 parameter contracts / 119 saved edits, 14 independent
STEP comparisons, maximum 0.012465336 mm. #377 subsequently activated the
fully qualified Pi enclosure (27 variants, 47511447599), with all nine source
stages and six edited/reopened STEP comparisons independently passing
47511134828. No new owner.

Maintainer correction implemented in #439: dev's 37 model-owner directories
match exp exactly. Four HUB75 families, ten canonical Frame Coupler variant
IDs, plain defaults; reference patterns selected by subassemblies as a
component option, never additional published variants. Basic panel is
hub75_panel/basic/forge. All independent retained source files preserved.

S95 HUB75 #440 detached multi-profile cut now independently consumer-qualified
in 47510781584 (four bays, one native cut, 11 inputs, four saved edit states,
max STEP 0.009844815366 mm). Shared housing uses the same cut; all three
diagnostic branches #431/#435/#436 passed again (47511521229, 47511526168,
47511531657). Complete independent display geometry has 33 bodies; native
partial assembly 31, pair/grid 16/40 and linked bore edits remain green.
Do not activate the detailed owner or full native frame prematurely.
Remaining upstream: #435 local sketch names, #436 dependent mirror/removal,
#349 composite datum, #210 associative occurrence placement and #450
native taper (Loft diagnostic is not native tapered extrusion).
Native config/suppression S90 accepted upstream, but actual family adoption
requires explicit design resolution for the Small and Corner Large tangent
radius domain (#408/#411), and no Installed physical fit claim.
Wall Hook geometry qualified; drawing parity outstanding.
No main/dev changes, no temporary runtime hooks in integrated catalog.

#406 plain Corner left/right independently pass S87 native saved edits and STEP
comparisons (47376065042, 47376368809). Retain these contracts in the original Frame Coupler family. Native configuration/suppression
upstream #399, original configured family, reference markings and tube
interfaces remain unfinished. No main/dev changes.

Accepted S82 baseline (#380, merged 963bcb5a) pins Forge DEV
`1d27a6109fb659420ae7bffe3d06c7004fe9c839`, SolidCraft 0.54.1 / runtime
v0.3.11. Eleven owners / thirteen variants passed regression 47322885957
(90 saved edits); Center Coupler passed independent patterned STEP comparison
47324050799 (0.011755 mm max deviation, tolerance 0.05 mm).
Center enabled after final gate 47324768747; permanent exp CI passed.
Retain the unqualified legacy configured Edge/Corner sources and other unqualified owners parked. Native configuration tables remain
future work. No main/dev changes.

S83 root-package migration: upstream #365, exact dev revision
`18dd59b2926ea4f991f5db3cc06c491788217101`. The milestone label is provenance,
not an install path. Install `forge-dev` at the repository root; preserve
all native contracts and qualify the complete active catalog before merge.
No modeling changes in this migration. Historical evidence remains immutable.

Earlier migration evidence follows.
Park every model owner with process: false until qualified; retain sources and metadata.
Simple Box qualified independently on S45 in consumer CI run 46930503803:
one closed body, bounds (-20,-15,0) to (20,15,10), volume 12000 mm³,
SC/STEP/STL/PNG artifacts. Simple Box enabled. Requalify it on S46 alongside
CSG Cube, whose original sphere radius and bore diameters are preserved.
Both models qualified independently on S46 in CI run 46953393497.
CSG Cube: one closed body, 50 × 50 × 50 mm bounds, measured volume
36621.83545183249 mm³; independent expected 36621.8354519 mm³.
Enable CSG Cube; Plate is next. Maintainer-approved authoring uses ordinary derived radius variables and
explicit mm suffixes. Exactly one native parameter (`size_mm`); derived
radius variables inline symbolic formulas, not native named parameters.
Require native table and save/reopen edit regression in addition to geometry.
S49 accepted in run 46962851232 and integrated into exp. Native user parameter
and save/reopen edit checks passed. #333 Plate candidate uses a native fillet,
face-relative through hole and 2x2 rectangular feature pattern.
S49 failed at composite face reference (#228). S52 closes #228/#229.
S52 independent CI 46980091851 passed all three models and 99 module tests.
Plate: one closed body, volume 57955.04440784614 mm³, exactly seven mm user
parameters, one native box/fillet/hole/rectangular pattern each. Reopened
thickness and both spacing edits passed with symmetric bore centers.
Enable Plate; Bracket is next (#335). S56 upstream permanent run 47054287284
passed. Requalify all three accepted owners and Bracket on the pinned candidate.
Use Path2D, Edges.between, and two native through_all holes with inferred
absolute entry direction and symmetric symbolic positions. Keep Bracket parked
until independent catalog CI passes. S56 catalog CI 47055814823 was green.
S58 upstream dev CI 47066036902 passed; use the direct applied Hole and
cut-tool pattern API (#242). Requalify Plate and Bracket and qualify Vent
Plate with one sketch rectangle, through-all cut, and native solid feature
pattern. S58 catalog CI 47067665303 passed all five models, including Vent Plate's
12 user parameters, nine reopen edits and native command counts. Expanded native wall-position gate passed in 47068561456, including all
nine edits. PR #336 integrated into exp as 5897a91d; Bracket and Vent Plate are enabled.
Bolted Flange (#343 / PR #344) independently qualified on Step0062 in
47090727571: one closed body, 87289.15187999237 mm³, six bolts and central
through bore, eight native parameters and eight save/reopen edits. Enable
owner. Maintainer requested centered Vent Plate with edge-relative offsets
and Bracket symmetric Y extrusion, symmetric holes and sketch-local ASCII.
Centered versions passed all six owners in S62 run 47092775938;
comment-only clarification passed in 47093116624. Maintainer requested
Step0066 at 04488fadffb2bac52b591dd6450ae9850ade4bb2 (Forge DEV #268/#270;
upstream permanent run 47098206196 green). Standard XZ local Up now
maps to +Z; migrate Bracket to Down to preserve geometry and retain BOTH
extrusion. Requalify all six owners on the shared pin; do not activate
other parked models.
S66 all six independently passed 47100016011 (113 tests, 28 saved edits),
merged #344 as 4aa8ddf9; exp CI passed. Maintainer now requests MFT Rail
Corner Bracket (#351 / PR #352) and Corner Insert (#353). Bracket is
geometry-qualified: native FRONT + LEFT on the extruded Path2D support foot,
14 parameters, six saved edits, four exact extrusions, one R18 fillet,
three hole operations and two native patterns; independently compared to
pinned production STEP, max surface deviation 0.006179 mm, volume difference
1.46e-11 mm³, identical within 0.05 mm. Enable Bracket on exp; enable Insert (#353 / PR #354) after exact-head qualification. First run
47111747459 passed six saved edits and native reference comparison
(max deviation 4.34e-13 mm, volume difference 1.82e-12 mm³). Three native
extrusions, two mirrors, two exact arcs and two R0.8 root edges in one
fillet; add remaining two parameter edits to the final readiness gate. Material/appearance separately
tracked in Forge DEV #281 (S69). S68 accepted upstream and permanent CI
47109618903 green; CornerBracket can resume on a qualified newer pin after
this isolated MFT work, no forced geometry approximation. Keep main/dev unchanged.
#360 — accepted Step0070 2fe9ed89f56c48c2efeeef854a9750df6a4a4465.
S69 permanent CI 47121017947 passed; S70 upstream permanent qualification
47122340318 passed; consumer CI 47123180200 passed and #361 merged to exp. Combine #357 local face-relative
screw and access holes with #359 centered insert and translated reference
comparison, restore both native PETG assignments, requalify all eight active
owners. Native mass/material/appearance checks on every saved edit. Keep
both existing PRs intact until exact-head and upstream qualification pass;
no main/dev changes. #291 and #294 remain non-blocking improvements.
#362 — remove unnecessary diagonal-point and mirror helper functions in
Corner Insert. Retain all existing native checks and exact reference.
Open upstream API gaps rather than locally approximating geometry.

#365 / PR #366 merged as 3fa33a77: MFT Rail Corner Bracket local bottom Z=0,
four positive extrusions, unchanged 63.10 g PETG mass and ten saved edits
passed CI 47131193892. Preserve this local frame in all integration work.
Future Forge MFT assembly places bracket at negative total height; #291
remains a nonblocking positioned-sketch follow-up.


#398 — standard Edge plain geometry: independent retained component 85 reference
and native S87 candidate pass (47373613271). Retain the plain default in the original family with its pinned source STEP
and eight parameters; configured behavior stays unqualified. Native configured Large panel-pin
suppression, reference markings and tube interfaces remain separate work.

### #350 — CornerBracket on Forge DEV (exp)

PR #364: class-based CornerBracket with shared named XZ Path2D, independent
production STEP, named chamfer edges, four exact local wedge cutters and
four recessed fixing seats (16 native holes). S70 permanent run 47122340318
and consumer run 47129066317 green. All three inner corner types are native
qualified; default FILLET retains the original geometry (max 0.010313716 mm
at 0.05 mm tolerance). SHARP publishes 18 parameters; FILLET and CHAMFER 19.
CI 47130545105 passed 35 saved edits across three variants, four open
bore axes per state, nine owners / 11 variants and 77 build module tests.
Recheck on combined integration head before activation. Forge DEV #302 tracks
future face-relative recessed hole selection; material is unspecified in
production source, so no arbitrary physical assignment. Keep main/dev and
legacy assembly consumers unchanged. #362 / PR #363 and #350 / PR #364 are reconciled on the new exp base;
retain exact qualified model blobs and rerun combined CI.

### #250 — adopt Forge v0.26 / SolidCraft 0.50 configuration baseline

Adopt released Forge v0.26.0 and immutable runtime v0.3.8 / SolidCraft 0.50.0.
Keep HUB75 tube-clamp Free/Installed on direct Parameter configuration and
migrate the real frame-coupler panel-pin history cut to scoped
`feature(..., suppressed=True)` authoring.

## Mandatory integration rule

Every source-branch integration uses a PR conversation comment:

```text
/merge
```

Direct merge API calls, auto-merge and UI/manual merge fallback are forbidden.

## Accepted architecture

- work branch selection from matching `build.yml`;
- incremental `dev` CI from the last successful integration baseline;
- full `main` CI;
- `process: false` keeps a model owner discoverable and explicitly selectable
  on a matching work branch while excluding it from automatic/full permanent-lane
  model selection and automatic dependent expansion;
- Forge v0.26.0 / SolidCraft 0.50.0 / runtime v0.3.8 baseline after #250;
- generated `build` branch with `dev/` and `main/` scopes;
- Basic / Components / Sub Assemblies / Assemblies taxonomy;
- metadata-driven Display / MFT grouping.
