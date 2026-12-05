# S100 original wooden cabinet migration

First focused native execution probe of the existing five-panel cabinet.
Preserve the twelve input dimensions, five lightweight panels, five plywood
boards, eight linked corner brackets, four mitred strips and the fixed
plexiglass window (23 physical bodies). Keep source local datums and named
subassembly hierarchy. Material selection stays in the assembly/presentation
layer and reuses the already-qualified panel and bracket components.

The original production STEP blob 4149ea741e9d54a158ee406d935551c3661f643b
is retained without modification. Independent world-space body comparisons,
native parameter edit/restore, occurrence identity and original interference
state must pass before activation. In particular the S100 shared CornerBracket
must be compared against the cabinet's retained production STEP; no assumption
of equivalence from standalone qualification. No geometry redesign or
publication claim at this stage.

Focused run 47565481144 constructed all 23 closed physical bodies (native
5.98 s). The model-owned baseline and 20 edit/restore states derive from
source dimensions, rectangular/trapezoidal area formulae, analytic rounded
board volumes and quarter-turn transforms. The default corner bracket
volume is the independently qualified standalone source reference, not the
cabinet candidate. Test all original root parameters in the native table;
the bracket width and corner-radius edits require separate independent
bracket geometry expectations. The existing original cabinet STEP remains
the acceptance source for baseline parity; add multi-body native comparison
after #470's generic comparator is integrated. Preserve material assignment
and five panel/eight bracket/two side/two horizontal and two vertical strip
linked definitions. All modeled source interfaces must remain non-interfering.

