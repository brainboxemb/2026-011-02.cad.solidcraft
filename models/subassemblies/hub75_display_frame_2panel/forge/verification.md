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

First focused normal CI 47554385704 (49f688f1) passed all four tube cases:
33 bodies, 11 definitions, eight exact contacts, no unchecked bodies, all 19
appearance checks and saved-document reopen per case. Native wall 95.70 s,
host 110.20 s, 119 build tests. No source-specific CI hook.

Restore the third canonical owner variant (standard, without tubes) using
the same reusable frame and independently qualified standard coupler
contracts (Edge and Corner left/right from their retained source STEP).
The standard retained source blob a33efc1531e6e14116bd667f584ff9bb5659c0a7
has the same two panel transforms and coupler placement transforms as the
tube references; normalize using mid_datum=14.5, panel_w=160, panel_h=320.
The standard candidate expects 23 bodies / 9 definitions and no
interference. This is a new qualification requirement, not a result.

Separate public variants from model-local qualification cases: all three
canonical IDs remain under variants; alternate marking cases live under
qualifications and use the exact same native build and reopen gates without
being published. The owner remains parked (process: false) until all cases
and the publication boundary are qualified. No Installed or elastic-preload
claim, no Small/Large acceptance, no runtime or workflow diagnostic hooks.
