# Detailed HUB75 panel — integration candidate

The retained source is reference/hub75_improved_v2.json, SHA-256
6ca80ad1c6c0e790ab7607097f5a6e9f2450c5b4f90406d94c76a66664ab3ce0.
Independent housing and connector replay scripts remain owner-local. Expected
world bounds, volumes and detail stations in model.expected.json are derived
from numeric retained-source replay (S98 run 47550895971, artifact 15944884161),
not from the candidate's output. Nominal housing and the depth/rail/bore states
were independently STEP-qualified in 47547919578. Four detail definitions and
pair/grid reuse passed 47547930631. All four atomic edit states passed actual
geometry/identity and save/reopen in 47551506239; two atomic native counters
reported zero (#494), so that diagnostic remains red on telemetry.

This clean candidate retains the original full eleven-input model and adds
permanent model-local geometry, shared-definition/pose, material and interference
expectations using the normal build module. Single edits and restoration test
the same source states independently; the atomic regression remains retained
in diagnostic PR #436, not silently waived. Explicit decorators replace the old
factory wrappers; no geometry changed. Do not merge before exact-head and S99
consumer qualification. No extra panel product or owner; existing basic variant
is retained. No Installed assembly claim.
