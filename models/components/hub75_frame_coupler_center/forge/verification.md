# Center Coupler baseline — migration candidate

Actual Forge DEV S81 model copied without modification from
`4bef18155712179ab2236f9c2756b39df246bb34`, provisional pin `4aa3638b82c710e988209830bfe8f08628cf6e7b`.
The original family remains parked; its production source is retained.
Only Center is separated into an independently selectable physical owner
in exp, retaining the existing build variant ID.

Independent reference: original retained SolidCraft authoring JSON blob
`a33efc1531e6e14116bd667f584ff9bb5659c0a7`, features 65–81, optional reference details off.
Upstream native run [47207965328](https://github.com/brainboxemb/lib.py.cad.forge.DEV/actions/runs/47207965328)
passed the actual Center test and 393 native tests before an unrelated
documentation generation failure. The extracted `step-evidence` artifact
15775228118 contains the independently reconstructed retained STEP files
and native comparisons after saved size edits:

| Size | Source volume mm³ | Maximum surface deviation mm |
| --- | ---: | ---: |
| 60 | 6803.942698422333 | 0.01176260620840673 |
| 80 | 17837.386443570107 | 0.01176260620840673 |
| 100 | 41058.9480874617 | 0.011786518879426439 |

All comparisons identical within 0.05 mm and 0.05 mm³; Medium
bounds (-40,-3,-40) to (40,6,40). The independent Medium STEP Git blob is
`f108663dd05ec72fe3b5aacb891e5fc9463b4400`.
Candidate metrics: 239 source lines, 73 observed commands, nine native material
features, 1.6099 s model execution in that runtime (not total CI duration).

The model-local contract verifies native default bounds, independent volume,
eight user parameters and exact material command counts. The upstream
source reconstruction and row-edit comparisons are separate evidence.
Do not activate the owner or merge this PR before an accepted S81 pin,
independent STEP reference integration and full active catalog qualification.
Native configuration rows and optional reference details remain pending.

## Independent catalog qualification and coupled size edits

Consumer CI 47211089500 on 95175ad6 passed the exact S81 candidate on
Medium: 17837.38644357018 mm³, one closed body, eight user parameters,
three extrusions, two revolves, one loft, three native material patterns,
three native sketch mirrors, zero solid.combine. No changes to the authored
model are necessary. Exact S80 compatibility is tested separately in #381.

The retained native source artifact 15775228118 was downloaded and inspected:
retained-60.step Git blob 1cc82fa62ac6aa2b886880bbaa35b2b16d849313,
retained-80.step f108663dd05ec72fe3b5aacb891e5fc9463b4400,
retained-100.step 1221f6d936cac62edfd40c06debeee0b0d61d6af.
Independent comparison files record one closed body per size, 78 faces,
204 edges, 136 vertices and equal reference volumes within the original limits.
Small Y maximum is 4.4 (locator tip), not guide depth 4.

Add a generic atomic `changes` map alongside the existing single-parameter
edit contract. The Center size rows must change size/wall/base/guide together
as in the actual qualified upstream native request, not pass through arbitrary
intermediate shapes. Verify Medium -> Small -> Large -> Medium in the
independently reopened native document, with the original retained geometry
expectations and all eight user parameters. This is a parameter edit regression,
not native configuration table support. Exact reference STEP transfer into
the Git-accessible consumer tree and accepted S81 qualification still pending.
