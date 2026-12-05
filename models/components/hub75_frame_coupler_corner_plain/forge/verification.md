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

## #421 — Medium tube-interface qualification

Source oracle run [47396803111](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47396803111),
artifact 15876350604, exact source revision dce24ed9d0e7c4c227f1fbba7fe646e2d18d24ef.
The receiver assembly source is pinned at 11d33d7c67e54bb993df1cb6c1005bf351d4a7c3;
the earlier recovered rail source at 2c2d566ff80d00b798f63758b751fc98117999f1
has no independently verified original upload digest. The independent replay uses
original feature history, not candidate geometry. Receiver saved native edits
0.1 -> 0.3 -> 0.2 mm match source-rebuilt body bounds and volume.
Default Medium STEP comparisons meet 0.05 mm / 0.05 mm³ at 0.25 mm spacing.

| State | Oracle volume (mm³) | Verified STEP Git blob |
| --- | ---: | --- |
| corner-left-receiver-plain | 11150.298530400 | `64a0baac00f7f0fc5b22587800f302d892ce4597` |
| corner-left-receiver-patterned | 11075.537400568 | `409fb913b13bcc25a95b8bd14ec2b008bbb4af47` |
| corner-right-receiver-plain | 11150.298530400 | `8f7c6aa57375918b7cd463ecf40a3c8f1f443598` |
| corner-right-receiver-patterned | 11075.537400568 | `d6786f81e6afaf0d3f8bf4228b85d1eb540b848d` |
| corner-left-rail-plain | 11288.770235304 | `d7283bd0d6755fe575f3b4120cd5891cbc9fc608` |
| corner-left-rail-patterned | 11214.009105473 | `a976d0cea21d8dbc0cd3d4e6e0395139915aec78` |
| corner-right-rail-plain | 11288.770235304 | `a6b651fe09832e8bd0917c65fbc9060e604cd006` |
| corner-right-rail-patterned | 11214.009105473 | `f7d7762b3bda48bcac1615b15dbeb2b8a6a6b681` |

All twelve original STEP fixtures were transferred byte-for-byte from artifact
15876350604 using read-only transfer run 47401260268. Each is pinned in the
corresponding native expected contract. The temporary oracle/runtime/workflow
is excluded from this integration. Mesh acceptance at chord 0.04 mm passed on all twelve Medium artifacts
in run 47400198294: zero welded topology defects, one component, maximum sampled
surface deviation 0.039450 mm. Export warnings retained. All 24 Small/Large
native edits returned one closed body, but the four Small Edge variants exceed
the nominal half-width by 3.995844 mm on each side. Physical clamp fit is not
qualified. The Medium identifiers are deliberately distinct from the parked
configured-family identifiers. Existing plain/patterned entries remain unchanged.
Do not approve the pending radius redesign (#411) here.
