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

## #411 native tangent-domain candidate (diagnostic)

Use a positive 0.25 mm straight gap for all mixed outer/inner corners.
Small inner R8.8734375 and Large R8.395; Medium remains R10. Replace the
manual stock expansion with twelve native fillets on the full stock contour;
retain right whole-solid mirror. Keep legacy volume and STEP contracts first
so the actual changed geometry is visible. No physical design/reference
acceptance yet; do not merge.

Initial native diagnostic 47378940819 reached Small without orientation
errors on both sides, volume 5577.9618394673535 / 5577.961839467356 mm³ vs
legacy 5672.531923970387 / 5672.531923970386. Do not copy measured volumes
into the acceptance contract; wait for independent corrected source replay
in temporary #413, then verify both Small and Large changes and STEP.

Independent source oracle 47379851880 reproduced both legacy Small and Large
volumes, then changed only the source corner_cr expression. Both corrected
sides remain one closed body with unchanged bounds. Corrected Small volume
5577.961839495215 / 5577.961839495214 mm³; Large 27170.473706815785 /
27170.473706815777 mm³. Small delta -94.57008447517183 mm³ and max surface
0.4732065711 mm; Large delta -312.62970402844 mm³ and max surface
0.6682999329 mm versus legacy STEP. The candidate saved edit contracts now
use the independent corrected-source volumes. Medium pinned STEP and all
tolerances are unchanged; changed-design physical fit acceptance pending.

## #411 — qualified implementation, pending design acceptance

Both sides pass all three saved parameter edits with twelve native stock
fillets and two explicit loft arcs; the right remains one native solid
mirror. Independent saved candidate STEP comparisons in
[47381244434](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47381244434)
are identical within 0.05 mm for all four changed states: Small left/right
0.0118757457 mm, Large left 0.0114129067 mm and Large right
0.0099237579 mm maximum. Independent corrected and historical STEP evidence
are separate. Full 17-variant catalog run 47381468549 passed; no physical
design acceptance or tolerance changes. Keep this candidate draft.
