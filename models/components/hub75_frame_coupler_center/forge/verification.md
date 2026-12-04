# Center Coupler — direct native modeling — S82 consumer qualification

Retained source: uploaded hub75-screen-2panel-couplers-clamp(2).json / .sc,
features 65–81, 145–146 and 153–155; active Medium. Preserve original
profile dimensions, tangent transitions, locator and mounting axes, seam
loft and the four coupled size dimensions. Local origin is the center
of the cross on the guide support plane (Y=0); assembly placement is separate.

* Exact closed quarter cross and three native sketch mirrors: already
  qualified independently in CAD #382, run 47219584537. Small/Large/Medium
  native edit and restore, independent geometry, one body, one extrusion.
* One original guide contour plus three native mirrors; attach to the
  actual +Y face of the cross and extrude by guide depth, no axial overlap.
* One circle on the local XZ datum, a finite native Extrude Cut in +Y,
  and a two-instance native feature pattern. No offset or overlap.
* Reusable three-operation native hole composition (tube recess, rear
  relief, bore), applied twice. No revolve.
* Locator: two simple concentric cylinders anchored at FRONT, copy and
  position the compound once, use the original for the second position.
  No revolve.
* Retain original exact two-section seam loft, including the source 0.05 mm
  section offsets, pending separate review. Do not silently change its shape.
* Prepare Small/Medium/Large via four coupled parameters. Native config
  tables are not implemented here.

The original independent baseline volumes for all three sizes are unchanged
from the S81 retained source reference proof. Do not weaken them to obtain
green CI. Native command expectations are provisional until exact S80
execution. Cached restore verification from #382 is retained with strict
parameter and geometry checks. Full catalog qualification and independent
reference STEP transfer remain mandatory before merge. No main/dev changes.

Rear reference pattern is integrated from the independently qualified
probe #383: feature 145/146 has a central cross and alternate 2.2/4 mm
ticks at 5 mm half-pitch, width 0.8, depth 0.4, edge margin 4; source has
no X-axis ticks at ±5 or ±10 (mounting seats). Features 153–155 are blind
Ø3 holes at 10 mm pitch, first station 20 mm, two transverse lanes derived
from half arm width rounded to 2.5 mm; tapered tip Ø2, depth capped to
retain 0.7 mm floor. Use native size-dependent pattern counts, not source
workaround that moves inactive geometry outside the part. Qualify separately
with a patterned retained source oracle. Do not infer native configuration
support from saved dimension edits.

Run 47225728577 reached the bushing pattern after the face-attached guide
join; native Cylinder subtraction was lowered to Combine, which SolidCraft
cannot pattern. Replace it with a single direct circular extrusion from
local Y=0, preserving exactly the finite clearance and circular pattern.

Reference pattern exact native run 47225855920 passed on S80: 8/16/24
blind tapered holes across the three size rows, eight native sketch patterns,
four native material patterns, and exact independent volume/bounds on all
three saved edits. The tapered hole requires a real radial profile with
one conical segment: use native Revolve Cut instead of patterning a Combine.
This does not reintroduce Revolve for the plain mounting or locator features.
Full-patterned expected volume = independent retained source baseline minus
analytically verified rear-pattern material removal. The baseline reference
STEP excludes these rear patterns; do not compare a patterned solid directly
against it. Full integrated qualification still required. Retained baseline
STEP artifact is not yet a Git-accessible blob.

Run 47226094127 confirmed S80 also lowers the standalone XZ extrusion to
Combine, so it is not a patternable native feature. Retain one anchored
Cylinder definition, place it on each of the two diagonal positions and
subtract directly. Same finite cylinder geometry. No artificial overlap.
The independently qualified rear reference feature patterns remain native.

## S82 consumer qualification (Forge DEV #349 / #361)

