# V2 migration verification

Status: native parametric qualification passed; historical STEP comparison
25/26 passed. The separately pinned source correction passed its strict
native comparison; full catalog activation candidate remains under review.

## Independent design contract

The original SCPF rear board explicitly specifies two open 50 mm deep
R20 rounded recesses aligned to the side handles. Shared V1 geometry is
integrated by #471 / 013517b3. V2 preserves 14 root dimensions, 26 physical
bodies, 30/40/30 lower compartment clear bay proportions, and all eight
thickness-dependent CornerBracket instances. Side handles remain fixed at
local Y=85, Z=162..364, width 30. Only the source's fixed hand-slot constants
are evaluated using num(); editable input expressions are preserved.
The source-derived contract checks bounds, volumes, component identity,
material, interference and local cylinder axes at all 28 edit/restore
states and reopens. Independent CadQuery oracle source is
reference/hand_opening_oracle.py.

## Native results

- 47572942984: isolated unconstrained hand slot (one DOF).
- 47573052835: corrected numeric design constants, 26 closed native bodies;
  first edit passed geometry but reported zero counters (Forge DEV #494).
- 47573184350: all 28 edits and reopened assembly states pass independently
  with observed physical changes. Twenty states report zero counters; four
  parameter pairs report nonzero counters. Remove exceptions from those
  eight states; the other twenty retain the existing #494 tracking.

## Original production artifact mismatch — no reference replacement

Pinned build/main/models/hub75-display2/model.step blob
065d5cdc5837b798c5f762ad589c09982b2a584c has a rectangular RearBoard with
six STEP faces (CLOSED_SHELL #1815, MANIFOLD_SOLID_BREP #1816).
Its SCPF source in main explicitly cuts the two open rounded recesses.
The candidate independently matches the intended cutouts: nominal rear
board 844 x 9 x 374 mm, cutout centers at local X=±392, Z=112/274;
volume 2662194.266447077 mm³ versus 2840904 mm³ for the uncut rectangle.
The expected removed volume is 178709.733552923 mm³. The source and
published artifact therefore disagree; no tolerance change, reference
replacement or activation is authorized by this evidence alone.

The strict comparator now records all independently identifiable
world-space pairs and continues comparisons after a failed match for
diagnostic purposes; the same original gate still fails. Use the resulting
report to confirm whether the discrepancy is limited to the rear board.

## Exact historical discrepancy and independent correction candidate

Run 47573712942 confirmed 25/26 physical body comparisons pass at the
original 0.05 mm / 0.05 mm³ tolerances. Maximum passing deviation is
0.010313716250117167 mm. RearBoard alone differs by exactly 50 mm and
178709.73355292343 mm³, zero regions only in the candidate and two only
in the original reference. The actual original build-plan pins source
02cda9b13966053e248c0cd2316a713636918cd5, production Forge v0.27.0 and
SolidCraft 0.50.0; the archived solidcraft.json includes both rounded
rectangles and the symmetric extrude cut. The exact source rear_board.py
blob is f71fa5277cebc368e5d85b71545f97caaa08a936.

The supplemental rear-board-source-correction.step is a single closed
world-space body reconstructed independently in CadQuery 2.8.0 using
primitive CSG (not exported from the Forge model). It has 18 faces,
volume 2662194.2664470766 mm³ and world bounds [-422,111,82]..[422,120,456].
STEP export/reimport locally preserved volume, face count and validity.
Pinned blob 1ed9ff932287b1ec4dd885362351bff08e37a3ef. The historical STEP
is preserved byte-for-byte; the historical 25/26 result stays separately
visible. A proposed correction contract requires exactly the historical
defect signature, all 25 other pairs unchanged, and an additional strict
native STEP comparison with the independent rear board using the same
tolerances. Unexpected discrepancies are rejected. No activation or
publication until candidate verification and review of this correction.

Focused native candidate 4e559d8a / 47575064430 passed: all 28 saved
edit/restore states, 25/26 unchanged historical pairs, separate strict
rear reference comparison 1.1789325071731582e-10 mm maximum deviation
and zero volume difference, 26 accepted physical body pairs. Historical
status remains failed; corrected source status passed. The independent
CadQuery CSG reimport check found two removed regions of
89354.8667764616 mm³ each, no added material, and zero symmetric difference
between the pinned supplemental STEP and a freshly built oracle. All
nine source-derived side/rear checks passed. The original source- and
artifact-provenance record remains mandatory. This candidate enables
process only on the draft branch to exercise the full catalog gate;
no exp merge or publication is implied.
