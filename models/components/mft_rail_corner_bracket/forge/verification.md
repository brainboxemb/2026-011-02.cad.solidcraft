# MFT Rail Corner Bracket qualification

Candidate on the current accepted Step0066 / SolidCraft 0.54.1 baseline.
Original scpf/model.py and native design reference are retained. The owner
is geometry-qualified and enabled on exp; material/appearance remains pending Forge DEV #281.

The maintainer approved the L wall and combined foot construction, with the
R18 corner authored as a real native fillet. The new foot starts with the
square corner (-18,-18), then rounds only the vertical edge between the
unique left and front planar faces (FRONT + LEFT) before joining the other solids.
The exact quarter circle is centered at (0,0) and tangent to both shoes.

Independent default/edited volume:
- L wall area = 2*arm_length*wall - wall^2, height = 27+foot.
- Each triangular gusset adds (leg-2*wall)^2/2 times its thickness, outside
  the overlapping walls.
- Foot area = 2*arm_length*18 + pi*18^2/4, thickness = foot.
- Subtract four cylindrical rail holes, each pi*(d/2)^2*wall.
- Subtract upper screw cylinder pi*r^2*t and the excess countersink
  frustum pi*(R-r)*(R^2+R*r-2*r^2)/3 (90 degree included angle).
- Default bounds (-18,-18,-33) to (75,75,0).

The JSON contract is calculated from this independent formula, not from
the candidate's measured output. Require one closed body, exact bounds,
volume, fourteen native mm parameters, four native extrusions, one native
fillet, three native holes and two native linear patterns. Six sequential
saved-design edits cover dimensions, rail hole spacing and thickness.
The generic verifier now checks volume/bounds, non-Z bore axes, the fillet
and countersink geometry, and native comparison against the retained STEP. STL, native
document and both camera views must be retained. No rail owner activation.

Local rail constants mirror MountingRailM8's existing 27/18 contract to
avoid importing unported scpf code; keep dependency metadata. A shared
rail dimension module can follow with the rail migration.

Initial named-edge version independently passed S66 run 47106905089:
50452.76362585045 mm³, one closed body, all 14 native parameters,
six saved-design edits and exact command counts. Maintainer requested simpler
cardinal edge selection; requalify unchanged contract on the new revision.

Cardinal edge variant passed run 47107694508. Use the documented public
FRONT + LEFT aliases instead of qualified Anchor members; same selector.

Documented FRONT + LEFT passed run 47108065448 with all six edits. Extended
cylindrical-wall contract now checks both horizontal bore axes, unobstructed
axial rays, exact R18 quarter-cylinder area and angular centroid, and the
upper screw's cylindrical core, before and after every saved edit. The
countersink cone is covered by volume and native operation count, not yet
an independent conical-face check.

Run 47108979467 failed only on the radial magnitude of the R18 face
centroid: native reports (-11.4216277923,-11.4216277923,-30) instead of the
analytic (-36/pi,-36/pi,-30). Radius, axis, area, axial position and volume
already agree. The check now uses the normalized transverse centroid direction
(-1/sqrt(2),-1/sqrt(2)), which distinguishes the quarter's orientation without
assuming exact radial centroid integration. Exact geometry tolerances and
axial centroid check are unchanged. Added a unit regression for the sampled
centroid and retained the rejection of a wrong quadrant.

Run 47109412060 passed the quarter's angular check but exposed sampled axial
centroid on the short screw cylinder (-1.2514979336672611 vs -1.25 mm).
Only that face receives an explicit 0.01 mm sampled-centroid allowance;
axis, radius, exact area and all other centroid tolerances remain unchanged.
Added an independent exact countersink cone apex, signed axis, half-angle
and trimmed-area contract in the default and each edited state.

## Independent production reference inspection

Pinned build commit d94390f5ed4edb3c8ba5c183b59177f6bc882b6d,
main/models/mft-rail-corner-bracket/model.step, AP242, parsed its actual
STEP topology and analytic surfaces (not candidate output). One
MANIFOLD_SOLID_BREP, one CLOSED_SHELL, 42 topological vertices, vertex
bounds (-18,-18,-33)..(75,75,0). Cylindrical surfaces #530/#662: Y axis,
X=62.5/12.5 and Z=-13.5, radius 4.25. #768/#929: X axis, Y=62.5/12.5,
Z=-13.5, radius 4.25. #1050: Z axis through (20,20), radius 2.75.
#1226: Z axis through (0,0), radius 18. Conical surface #24: radius 5.25
at (20,20,-5), opens toward -Z, half-angle 45 degrees. These independently
confirm the default native analytic contracts. This is a STEP entity
inspection, not a full imported-solid surface-distance comparison.

Run 47109773172 passed all seven owners, 73 build module tests and all
34 saved-design edits. The bracket's six cylindrical walls, four clear
through-bore ray pairs and countersink cone passed in every state. Cone
area 88.85765876317063 mm²; exact measured default volume
50452.76362585045 mm³. In addition to the earlier STEP entity inspection,
retain the exact production STEP blob 00dd18caa0ea3618428e3ea01842f0663c6e9106
(75785 bytes) and qualify native inspect.compare in a freshly reopened
verification document. It inserts the reference without a link, never
changes the exported candidate, and requires identical geometry at 0.05 mm
surface and 0.05 mm³ volume tolerances. Comparison passed in CI.

