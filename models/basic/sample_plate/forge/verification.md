# S100 SamplePlate geometry migration

The retained production STEP blob ef6bb8323241da2d0eea0094c936f425990e53c0 is independent of the
candidate. The original drawing and replay JSON are retained byte-for-byte
under reference/. The production replay uses fixed numeric dimensions, but
the original SCPF class intends three editable dimensions. Preserve them as
width_mm, depth_mm, thickness_mm (existing mm naming convention), with
source 80 × 50 × 8, R6, two Ø8 holes spaced width-24, Ø24 × 14 boss and
central Ø12 through bore. Use three sketches, an applied native cut pattern
and a cylinder join positioned at the symbolic thickness datum. Independent analytic volume is
(width*depth - (4-pi)*6^2 - 2*pi*4^2 - pi*6^2)*thickness
+ pi*(12^2-6^2)*14. Require exact axial walls and bounds, four saved
edit/restore states and independent default STEP. No candidate-derived oracle.
The original native A4 drawing remains a separately missing public capability;
do not claim a new drawing is produced. Geometry owner stays parked until
qualified. No upstream or production changes.

Exact S100 focused run 47561198310 passed at 33b0d265: 3 native parameters,
4 saved edits/restoration, 3 sketches/extrusions, 1 fillet, 1 cylinder and 1
applied rectangular pattern. Independent STEP volume 34793.840372908795 mm³
matches the candidate exactly. Native 6.52 s, host 21.07 s. Earlier attempts
47560977949 and 47561080065 failed on a composite .top reference after the
pattern and using a Face where .on() requires a Reference, respectively.
The final source expresses the original bore plane and cylinder base as
symbolic heights derived from the editable thickness, not frozen coordinates.
This preserves original geometry and saved dimension behavior but does not
establish general composite datum support (#349). No new upstream issue.
