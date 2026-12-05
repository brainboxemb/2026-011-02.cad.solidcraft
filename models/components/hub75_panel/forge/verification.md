# HUB75 single-component representation (CAD #462)

Maintainer-approved: one component class, shared public Forge RenderDetail enum
(#500), thin Basic/Detailed creation wrappers, no artificial material model.
The component uses the detailed source local XY/Z frame for both choices.
The Basic creation wrapper rotates and translates that local envelope to
retain the historical upright fixed cabinet-facing artifact datum; no change
to the public Basic/Detailed IDs or their existing snapshot cameras.

The expected geometry and six edit/restore states are copied from the accepted
independent #460 source-derived oracle, not inferred from the refactored code.
Only the ownership contract changes: all eight detailed bodies belong directly
to one occurrence of Hub75Panel; Basic has one body in the same component
definition class. Colors remain, artificial density and mass checks are removed
by explicit maintainer direction. All numerical tolerances, geometry checks,
parameter edits, and interference checks remain. Two rail telemetry exceptions
are retained from #494 until the native issue is demonstrably resolved.

The previous verification and reference replay scripts remain under
detailed/forge/ as historical/reference evidence; they do not participate in
normal model authoring. No new runtime or CI model-specific hook is introduced.
The cheap multi-body verifier tests passed 47555991578. Final native acceptance
requires an accepted Forge revision exporting RenderDetail and fresh full
catalog CI. Confirm the Basic fixed parameter table and world planar faces
after the wrapper rotation, and the new detail body identity/reopen behavior.
Do not merge the draft while the enum is unavailable or the tests are unproven.

Source-only build module CI 47556159682 passed all 120 tests. Use the normal
focused CI with exact unaccepted Forge #503 head 09942087e9e2aa8660d764c4797dc3c4358a773f to test
the two actual panel models, without changing exp's accepted pin. This is
candidate evidence only; the S99 marker is the base marker of the draft, not
an accepted RenderDetail release. Replace the pin with the accepted upstream
milestone before full qualification/merge. No compatibility enum or private
Forge API.

Maintainer clarification: ordinary Python enums are already supported by Forge
S99, as used in CornerBracket.CornerType. RenderDetail is declared in the
model's component module, imported by both creation wrappers; no upstream
API addition or unaccepted Forge pin is required. The earlier proposed
Forge-owned enum and draft-pin restriction above are superseded. Qualify
against the existing accepted S99 revision.
