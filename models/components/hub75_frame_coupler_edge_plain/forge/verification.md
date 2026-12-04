# Edge Coupler — plain native verification

Independent source: retained `../hub75_frame_coupler/reference/hub75-screen-2panel-couplers.json`
(relative to the components directory; actual pinned blob
`a33efc1531e6e14116bd667f584ff9bb5659c0a7`).
The actual retained bytes have SHA256
`ed5e40736fa09026285d798ca4bdf04cefa6040cc3a6976ce891f203b425d954`;
the historical upload's documented hash differs, so no byte-identical upload
claim is made. Source component 85, operations 88,89,98,99,102,112,114,116,118,
120,138,141; source panel-pin feature 122 is excluded from all plain rows.

The independent numeric replay (`forge/reference-replay.py`) reads original
source expressions and original arc through points, uses the native lofts,
and does not derive the reference STEP from the candidate model. It is an
optional qualification utility, not imported by the model. The candidate uses
public Forge geometry with no numeric freezing. Four independent oracle states
and arc point evidence are in [run 47373613271](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47373613271)
and [artifact 15860189332](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47373613271/artifacts/15860189332).

| State | Independent volume (mm³) | Candidate volume (mm³) |
| --- | ---: | ---: |
| Medium | 11788.368618484608 | 11788.368618484586 |
| Small | 4262.864504388136 | 4262.864504388132 |
| Large plain | 28480.57240765848 | 28480.572407658477 |
| Restored Medium | 11788.368618484608 | 11788.368618484586 |

All four candidate states have one closed body, original red appearance and
eight editable parameters. Small/Large/Medium edits are atomic, after reopening
the saved native model in an independent session. Medium independent STEP
maximum deviation 0.011412906722662873 mm, zero surface area beyond 0.05 mm,
0.25 mm spacing, equal surface area and volume, 66 faces and 168 edges on both
models. Actual candidate arc start/through/end points for stock, both loft
profiles and all six rounded wedges match the retained source in all three
sizes to within 3.58e-14 mm (numerical roundoff). The original STEP is pinned
as Git blob `96c41ad2d93dcb038b5b0ec07074cf96438fe5ad`, 206151 bytes,
SHA256 `ef1abc8850b975044b7bdbe2a2b30c363379d6544f4b71e7675800a001b2c1ed`.

The source Large with panel-pin enabled is independently measured
(28458.03776355427 mm³) but is not claimed or activated in this plain owner.
Original configured Edge/Corner owner and released sources remain unchanged.

Native Hole depth is measured from the material entry face. The original
revolve's 0.025 mm air-side extension is intentionally not added to the
counterbore depth. The six tangent wedges are applied together from the
historical stock back datum inward to Y=0, avoiding disconnected temporary
bodies. This exactly preserves source feature 138.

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

Edge reference holes 4/8/12 (S/M/L). Six native sketch arrays,
three native feature arrays, three cones and zero revolves. Independent
patterned volumes 4212.821856953138 / 11659.32703259724 /
28291.908487150155 mm³. Maximum STEP surface deviation 0.011412907 mm.
Medium pinned source STEP Git blob f3462cfac601dacc6374fcb7f5cd50f08127e913.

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
| edge-receiver-plain | 14502.135374092 | `275f0c96741d6301b01c9ee203ff02d62e54e57e` |
| edge-receiver-patterned | 14371.109788204 | `9b211eaaa07b6221113f615e4e99e21f76118cb0` |
| edge-rail-plain | 14890.093727430 | `341b162c8fc8f741ac790a44422250af3c8f0c6d` |
| edge-rail-patterned | 14759.068141543 | `bdbc07b3752fc0a446618e7a4e935faf9f25573e` |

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
