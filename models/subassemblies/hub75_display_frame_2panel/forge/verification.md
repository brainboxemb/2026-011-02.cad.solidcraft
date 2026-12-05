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

Before panel refactor, all five normal cases passed 47555092356 (90704255):
standard 23 bodies / zero contacts, four tube cases 33 bodies / eight exact
contacts each. 122 build, 45 CI and 29 Pages tests, native 81.15 s.

CAD #463 accepted the simpler panel on S99, squash ffbcf4f3; full run
47557026578 passed 28 active variants and 131 edits. Reconcile this branch
with that exact base. The two display panel occurrences now share one
Hub75Panel definition with eight directly owned bodies each. Reuse the
prior independent world bounds, volumes, appearances and retained poses;
remove the obsolete artificial panel material and child ownership checks.
Expected physical body counts remain 23/33, expected body-owning definitions
are 5/7, physical occurrences 9/19. No relaxed tolerances or contact gates.
Combine the generic multi-body and linked-definition-group validators and
retain both test suites. Fresh qualification of all five cases is required.

## S100 explicit instances

The simplified S99 display passed all five cases in 47557575276. Adopt accepted S100 a9668ebd via #464 and use explicit fresh instances, including immutable red coupler and aluminium tube definition variants. Identical source-derived geometry, pose, shared-definition and contact contracts remain unchanged; different handed corner arguments must still yield distinct definitions. Fresh qualification required.

Exact S100 candidate a38e585e / 47558809054 passed all five cases, 126 build, 45 CI and 29 Pages tests. Standard: 23 bodies, 5 body definitions, 9 physical placements, no interference; each tube: 33 bodies, 7 definitions, 19 placements, exactly eight intended Free contacts. One Hub75Panel definition with eight bodies and no child components; no unchecked pairs. All five saved/reopened designs pass. Native 95.05 s, host 115.01 s. Pages workflow 47558809058 green. Reconcile accepted pin-only squash 6f1f881d, then exact head qualification before integration. Owner remains parked until qualification and activation approval.

## Publication activation — maintainer approved

2026-12-05: activate all three existing canonical Standard/Rail/Receiver
products in exp after their already accepted S100 native qualification
(#461, 47559475936 and permanent 47559750065). The two patterned cases
remain model-local qualifications, never published products. This is a
publication decision, not a change to Free geometry or a claim of Installed
fit/preload, and introduces no geometry or tolerance changes. Require full
active catalog regression before merge; verify generated build inventory
and Pages after permanent publication.
