# Fixed-Medium tube display frame — integration candidate

Use the accepted S99 authoring order, ordinary model entry points and model-local
expectations. Source-independent diagnostic CI 47550917696, artifact 15945847551,
contains the retained STEP placement and fit oracle for both interfaces and both
pattern states (report.json, plain-reference/report.json), the panel-detail
source replay, and the complete 33-body assembly observations. This candidate
uses the oracle STEP measurements and original occurrence/copy transforms,
not the authored assembly geometry, for mechanical bounds, volume and world pose.
The panel expectations are the independently source-derived, accepted #460
local contract transformed through the two retained source panel poses.

Each of the four cases must retain 33 closed physical bodies, 11 distinct body
definitions, the source-derived world poses, linked component groups (including
separate left and right Corner definitions with identical native display names),
material/appearance checks, and exactly eight specific Free ring/tube
intersections of 57.22517029727 mm³ each. Match contacts by full occurrence
paths after resolving expected placement labels, not by an unstable numeric
component ID or by class name alone. Save/reopen must preserve identity.

This PR is deliberately parked (process: false). Its work-branch-only selection
includes two temporary qualification IDs for patterned configurations; these
are NOT new published variants and must not enter the permanent catalog.
Before activation, restore canonical family coverage (including the standard
non-tube variant) and provide a permanent non-public configuration test path.
Retain existing SCPF sources and metadata. No Installed or elastic-preload
claim, no Small/Large acceptance, no runtime or workflow diagnostic hooks.
