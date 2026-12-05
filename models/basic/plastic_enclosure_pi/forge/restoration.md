# Pi enclosure restoration — #376

The retained production-replay.json and production-reference.step are evidence
of the pre-restoration, already-regressed SCPF geometry; do not overwrite them.

Corrected connector geometry uses the original lower-left SCPF offset intent
from Forge OLD PR #18 (2026-11-10, 8f430064). Change0018 (5af4a523, Nov 16)
changed rectangles to centered but the consumer offsets were not migrated.
Front centers (-31.3,9.5), (-16.5,9.5), (-3,9.5), widths 10,8,8, height 4;
end Y [-25,25], Z [8,22].

The maintainer approved restoring the vent orientation to the saved upstream
design (tangency-labs/solidcraft 17a1a2cde8e1ec2946a14c267c024b65d7ad04cb,
tests/action_matrix/designs/pi-case-0.8.sc, sketch 13 and pattern 15).
X [-22,6], Y centers -14,-7,0,7,14, width 3, pitch 7. The companion UI script
requests width 5, but persisted geometry is 3. This is a separate approved
design correction, not just an origin migration. Other source features remain
unchanged. The restored replay alters exactly nine rectangle commands,
independently of the Forge model. It retains all other source operations.
The diagnostic candidate is NOT qualified until native default and six
saved/reopened states pass the existing tolerances and command contracts.

## Restored geometry qualification — 2026-12-05

Independent native diagnostic run 47521106617, exact source 1ca133af,
passed all seven STEP comparisons (default, five cumulative edits, atomic
restore), native material, command counts and saved parameters. Default
max surface deviation 0.0000018093083182 mm; all edited states <=
0.010657222249 mm (unchanged 0.05 mm tolerance); absolute volume delta
< 0.00000000005 mm³. Nominal solid volume 23844.172022030103 mm³.
New independent STEP blob f4da31253e08aed2ce2bd698beef67992d97cc4b
was exported from corrected source replay before Forge execution; retained
verbatim, verified by blob digest. Previous production STEP/replay remain
historical evidence, not the current acceptance target. No diagnostic runner
or workflow hooks remain in the integration candidate.
