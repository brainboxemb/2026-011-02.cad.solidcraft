# Corner Coupler — plain native verification

Retained source: `models/components/hub75_frame_coupler/reference/hub75-screen-2panel-couplers.json`,
pinned Git blob `a33efc1531e6e14116bd667f584ff9bb5659c0a7`, actual SHA256
`ed5e40736fa09026285d798ca4bdf04cefa6040cc3a6976ce891f203b425d954`.
The historical upload documented hash differs; no byte-identical upload claim.
The independent numeric oracle (`reference-replay.py`) reads original sketch
points/through points, native lofts and original solid operations, not the
Forge candidate. Left component 90: 93,103,106,124,126,128. Right component 94:
97,107,110,130,132,134. Right feature 136 is included only in the independent
Large configured control. Normalize X by ±panel_w, Y at the mounting datum,
Z at the panel edge.

| Plain state | Left reference volume (mm³) | Right reference volume (mm³) |
| --- | ---: | ---: |
| Small | 5672.531923970387 | 5672.531923970386 |
| Medium | 12743.41449385784 | 12743.41449385785 |
| Large | 27483.103410844236 | 27483.103410844233 |

Independent source run [47375486564](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47375486564).
Native candidate run [47376065042](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47376065042)
and exact operation-count/fixture run [47376368809](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47376368809)
passed both variants, all saved Small/Large/restored Medium edits, appearance
and one closed body. Medium STEP maximum deviations: left 0.011412906722664361
mm, right 0.0121391033687 mm, zero area beyond 0.05 mm, spacing 0.25 mm.
Both candidates and imported STEP have 46 faces and 119 edges; volumes and
surface areas agree to numerical roundoff. Numerically evaluated stock and
loft path segments agree with both reflected source profiles to 2.57e-14 mm.
Pinned left STEP blob `aee56830a866a80c17bfd8d197e65480d00e4e8c` (114678 bytes), right
`44175fd54620991fca20148396fa60bd8633440e` (113454 bytes). Both are independently generated and were
transferred without byte changes. Native commands: one extrusion, one loft,
three holes, fourteen exact three-point arcs per side; the right also uses
one native solid mirror. No explicit radius/mirror API workaround is required
for the whole-solid mirror. Native Path2D radius constraints remain upstream #369.

Large right with the original panel-pin feature enabled independently measures
27460.56876674003 mm³, not claimed as candidate coverage. Native configuration
and suppression remains upstream #399; original nine-variant SCPF family and
tube interfaces remain parked and unchanged.

## #414 — optional reference pattern qualification

The create-time Boolean defaults to False; the plain entry is unchanged.
The new patterned entry uses original fixed alternating 5 mm reference
ticks and cross, applied from the stock.front rear face in one extrusion.
Partial end ticks are clipped by the actual solid. Blind Ø3 mm holes taper
to Ø2 mm over a 0.5 mm tip, with total depth limited by a 0.7 mm rear floor.
Use native Cylinder + truncated Cone and native rectangular feature patterns.
Original-source numeric replay is independent of the Forge candidate.

All nine saved patterned rows compared against separate retained-source
STEP files in run 47387067895; transfer run 47387565024 is green.
Both preserve 0.05 mm surface/volume gates and 0.25 mm spacing.
Source blob a33efc1531e6e14116bd667f584ff9bb5659c0a7. No radius design
change or native configuration table/pin suppression in this integration.

Corner reference holes 2/4/6 per side (S/M/L). Eight native sketch arrays,
two native feature arrays, two cones and zero revolves; right uses one
native solid mirror of the patterned left. Independent left patterned
volumes 5639.3458406253385 / 12668.653364026233 /
27377.588106675616 mm³; right equal within numerical roundoff.
Maximum STEP surface deviations 0.011875746 mm left and 0.012139104 mm right.
Medium pinned STEP blobs 8acdfabe3e6c27a70af34690b7d995d738108eec (left)
and f6332f954b92562778bf2dc4d51c2772dd55ae10 (right).
