# Native plastic enclosure — diagnostic, not activation

The original model has four editable dimensions and native Shell, Lip,
SnapFit, two Boss features, and Rest. Its exact old replay is available in
build/main/models/plastic-enclosure/solidcraft.json and its published STEP
is pinned at 6c3474b65b3d9c53359abd4927536806415b256d.

The S100 baseline probe reproduces the old replay's numeric positions
exactly. It deliberately does not claim that those are valid replacements
for the source's receiver-relative offsets. In the actual design:
- lip follows the top rim (height and wall thickness);
- snap follows Y.MAX - 6, and the inner floor;
- bosses follow X.MIN + 10, Y.MIN + 10 and X.MAX - 10, Y.MAX - 10;
- the centered rest follows the inner floor.

The nominal independent volume is shell 22112 mm³, lip 496 mm³, snap
132 mm³, two annular bosses 2*pi*(3.5²-1.25²)*12, rest 1152 mm³.
Default geometry, bore coordinates, native command counts, exact parameter
table and original STEP must pass before any edit claims. Then test
length/width changes against the original semantic positions; do not
freeze edited dimensions, substitute approximate solids, or publish a
static-only model. Existing Forge #210 already covers associative
placement. No new issue or upstream code change is requested.

First focused run 47575409200 measured 24697.81851564578 mm³ and
correct default bounds. The independent expectation incorrectly treated
the catch as a rectangular block. Existing qualified Forge S100 native
snap-fit test (test_plastic_native.py::_volume) specifies a triangular
catch prism, half the rectangular volume: 126 + 6 = 132 mm³ here.
Correct only this expectation (no model or tolerance changes); original
STEP and bore qualification still pending.

## Baseline qualified; first associative edit

Run 47575515825 on 38c26270 passed the independent baseline: one closed
solid, 24697.81851564578 mm³, 36 faces, all four user dimensions, both
bore centers, exact native feature command counts and original STEP
comparison (1.1319951557610695e-12 mm max deviation, zero volume delta).
The first diagnostic now changes length from 80 to 84 mm on the saved
native document. The original source fixes the two screw centers 10 mm
from the respective outside ends; therefore the centers must change
from X=±30 to X=±32, not stay fixed at the initial numeric positions.
Independent shell/rim/feature volume is checked before the axes. This is
a test of the actual source intent, not an accepted literal-position model.

Run 47575653858 on d7c7feea proves the in-plane limitation: native
length 80→84 changes the independent total volume and outer bounds as
expected, but both bore centers remain X=±30 instead of ±32. No edit
acceptance or workaround. Concrete evidence added to existing Forge #210
(comment 7446524574), whose native Point3 placement scope already covers
this boundary. No new issue.

Isolate orthogonal support association separately, so a failed length edit
cannot hide valid height/wall behavior. This focused diagnostic checks
height 30→32→30 and wall 2→3→2 on the original saved design; exact shell
and rim volumes plus both inner and outer boss-cylinder areas and axial
centers must follow the actual floor. This is diagnostic only; the length
regression remains at d7c7feea and is required before activation.

Focused support-normal run 47575963125 / 4ab932a0 passed all four
height and wall edits/restores, strict native recomputation counters,
both inner/outer cylindrical walls at both boss stations, and original
STEP parity. Wall 2→3 moves all boss-cylinder axial centers Z=8→9,
so the native support normal association is real. It does not imply
in-plane offsets are associative.

Width diagnostic isolates the native SnapFit rather than stopping on the
already-known boss placement boundary. Exact old production STEP vertices
335/337/358/366/377/924/939/962/973/1001 establish the two vertical arm
planes at Y=19 and 20.5 mm. Original SCPF intent is Y.MAX−6; width 50→54
must shift them to Y=21 and 22.5 mm. The independent edited volume and
bounds remain checked; the edited state's bore check is omitted only in
this isolated diagnostic, not accepted as complete parametric parity.

Run 47576105089 / e19b0030 independently confirms the second in-plane
limitation: after native width 50→54, total volume and outer bounds match,
but the actual snap-arm planes remain Y=19/20.5 rather than Y=21/22.5 mm.
Baseline, height/wall support, length and width experiments therefore
separate native normal association (passes) from in-plane positioning
(fails for both a boss and snap fit).

The final pending consumer contract combines all eight edit/restore states,
including the two bore centers, four bore/boss-cylinder walls, and both
snap-arm planes. It deliberately expects the source-relative positions;
it must remain red on S100 until actual associative support is available.
No workaround, relaxed tolerance or static-only activation. The passing
normal-support and exact STEP evidence remains available at 4ab932a0.
