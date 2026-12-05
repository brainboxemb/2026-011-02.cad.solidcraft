# V2 migration verification

Status: native parametric qualification passed; production STEP reference
gate remains failed. The model stays process-disabled.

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