Accepted Forge DEV dev revision `1d27a6109fb659420ae7bffe3d06c7004fe9c839`,
permanent qualification run 47321038582 passed. Retain the original cross as
`base`, attach guides to `base.back` and rear reference marks to `base.front`.
These are associative historical owner datums, not arbitrary native face picks
on the final composite. All cuts still target the current `body`. The S80
failure in run 47226543608 was FRONT ambiguity (three planar matches).
No geometry, independent expectations, tolerances or saved edits changed in
this retest. Keep owner process-disabled until exact-head native and full
catalog regression plus independent reference qualification pass.

Focused exact-source run 47322436190 (c3980f1) passed on S82. Native
Medium / Small / Large / Medium volumes in mm³: 17601.70693333087,
6720.503010737893, 40710.61282210294, 17601.70693333087. All bounds and
one closed body passed, as did eight user parameters, three saved edits
and all native command counts (six sketch mirrors, three extrusions,
six holes, one loft, eight sketch patterns, four revolved cuts and four
solid rectangular patterns). Native build/snapshot elapsed 10.26 s.
This resolves the observed historical FRONT ambiguity in this consumer.
Run the complete ten-owner active exp regression plus the parked Center
candidate on S82. Independent matching reference STEP remains outstanding;
do not activate or merge on the focused proof alone.

## S82 complete geometry and independent reference gate

Full catalog regression 47322885957 passed 11 owners / 13 variants, 90 saved
parameter edits and 26 snapshots (150.0 s native batch). Independent source
replay 47324050799 (commit 42b8c3c) reconstructed Medium features 65–81,
145–146 and 153–155 using retained source coordinates and 16 individually
revolved cylindrical/conical cuts, without the candidate's pattern logic.
25 source marking profiles remove 26.24 mm³; 16 blind holes remove
209.43951023931956 mm³. Reference volume 17601.706933330777 mm³,
candidate 17601.70693333087 mm³; max deviation 0.011754595750344207 mm,
zero area beyond 0.05 mm, identical within 0.05 mm. Both have 259 faces
and 608 edges. Pinned STEP blob `a4276df8726df1909f2c38e87cde47a36f8c1f5d`
is the exported independent Medium reference, not candidate output. The
ordinary reference_step contract rechecks this byte-pinned reference in CI.
The temporary shared-runtime replay hook has been removed. Source numeric
fixture and standalone replay helper are retained for audit only; no model-specific
logic in the build module. Small and Large remain covered by independent volume,
bounds and native saved edits, not full surface comparisons. Native configuration
tables and Edge/Corner migration remain separate.

## S83 readability and source appearance

Keep the original eight public input names, geometry, native feature counts,
independent STEP and all edit tolerances. The component follows the MFT
standalone pattern: optional appearance at the consuming entry point, fixed
panel-interface constants, short build orchestration, descriptive local
names and sketch-local ASCII diagrams. The central reference cross uses a
single orthogonal Path2D with relative directions, not overlapping rectangles.
Original source component 63 has RGB (184, 13, 10), hex #B80D0A. Restore that
appearance only; the retained source does not assign a physical coupler
material. Verify the actual saved appearance before and after each size edit.
MFT material/appearance contracts remain unchanged.

