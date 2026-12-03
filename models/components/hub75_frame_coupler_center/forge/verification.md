# Test only — mirrored base

Maintainer requests one closed quadrant, three native sketch mirrors and one native extrusion on accepted S80. Isolate base only to distinguish coincident-axis profile problems from later guides/cuts. No new API, no geometry workaround, no integration. Independent volume derived via Green's theorem, line cross products and signed circular arc integrals of retained source feature 65 in Forge DEV S81 review fixture hub75_center_reference.json (source blob a33efc1531e6e14116bd667f584ff9bb5659c0a7). Medium 12124.449355770332 mm³; Small 5099.446237180223; Large 23284.97247436045. Preserve original 0.05 mm³ and 0.0001 mm checks; verify saved coupled size edits if initial extrusion succeeds. No claim of native qualification yet.

First native run 47219174086: one closed Medium body, volume
12124.449355770334 mm³, exact expected bounds. Small and Large edit checks
were reached and passed before the final return to Medium was rejected by the
verification harness: recomputed=0, restored=2, errors=[]. SolidCraft restored
cached features. Require a real parameter change and either recomputation or
native restoration; continue to verify the complete parameter table, body count,
closure, bounds and independent volume after every edit. Retest unchanged model
and expectations; no geometric tolerances relaxed.
