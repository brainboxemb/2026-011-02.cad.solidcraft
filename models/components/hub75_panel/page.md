## Source and geometry contract

This is the simplified purchased-panel clearance envelope retained in
`models/components/hub75_panel/basic/scpf/model.py` (Git blob
`21d32246eae97d5bd67afed871748fd2e00ab130`). The original rectangular XZ
sketch and symmetric extrusion are exactly equivalent to the bottom-anchored
cuboid used here; the detailed panel's different XY/Z frame is unchanged.

Independent analytic reference: one closed cuboid, six axis-aligned planar
faces, volume 159.70 × 14.50 × 319.71 = 740336.4615 mm³; local bounds
X ±79.85, Y ±7.25, Z 0..319.71 mm. No native editable parameters. The
original envelope material density and appearance are retained, but its
computed mass is not the measured mass of an actual LED panel.

The fixed default five-panel cabinet layouts were independently verified on
Forge DEV Step0094 in [run 47500240652](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47500240652).
Both cabinets reuse one body definition across five placements. Associative
cabinet positioning remains separate (Forge DEV #210). The original
detailed panel variant and legacy cabinet sources remain retained and unqualified
for regular publication. The basic model is the only currently active variant.
