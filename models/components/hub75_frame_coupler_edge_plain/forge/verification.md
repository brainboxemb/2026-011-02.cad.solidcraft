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

## #411 native tangent-domain candidate (diagnostic)

Subtract adjacent outer radius and provisional 0.25 mm straight gap from the
inner radius bound. Use six native fillets on one half and one sketch mirror.
Small changes to R8.8734375; Medium/Large unchanged. Retain all independent
legacy geometry expectations and STEP to measure actual Small delta first.
No physical design/reference acceptance yet; do not merge.

Initial native diagnostic 47378940819 reached the saved Small edit without
orientation errors. Observed volume 4219.6754252076935 vs legacy
4262.864504388136 mm³ (delta -43.1890791804425). Keep this evidence separate
from the independent corrected-source reference (temporary #413).
The unchanged loft and tip wedge point-check utility still works without the
removed stock helper. Expected explicit arcs = four in the two loft profiles
plus six in the three tip wedges, and six native stock fillets.

Independent source oracle run 47379851880 first reproduced the original
Small volume, then replayed the same retained source expressions with only
edge_cr corrected. Corrected volume 4219.6754252077 mm³, one closed body,
unchanged bounds. Against the legacy Small STEP max deviation 0.4702413392
mm, volume delta -43.18907918043624 mm³, so this is not identical within the
original 0.05 mm tolerance. The draft candidate Small volume is now sourced
from that independent reference, not the candidate output. Medium/Large
and the pinned Medium STEP gate are unchanged. Physical fit and changed
Small STEP acceptance still required; no merge.

Focused run 47380224393 proved both Corner variants pass all saved edits
and Medium STEP with native fillets. Edge stock half with native sketch
mirror passes Medium and the first Small edit, but a subsequent saved
transition is rejected by native tangent orientation constraints
(k28,k29,k3,k4), despite positive signed tangent lengths. The draft next
isolates a direct complete twelve-corner stock profile with no stock seam
or mirror; three guide-tip mirrors remain. No geometry/reference/tolerance
change relative to the corrected source. Do not infer a Forge bug before
isolating direct and mirrored native replay on the valid contour.

## #411 — qualified direct full contour

Full 12-fillet stock contour without a stock seam or sketch mirror passed
all saved edits in focused run 47380618238. Three guide-tip mirrors remain;
the full contour has exactly the same geometry as the proposed corrected
source. The separate valid mirrored-stock diagnostic is Forge DEV #403.
Independent saved candidate Small STEP comparison in
[47381244434](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47381244434)
is identical within 0.05 mm, maximum 0.0114129067 mm, volume
4219.675425169516 vs independent 4219.6754252077 mm³. Full 17-variant
catalog run 47381468549 passed. Changed physical geometry remains draft
pending acceptance; retain the legacy independent reference and tolerances.
