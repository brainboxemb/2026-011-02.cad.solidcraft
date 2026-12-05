# CornerBracket — independent exp qualification

Candidate on Step0070 at 2fe9ed89f56c48c2efeeef854a9750df6a4a4465 / SolidCraft 0.54.1. Preserve the production scpf/model.py and assembly consumers on their original lanes. This is the ordinary HUB75 CornerBracket, not the MFT Rail Corner Bracket.

The byte-pinned production STEP (blob cb81b2c38c4b41e1f157286b97285809602c8407) is the same independent reference used by the S68 upstream fixture. S68 permanent CI 47109618903 and build/dev step0068/examples/corner_bracket_named_operations/production-comparison.json establish reference volume 35136.38448349045 mm³, one closed body, nominal bounds (-12,-12,-60) to (60,12,12), 66 faces, 144 edges and 88 vertices; the upstream fixture passed 0.05 mm comparison (max 0.010313716250066083 mm). These results do not qualify this new class-based source.

Candidate retains six named outline segments, native corner fillet, five chamfers (including generated edge selectors), four exact local wedge cutters, and 16 native hole operations. Use symbolic class fields including material_thickness_mm in place of plywood_thickness; keep plain Enum for create-time corner type. Wedge offsets, lengths and seat coordinates now use those dimensions rather than the upstream fixture's nominal constants. Signed directions use Vector because S70 Axis has no unary negation. Polygon2D is intentionally retained for initial parity with the upstream fixture; Path2D and face-relative hole readability can be reviewed after parity. Do not silently replace exact features or freeze editable dimensions.

Initial candidate CI checks reference geometry, expected native parameter table and command counts, plus existing tip snapshots. process:true is isolated to the draft branch to run the selected owner; exp remains parked until qualification. Pending: native saved/reopen edits for geometry and hole/wedge placement, independent alternate inner-corner variant tests, model metadata review, full catalog gate. No merge or readiness claim until these pass.

## Native consumer evidence

CI 47126241261 on b2a21f40 verified the first class-based source: reference
volume and bounds, 19 native user parameters, 5 extrusions, 1 fillet,
5 chamfers, 4 Boolean cuts, 16 hole operations, and 3 saved snapshots.
The closed body has 66 faces, 144 edges, 88 vertices; reference maximum
surface deviation 0.010313716250066083 mm, volume difference 1.4552e-11 mm³.

CI 47127022416 on a8bc8a95 additionally qualified nine cumulative saved-design
edits, inspecting 16 cylindrical walls and 4 conical faces at every state.
The four hole position edits leave the volume invariant; all diameter/recess
edit deltas use analytic volumes of the four concentric cylindrical sections
and one conical frustum per seat. For the R4→R5 inner corner the independent
upstream S68 reopen trace provides the +46.50851002851 mm³ regression delta.
No expectations are fitted to this candidate. Initial verification CI
47126632981 rejected a sampled axial centroid (4.356025498 vs 4.35 mm).
Use a separate 0.02 mm sampled-centroid allowance (still verify exact radius,
centerline and area, plus cone geometry and overall volume); the 0.05 mm STEP
comparison tolerance and all analytic dimensions remain unchanged.

## Readable Path2D and dimensional edit candidate

The six named XZ profile segments are authored with Right/Up/Left/Down/Close
instead of explicit coordinate vertices. The geometry and all named selectors
are intended to be identical; verify again against the byte-pinned STEP.
Three further cumulative edits cover horizontal length 62, vertical length 63
and symmetric width 26. Extending an arm changes volume by the added length
times the constant arm cross-section 24*12 - 2² - 0.6² = 283.64 mm², with the
end bevels and local wedge cuts translating intact. Increasing the extrusion
width by 2 adds 2 times the after-corner-modifier planar profile area:
(62+63+12)*12 - 6²/2 - 3² - 0.6² + (1-pi/4)*5². The side bevels and tip wedge
cuts are local to the moving broad faces; screw seats remain internal.
These are predictions to be checked by the next native CI, not observations.

