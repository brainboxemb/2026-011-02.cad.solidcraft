# Native process reuse (Forge DEV snapshots)

The existing production runtime-role batching is retained: one Forge wheel,
one image pull, one container per selected model batch. Production Forge's
builder-scpf and headless replay still execute CLI subprocesses; upstream Forge
DEV #245 (S59) is a complementary container-batching optimization, not a proof
of a persistent model process.

The experimental snapshot adapter now owns two lazily opened native processes:
one builds every selected model and exports STEP/STL using the active native
document; the second opens the saved .sc documents and performs independent
parameter verification without saving the edits. Both reuse Forge's existing
SolidCraftConnector. Between models, file.new must produce a distinct document
identity, no bodies or parameters, no timeline/sketch/selection residue and only
an empty root component. No failure fallback silently restarts a process.

Model IR, observed authored commands, per-model session slices and reopen
verification are retained. The batch report records actual connector PIDs,
initialization exchanges, model document identities, timing and remaining CLI
snapshot invocations. Native exports have their own trace. Default and complete explicit-camera snapshots now use the same persistent
build session. Partial/unsupported camera and exploded-presentation modes keep
the original CLI path; no supported native error silently falls back.

## Measured qualification

- S58 pre-optimization exact final PR #336 run 47068923802: five models,
  four parameter reopen checks, 100 module tests. From image pull completion to
  CAD plan completion: 11.51 seconds (includes container startup/version check).
  Source inspection: 5 build MCP + 4 reopen MCP + 5 STEP + 1 STL + 6 PNG +
  1 CLI version probe = 22 native invocations.
- Initial S52 draft #338 run 47069846700: 3 models, 104 module tests; observed
  2 persistent MCP PIDs; model batch 5.16 seconds.
- Rebased S58 draft #338 run 47070251977: all 5 models, 105 module tests,
  20 sequential parameter edits and Vent Plate native wall positions passed.
  Observed exactly 2 persistent MCP PIDs (8 and 24), 5 distinct build document
  identities, batch 5.88 seconds; image pull completion to CAD plan completion
  9.81 seconds. The 6 existing CLI snapshots and version probe remain, for
  9 native invocations instead of 22. Timing is one run per candidate on
  shared runners, not a controlled benchmark; compare counts independently.
- Final exact-head S58 PR #338 run 47070797507: 107 module tests, all five
  models, all 20 edits, expanded empty-document assertions, two actual
  persistent PIDs, six measured snapshot CLI invocations and one version
  probe. Batch 6.00 s; pull-complete to plan 9.97 s. Total native invocations
  22 to 9, with original camera behavior unchanged.
- Merged to exp via /merge at 720ce50d85a779e7ea872e9b7bb949fed1f17d83.
  Permanent CI runs 47071127198 and 47071123563 passed. Follow-up #339 covers
  PNG camera parity. The standalone batch report remains local output / CI
  log evidence; per-model export/session evidence is published.

## Session-native PNG parity (#339)

Exploratory run 47071852601 proved exact byte and pixel equality for Vent
Plate and Simple Box default/iso renders and the custom top camera. The
SolidCraft 0.53 legacy MCP screenshot accepts an explicit camera even though
tools/list does not advertise it. The consumer uses Forge.screenshot for
default views and the existing native transport for full cameras pending
Forge DEV #247.

Implementation PR #342 run 47072396698: 110 module tests and all five models
passed. All six PNG Git blob IDs exactly match the previously published CLI
artifacts, including Simple Box top.png. Observed two persistent PIDs, zero
snapshot CLI invocations and one version probe. Thus the current five-model
batch uses 3 native invocations rather than the original 22 (86% reduction).
Measured batch time 5.04 s, versus 6.00 s for the prior session-only
optimization; pull-complete to plan 10.61 s, versus 11.51 s baseline. These
are single shared-runner samples, not a controlled speed benchmark.

Per-model presentation evidence records exact hashes, camera and elapsed
time without duplicating PNG bytes in the exported trace. Existing partial
camera and exploded-view configurations remain on their qualified CLI path.
