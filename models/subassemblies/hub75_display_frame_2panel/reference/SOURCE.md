# HUB75 two-panel tube-frame authoring sources

These are SolidCraft authoring JSON (`solidcraft/68`), not generated Forge
`solidcraft.json` command streams. The coupler-only base reference stays in
`models/components/hub75_frame_coupler/reference/`.

## Female-slot clamp / male rails (earlier assembly)

- `hub75-screen-2panel-couplers-clamp.json`
- 932991 UTF-8 bytes, Git blob `2c2d566ff80d00b798f63758b751fc98117999f1`.
- Recovered from the complete Library text, all 33845 lines, parsed without
  gaps and matching the recorded upload byte count. Raw-byte access to that
  earlier upload was unavailable; independent original digest verification
  remains pending (#221). Do not label this an independently byte-verified
  original.
- Active rails: Edge 189/191/195/198 + 227/229/230; Corner 213/214/216/217/218.
  Clamp occurrence copies 180–183 and 219–222; feature 205 is configuration
  dependent. Use the actual source suppression flags and selected row.

## Male dovetail clamp / female receivers (new upload, revision 3)

- `hub75-screen-2panel-couplers-clamp(3).json`
- 1020599 bytes, SHA-256
  `876bd8032ee18318bb06955be2400f72554c4f6d2f33615bfb10258287080a53`.
- Git blob `11d33d7c67e54bb993df1cb6c1005bf351d4a7c3`, verified against
  the raw uploaded file in the local working container on 2026-12-04.
- Corresponding supplied `.sc` container: 9056364 bytes, SHA-256
  `f91124cd49369d261e8ad1dc271e77ff60c5ec09341266e48b4a68a0e867fa92`.
  Archive integrity checked; not retained as a binary in this commit.
- Active Edge 189/195 + 227/229/230, Corner 213/214, shared receivers
  234–237; earlier rails 191/198/216/217/218 and old clamp copies are
  suppressed. Do not mix the two interface histories.
- Eight male copies 238–245; installed bore cut 246 is active.
  `dove_fit = 0.2 mm` per flank.
- Both source clamp links match the already recorded standalone clamp
  source hashes under `models/components/hub75_tube_clamp/reference/`.
  The parent contains imported STEP representations, not the standalone
  clamp feature histories.

Both revisions define tube OD 10 mm, wall 1 mm, nominal length 360 mm,
X-aligned axes at Y=-6 mm and Z=330/-10 mm in the source assembly.
The current Medium row is 80/4/3/6 mm (size/wall/base/guide).
Do not infer fit acceptance of the Small/Large configurations or re-enable
the parked original configured family from this source-only commit.