Focused S83 run 47328498874 passed 84 build tests, all 8 inputs, all three
saved size edits (original #B80D0A retained each time), native command counts
including one component creation and appearance assignment, and the same
independent STEP result (0.011754595750344207 mm max deviation). Full active
catalog regression required for the final source revision.

## Radius-based base and optional reference pattern

The three simple quarter-circle corners are specified by their radii.
The exact quarter-circle expansion and two-circle tangent-point derivation
live below the component class in center_coupler.py. Both arm tips reuse
the same tangent helper. Native corner-radius edit support remains open in
Forge DEV #369. The reusable component takes one
ordinary create-time Boolean reference_pattern; it is not a native checkbox
or configuration table. Both entry points share all other source geometry.
The patterned Medium retains its original independent STEP. Plain Medium
uses the independently retained original feature 65–81 volume; Small/Large
plain volumes restore the analytically removed tick and blind-hole volumes
from the already qualified source-based patterned expectations. Verify no
reference sketch/solid patterns or revolves in the plain variant, and retain
all native input, bounds, saved edit and color checks in both variants.

Native Path2D radius + mirror probe 47330700510 passed initial Medium
geometry, but Small edit failed on sketch orientation guard. Forge DEV #369
tracks the exact failed source. Keep model-level radius inputs and expand
quarter-circle geometry in the documented helper in center_coupler.py using the previously
qualified exact three-point arc construction until #369 is resolved. No
relaxation of geometry, parameter or color checks. Forge DEV #176 also
tracks fixed-unit literals in imported modules; the three fixed length
divisors use the existing explicit uppercase-literal binding temporarily.

Focused qualification 47331004465 passed both variants on S83, including
84 build tests, three saved edits per variant, original red appearance,
independent patterned Medium STEP and the plain geometry/volume contract.
Per maintainer instruction, consolidate the geometry helpers into the same
implementation file below CenterCouplerGeometry; only the two small
catalog entry points remain separate. No geometry changes in consolidation.
Run the full active catalog against the consolidated revision.

## Public API correction (maintainer review)

Return to one directly loaded model.py with plain uppercase length constants.
The optional pattern constructor argument remains, but only the patterned
catalog entry is built/published. The separate plain entry is deferred until
Forge DEV #176 supports imported dimensional constants through its public API.
Remove all imports of Forge internal modules, including type annotations;
no extra parameters or frozen symbolic values. Preserve the existing patterned
geometry, saved edits, color and independent STEP checks. Document the five-point
record used by the tangent calculation. Earlier two-variant evidence is historical.

## Center mark simplification

Use two centered Rectangle2D profiles for the central cross instead of a
12-point orthogonal contour. Require the existing independent STEP surface,
volume, saved size edits and native feature contracts to pass unchanged;
the overlapping center must be removed exactly once, with no residual seam.

Full catalog run 47334363044 passed the direct model and two centered
rectangles, including the independent STEP, unchanged parameter/edit/color
contracts and four native reference hole patterns. Following further maintainer
review, define the exact reference cutter as Cylinder + Cone (truncated,
not pointed) once and place it for each native pattern. DIAGONAL is
math.sqrt(0.5), not a hardcoded decimal. Test the composed cutter before merge;
no geometric tolerances or parameter contracts change. The native revolve
count changes from four to zero by design.

Composite cut feature pattern probe 47335112474 failed on the native
Combine7 cannot be patterned or mirrored yet diagnostic. Recorded on
Forge DEV #371. Test the public whole-tool body pattern before the cut;
require the same independent geometry and edit contracts, not individual
hole reconstruction or internal API access.

## S85 public imported constants and two catalog variants

Forge DEV #176 accepted in S85 f3fcb496 (immutable snapshot tree
325727d80c58be90e32e46b7ea1f626f0bdec129). Restore the two thin variant
entry points and a single shared geometry file with ordinary canonical
numeric constants, no internal imports or explicit unit binder. Retain the
qualified two-rectangle center mark, documented helpers and math.sqrt(0.5).
Both composed-cutter pattern probes failed (47335112474 and 47336086761);
Forge DEV #372 tracks them. Restore the exact public revolve cut geometry
and native pattern until that issue is resolved. No changed independent
geometry, appearance, parameter/edit contracts or tolerances. Full active
catalog qualification required for the new Forge pin and both variants.

## S87 composed native cutter qualification (#395)