The full alternate corner-type variants are still unqualified. In particular,
tangent propagation around a fillet is not equivalent to explicit selection
of both inner rails (and generated chamfer rails if applicable) for SHARP or
CHAMFER. S70 face-relative holes are qualified for bounded support faces,
not automatically for this XZ profile's compound/recessed surfaces. Retain
exact absolute native entry positions until the new face references are proven.

## Path2D and alternate corner-type qualification

CI 47127530898 on 0b7088ce passed the named Path2D conversion and all twelve
cumulative saved edits. Nominal STEP max deviation remained 0.010313716250066083
mm; nominal volume 35136.38448349047 mm³. Length edits yielded
35646.93083414406 and 36497.85083414405 mm³; width 26 yielded
39741.86092597418 mm³, matching independent predictions. All 16 cylindrical
and four conical seat faces passed at every state.

The next candidate shares an undecorated geometry class between three local
@component roots (each keeps root parameter binding and no duplicate CAD
geometry). The initial fillet root remains the default catalog variant and
retains its complete STEP and saved-edit contracts. Sharp and chamfer roots
are explicit create-time choices. The sharp branch selects both inside rails;
the chamfer branch also selects the two generated broad-face edges of the
named inner chamfer. The fillet branch retains the qualified tangent chain.

Independent alternate volume predictions relative to sharp, for width W,
inside relief d, radius r or setback s, use integration across both beveled
broad faces. Rounded corner adds (1-pi/4)*(W*r²+2*r*d²+2*d³/3). Chamfered corner
adds W*s²/2+s*(2-sqrt(2))*d²+(2-sqrt(2))²*d³/3. These assume equal-distance
inner broad-face chamfers and full miter intersections; qualify, not fit,
against the real native solid. For W=24,d=0.6,r=s=4 the sharp prediction is
35053.328422281185 mm³, chamfer 35246.196661245405 mm³, and s=5 chamfer
35354.40754436295 mm³. All variants retain independent bore/seat contracts.
The sharp variant must publish 18 parameters (not the unused corner size);
chamfer 19 and six chamfers, no fillet. Draft CI selects all three roots.
Whether alternate roots should remain visible in the catalog is a separate
maintainer decision. Default production STEP remains unchanged.

## All three corner types qualified

CI 47129066317 on 15c16d39 passed all three native roots on S70. Rounded
35136.38448349047 mm³ (12 edits, 19 user parameters, 1 fillet/5 chamfers),
sharp 35053.32842228121 mm³ (18 user parameters, 0 fillets/5 chamfers),
chamfer 35246.196661245434 mm³ (19 user parameters, 0 fillets/6 chamfers).
Chamfer setback 5 reopens and edits to 35354.407544362984 mm³. All measured
volumes match the independently predicted values; each variant is one
closed body and has four wedge cuts, 16 hole operations, 16 verified
cylindrical seat faces and four conical seat faces. The default's exact
historical STEP comparison remains green at 0.010313716250066083 mm.

## Final regression candidate

Expand the same cumulative hole-location, seat-dimension, arm-length and
width edits to sharp and chamfer roots: 12 + 11 + 12 = 35 saved edits.
Expectations use the accepted default geometry plus the independently
integrated sharp/rounded/beveled corner volume difference for the current
width and radius/setback. No fitted tolerances. Explicitly verify all four
through-bore centerlines with native rays at every state; each axis is clear
across the entire bracket. Requalify all nine enabled owners (11 build
variants) and build module tests on the unchanged S70 pin. Face-relative
recess/side-face selection is a separate nonblocking Forge DEV #302.
No material assignment is invented: the production CornerBracket source
has no declared material/density/color contract. The three variants are
retained in the experimental owner to keep their regression coverage.
The legacy production model and assembly imports remain untouched.

## Readable seat and arm-tip authoring — #374

No geometry change. The seat operations are explicit per arm and repeat
only over two bolt positions. Replace four independently transformed wedge
extrusions with one positive-side cutter for each arm and an exact XZ
reflection of each cutter. Reflection is equivalent to the prior negative-Y
rotations and signed distances; native copy/mirror must preserve the symbolic
cut length, arm length and half-width dependencies. Expect three extrusions,
two native mirrors and four Boolean cuts in every variant. Keep all existing
volume, bounds, bore, cone, ray and STEP tolerances unchanged. Native CI
must prove the new history and 35 saved edits before acceptance.