Run 47565670221 passed default and reopened assembly checks and the
opening_width_mm=854 independent physical assembly expectations, then
failed on zero recomputed/restored counters (existing Forge DEV #494).
The next diagnostic uses the existing per-edit exception for all explicit
assembly states to identify precisely which of the twenty changes report
zero counters. Every edit still requires the source-derived physical
change and save/reopen checks; narrow the exceptions to observed cases
before activation. No generic gate relaxation.

Run 47565818144 independently passed opening width, opening height and
cabinet depth edits/restores (six states, all zero native counters with
physical change). The frame thickness edit failed geometric match for body
5. This is not a telemetry exception. Reconcile accepted Benchdog Clamp
92f0bae5 and use its generic native multi-body comparator for a separate
default STEP probe. The twenty-state edit contract remains in parent
4a400ef5; this commit deliberately runs only default/reopened assembly and
original STEP parity before further edit diagnostics. Restore edit checks
before activation. No source geometry change.

Run 47566047676 passed all 23 original production STEP body comparisons,
max deviation 0.010314 mm, max absolute volume difference 2.4011e-10 mm³.
Native 112.06 s, including 215 million two-way sample points at the
existing 0.25 mm spacing. Default/reopened assembly and material checks
passed. Restore the complete twenty-state edit contract. Run the previously
failing frame thickness edit last, preserving its exact independent bounds
and volume oracle. Improve unordered body mismatch diagnostics (closest
world bounds) without changing the acceptance gate. The owner remains
process-disabled until native edit qualification is complete.

Run 47566376432 independently passed eighteen edit/restore states before the
frame thickness edit. Twelve states show the known zero-counter symptom;
six return ordinary counters. Narrow exceptions accordingly. At frame
thickness 13 the bracket bounds follow the source exactly, but its volume
changes from expected 35136.38448349045 to 35139.04855406073 mm³, despite
no authored bracket geometry input changing. Do not waive this mismatch.
Run frame thickness first from a fresh saved document to distinguish a
single-edit defect from accumulated edit history.

Independent local CadQuery reconstruction of the original SCPF bracket
profile, edge treatment, wedge relief and four screw seats reproduces the
default volume 35136.384483490474 mm³. Changing R4 to R5 gives
35182.89299351899 mm³; changing width 24 to 26 gives 38256.53174226175 mm³.
Add four source-derived bracket edit/restore states, including the matching
rounded board volumes and changed front/rear bracket poses. The full contract
now covers all twelve original inputs (24 states); the owner stays parked.

Run 47566758387 reproduced the same 2.66407057028 mm³ bracket volume
increase on the first frame-thickness edit from a fresh reopened native
assembly. Therefore it is not accumulated edit/restore history. Create
an internal focused qualification of the actual CornerBrackets subassembly
with eight linked occurrences and the same three root parameters. It uses
the unchanged shared component and the original source placement formulae.
The full 24-state cabinet contract is retained unchanged. This diagnostic
is not an additional public model and cannot activate the cabinet.

Run 47566901316 selected a qualification-only ID directly and executed no native models; it is not evidence. Select the parked owner explicitly with a temporary diagnostic source entry, then restore forge/model.py before any integration.

Run 47566976836 was a genuine focused native run (19.28 s), eight linked
brackets with all six thickness/radius/width edit/restore states passing
and stable reopened occurrence identities. The thickness and width edits
show tracked zero counters; radius has ordinary counters. This proves the
isolated bracket geometry and placement API are not sufficient to reproduce
the full cabinet failure. Add only the real WoodFrame sibling with all
shared source root parameters; keep exact source expected geometry for
all thirteen bodies. Test the same six states. Do not report a general
placement defect until the failing interaction is isolated.

Run 47567123157 reproduced the exact bracket volume drift with only
WoodFrame plus CornerBrackets (13 physical bodies) and the original source
root parameters. Eight brackets alone passed. Reverse only the order of
these two subassemblies as a diagnostic, not as an accepted modeling
workaround. On a geometry mismatch log changed native parameter rows to
identify unintended cross-definition dependencies; the independent body
contract and tolerances remain unchanged.

Run 47567256266 passed all six edits/reopens in the same 13-body
subassembly after reversing only the two sibling instance calls. This
isolates a native order-dependent recomputation problem, not an incorrect
cabinet equation or incomplete bracket modeling. Existing upstream #210
has the exact evidence and source refs (comment 7445103521). No new issue.

For diagnostic purposes only, run the complete original 23-body cabinet
with the two sibling calls reversed and the full 24-state source-derived
contract. This is not authorization to integrate an ordering workaround.
The model stays process-disabled and the original source order is retained
in commit 40fe1d78. The optional independent CadQuery bracket oracle below
reproduces the source-derived bracket edit volumes and confirms rigid
translations preserve volume.

## Design correction — wood thickness drives fixing-seat positions

The designer clarified that the fixed bracket envelope does not imply fixed
local geometry: material_thickness_mm controls the fixing seat locations.
The migrated assembly omitted this existing parameter binding. The SCPF
cabinet also omitted plywood_thickness when instantiating the component.
Bind the existing Forge component parameter to frame_wood_thickness_mm;
restore the original WoodFrame-before-CornerBrackets order in the full model
and reduced diagnostic. No component redesign or tolerance change.

For 12 -> 13 mm plywood, the two fixing axes on each arm move from 24/42
mm to 25/43 mm in the bracket-local frame; the fixed arm cross section and
hole sizes are unchanged. The four separated seats remove the same volume
at these positions (also consistent with the previously qualified standalone
material_thickness edit). The volume check is retained but is insufficient
on its own. Each of the eight physical bracket occurrences now has four
explicit model-owned local cylindrical bore axes, mapped to world coordinates
using its independently expected frame. These checks run at baseline, each
edit, and each reopen through observe_assembly. The independent CadQuery
oracle now accepts wood thickness explicitly; execution of its new case and
native qualification are pending. Previous order observations remain diagnostic,
not proof that the intended design requires rigid geometry; see upstream
#210 correction comment 7445220008. Publication stays disabled.

Corrected native focused run 47568537585 on a9ac2958 passed, using the
original WoodFrame-before-CornerBrackets order. All 24 saved edit/restore
states and each reopened assembly pass. Each state checks 8 occurrences ×
4 independently expected local bore axes; original 23-body STEP parity
passes again. CadQuery 2.8.0 independently confirms all four cases, and
12/13 mm solids have a 607.0081295418605 mm³ symmetric difference despite
identical total volume. Existing per-edit #494 counter discrepancies remain
physical-evidence-gated. The old diagnostic probes are preserved at their
exact historical commits, not shipped as additional model owners. Activate
only through the full catalog candidate gate; publication still pending.
