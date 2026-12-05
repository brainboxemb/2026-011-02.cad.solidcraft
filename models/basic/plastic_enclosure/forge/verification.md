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