Model source organization: corner_bracket.py holds the reusable geometry;
model.py is the default fillet entry; variants/sharp.py and variants/chamfer.py
are alternate construction choices, each with its own adjacent independent
expected JSON. The default expected JSON and production-reference.step stay
beside model.py because the existing build adapter reads sibling contracts
and a sibling pinned STEP. No duplicate geometry. S70 requires locally
declared decorated roots to bind editable parameters, so the three tiny
entry scripts are retained until that upstream contract changes.

## Native design replacement — maintainer correction

The maintainer explicitly rejects triangle/wedge repair, even though its mirrored
implementation passed CI. That previous result is historical evidence only.
Apply outside/arm-end bevels first, then the broad side bevel, then one native
print-relief chamfer over the complete exposed mounting-face perimeter including
the side-bevel-generated junction edges. No local cutter solids, mirrors, repair
Booleans or overshoot offsets. The operation must resolve corner intersections
natively. Preserve all fixing-seat operations. First attempt intentionally retains
the old independent geometry contracts and pinned STEP to detect whether this
native design is geometrically equivalent; command counts alone are changed.
If geometry differs, investigate the intended edge setbacks and junction shape
independently rather than fitting expected volumes or widening tolerances.
An unsupported selector or kernel failure is a Forge issue, not permission
to restore the repair wedges. Keep draft until design and native checks pass.

## S75 native qualification

Forge DEV #317 / #321 resolves operation/profile edges with Edges.between.
Consumer proof PR #378, run 47162528093, on S75 feature head 2068c567:
FILLET 35136.38448349048 mm³, CHAMFER 35246.19666124542 mm³,
SHARP 35053.32842228122 mm³. All 35 cumulative saved edits passed;
16 native hole operations and 16 cylindrical walls per variant. One
extrusion, no repair solid, no Boolean combine, no mirror. FILLET uses
one fillet and four chamfers, CHAMFER five chamfers, SHARP four.
The retained production STEP comparison passed unchanged: max deviation
0.010313716250066083 mm (limit 0.05 mm), signed volume difference
-2.9103830456733704e-11 mm³. All prior independent geometry and edit
expectations remain intact. Historical mirrored-wedge experiments above
are superseded by this native construction and not used by the source.
Pin the accepted S75 merge c7ceb2d441d209a06920b261684da44b1fa1b10b and requalify all
12 active variants on the actual integration candidate before merge.

## Reusable hole composition candidate (#333)

Forge DEV PR brainboxemb/lib.py.cad.forge.DEV#341 provides the approved
composition-first public API. Candidate pin d6a44bfe18d5f578b00c88d831ee8019d963b957 / step0078 is a review
pin only, not a released upstream version. The four local ordered drilling
operations are authored once, copied, rotated and positioned on both arms.
All three variants use the same source. Keep every accepted expected geometry,
parameter, edit (12 + 11 + 12), command count and STEP tolerance unchanged.
Do not merge until the upstream step is accepted and this branch has been
repinned to the accepted revision and requalified against the active catalog.
Focused native qualification subsequently passed on review pin 3201dcd0dcdb1749a877dfbff2c847bc4f11c4f3 (run 47193070988): FILLET 35136.38448349048 mm³, CHAMFER 35246.19666124542 mm³, SHARP 35053.32842228122 mm³. All 35 cumulative saved edits and 16 native holes per variant passed. Independent STEP maximum deviation 0.010313716250066083 mm (limit 0.05 mm). Shared geometry source shortened by 24 lines. Full active catalog candidate qualification uses latest test-corrected review pin; final acceptance still requires the accepted upstream revision.

Forge DEV #341 full exact-head qualification 47194175247 passed and S78 merged to dev at e402dc8c7adfc4d0448b8d6194b174804d0603b2. This candidate pins that accepted snapshot and requalifies the complete active catalog before integration. Permanent upstream qualification and catalog acceptance remain separate checks.