Forge DEV #372 / S86 supports the selected public composed primitive cut,
with one ordered two-feature native pattern per grid. Pin the latest qualified
S87 source abb0397c27a4c86a462d7445e0deb053665ab5f3 (includes S86).
Replace the four revolve profiles with one reusable cylinder + truncated cone
before the grid loop, using the existing symbolic straight depth, tip depth,
position and count. Four native rectangular patterns, four direct cone cuts,
four additional cylinder cuts, zero revolves. Both variants retain all saved
edits, geometry, red appearance and original independent Medium STEP. The
plain variant has no cones or patterns. No radius/mirror change (#369).

Exact consumer CI 47362387280 and permanent exp 47363080324 passed; PR #396
merged 36ea518859fa3211d3f2e53d456dc797207ef625. All 14 active variants,
93 saved transactions and 98 build tests passed on S87 / SolidCraft 0.54.1.
Both Center variants retain all eight parameters and all three saved size edits,
closed single body and #B80D0A appearance. Patterned volumes (Medium/Small/Large/
Medium) 17601.70693333087 / 6720.503010737893 / 40710.612822102936 /
17601.70693333087 mm³; plain 17837.386443570183 / 6803.942698422327 /
41058.94808746183 / 17837.386443570183 mm³. Independent pinned patterned
Medium STEP comparison remains identical within 0.05 mm: maximum deviation
0.011754595750344207 mm, zero surface area beyond tolerance, 0.25 mm spacing.
Same face inventory (259); edge count 624 vs retained 608 due to separate
primitive seam topology, not a geometric discrepancy.
Published observed native requests prove all four patterns select two distinct
native features (Cylinder5/Cone1 through Cylinder8/Cone4); both primitives
are direct cuts on Center, no revolve, no tool bodies. Pattern count and
cut depth remain symbolic. #372 closed after actual consumer acceptance.
Native Path2D radius/mirror #369 remains a separately tracked improvement;
the exact arc expansion is intentionally retained. Native configuration tables
and the parked Edge/Corner family remain separate migration work.

## #408 — native radius candidate (diagnostic, not accepted)

Forge DEV #369 was closed as invalid CAD input. Both base and guide outside
contours must reserve the adjacent outer radius on the same straight segment.
The candidate uses a provisional 0.25 mm tangent gap and three native Path2D
fillets on the seed quadrant instead of manually expanded quarter circles.
Guide tip tangent arcs and the half-wall guide radius protection are unchanged.
Small changes from R10 to R8.8734375; Medium/Large retain R10.
First diagnostic deliberately keeps all retained geometry expectations, including
Small volumes, to expose the actual difference. Do not merge this diagnostic
until independent Small reference/fit acceptance and complete qualification.
No STEP fixture or tolerance has been changed. Continue on accepted S87 first;
S89 contains regression evidence rather than production changes.

Focused diagnostic CI 47378402780 reached the saved Small edit in both variants.
The original volume assertion correctly failed. Observed plain 6694.43340582734
and patterned 6610.993718142914 mm³, versus retained 6803.942698422333
and 6720.503010737904 mm³ respectively. There was no orientation error.

Independent analytic signed area correction for the four concave quarter
circles is 4*(1-pi/4)*(8.8734375²-10²) mm². The same outside contour
is used for the 2 mm base and 4 mm guide; all other cuts/additions remain
unchanged. Thus the predicted volume delta is -109.50929275173766 mm³
for either variant. The observed delta agrees within 0.0000002 mm³.
The draft candidate Small volume assertions now use the retained values
plus this analytic delta, not the measured output. Medium/Large and the
pinned reference STEP, 0.05 mm surface and volume gates remain unchanged.
This only allows the rest of the native regression to proceed; it is not
acceptance of the physical geometry or a replacement of the legacy reference.

## #408 — qualified implementation, pending design acceptance

Focused run 47378680194 passed both Center variants and six saved edits.
Independent corrected-source replay and saved-candidate STEP comparison
[47381244434](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47381244434)
([artifact](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47381244434/artifacts/15863108438))
confirmed corrected Small volumes 6694.433405670594 / 6610.99371798616 mm³
(plain/patterned), both maximum STEP surface deviation 0.0118203993 mm
against the separate corrected source. Against legacy Small the change is
0.4666374664 mm maximum, not identical at 0.05 mm. Unchanged Medium and
Large, eight editable parameters, native three fillets, original Medium STEP
and all tolerances remain qualified. Full 17-variant catalog run 47381463652
passed. Keep the candidate draft until the provisional minimum 0.25 mm tangent
gap and physical fit/design change are accepted; never substitute the
corrected source for the historical STEP silently.