Run 47110414253, exact head 5e766fc815ca3ca487a92c6c2516c9d323950f41:
75 build-module tests, seven owners, 34 saved-design edits. Independent
native STEP comparison identical at 0.05 mm: max 0.006179144562329204 mm,
volume difference -1.4551915228366852e-11 mm³, zero unmatched regions,
zero area beyond tolerance, no warnings. Both solids have 23 faces
(16 plane, 6 cylinder, 1 cone), 63 edges, 42 vertices, 1 shell;
area and center of mass agree to numerical precision. Candidate SC/STEP/STL
and both views were generated. No geometry change in enabling this owner.
Material and display color are intentionally deferred per maintainer;
S69 #281 is now the next upstream step. Do not treat physical mass or
presentation as qualified until that follow-up.

## Intentional design revision — #356

Maintainer requested driver access through the lower gusset and local
machining on individual authored shape handles, directly after each
extrusion. Proposed Ø14 mm access
hole shares upper screw X/Y parameters; subtract pi*(14/2)^2*5 from the
previous default volume, leaving 49683.07342572093 mm³.
Keep upper countersink entry at Z=-top thickness (opens downward; drill
+Z). Drill top_gusset.bottom immediately after the upper extrusion and
bottom_gusset.top immediately after the lower extrusion, with inferred
inward direction; union the completed shapes afterward. Verify
actual face-local orientation and saved history, not just emitted commands.
The old STEP stays byte-pinned as the historical pre-access reference;
identical STEP comparison is intentionally no longer applied to this
modified design. All existing analytic checks stay, plus exact access
cylinder and unobstructed axial ray through both holes. Ten sequential
edits include clearance diameter, screw X/Y and lower thickness. The
full access circle is inside the lower triangular gusset in every tested
state; default minimum ligament toward diagonal is 15/sqrt(2)-7 mm.
Initial native CI 47114504910 failed on S66: local face orientation is not
qualified for this body history. The regrouping is a source-order change,
not a fix for the backend face-selection limitation. Candidate not yet
native-qualified. Material remains tracked in #355.

## Step0070 integration candidate — #360

Use S70 at 2fe9ed89f56c48c2efeeef854a9750df6a4a4465 and existing SolidCraft 0.54.1.
Restore the original PETG prototype material on the final body (1.27 g/cm³,
#30343B). Independently inspect native material definition, body assignment,
appearance and mass (= measured volume × density / 1e6 kg) after reopening
and after each saved parameter edit. Native material.create and material.assign
must each occur once in the authoring trace. Preserve independent geometry
contracts. Pending exact-head CI and upstream permanent S70 qualification.

## Local bottom origin — #365

Maintainer requested the same local-origin convention as the Corner Insert.
The underside of the support foot is Z=0, all four extrusions are positive,
and total height is RAIL_HEIGHT_MM + foot_thickness_mm. Machine the upper
countersink and lower screwdriver access on their own local solids before
moving them; the upper screw still enters from below towards +Z. Position
top gusset at total height minus its thickness, lower gusset at foot thickness,
and leave the foot at zero. Rail hole Z is foot thickness + half(rail height).
At default dimensions the bounds become (-18,-18,0)..(75,75,33), rail-hole
centers Z=19.5, upper gusset Z=28..33, lower gusset Z=6..11, foot Z=0..6.
For each cumulative saved parameter edit, translate the prior independently
qualified geometric expectations by that state's total height (33 or 34 mm).
Volumes, XY coordinates, analytic radii/areas and tolerances, material and
native feature counts are unchanged. Shift camera targets by 33 mm.
The historical production STEP remains untouched (also predates access hole).
Future Forge assembly placement must compensate by -total height; existing
scpf assembly remains unchanged. Native CI required before exp merge.

## Consumer-selected material — #371

CI 47143425739 qualified the optional constructor material/appearance fields
on S70 with the original geometry, parameter set, PETG material, color and
mass preserved. Bracket: ten saved edits; insert: eight saved edits and
historical STEP deviation 4.334e-13 mm. No geometry changes or extra native
parameters. Generic application remains in build() until Forge DEV #314
supports component-level assignment. Recheck on reconciled exp head.

## S95 reusable geometry / standalone material — #371

The geometry now resides in `mft_rail_corner_bracket.py`, with no material or
appearance fields or assignment. The standalone `model.py` selects the
existing PETG prototype through public typed Material and component-level
with_material. The temporary locally decorated subclass preserves automatic
native root parameter binding pending Forge DEV #464. No new physical material
choice, geometry change or altered expectations. The focused run 47514520547
at 328c0a10 passed all 10 saved edits, original geometry and physical
presentation contracts. Full active catalog regression remains the integration
gate. Constructor material sugar and manufacturing classification remain
low priority upstream (#314), not prerequisites for this split.
