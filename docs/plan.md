# Repository plan

This file contains unfinished work only. Historical migration evidence is in
[migration-history.md](migration-history.md); model-local verification files
and exact CI/PR records remain the source of acceptance evidence.

## Now — isolated Forge DEV consumer (#331)

Current accepted exp baseline: Forge DEV Step0100
`a9668ebd386b1858b1803d767fb71b290a026807`, SolidCraft 0.54.1 / runtime
v0.3.11. Pin-only #464 squash 6f1f881d, full candidate 47558712818
(28 variants, 27 parameter contracts, 131 saved edits, 15 STEP comparisons)
and permanent 47559032347 green. Pi #458 squash 1d7edc8b, permanent
47559420931 green; native applied annular post pattern and later shell-relative
cuts pass all six saved edits and independent STEP. HUB75 panel #463 is
accepted, with one eight-body definition and no artificial material or child
components. No remaining HUB75 dependency on upstream #494.

### Current delivery order

1. HUB75 display #461: five native Standard/Rail/Receiver and patterned
   qualification cases passed S100 (47559475936, Pages 47559475952).
   Squash 45d028a3 retains process:false by the original #430 scope;
   permanent exp CI 47559750065 green; #430 closed. Do not equate Free fit geometry
   with a qualified Installed assembly.
2. HUB75 screen pair/five-panel #465: focused 47559328314 and reconciled
   47559517627 green. One shared eight-body panel definition, two/five
   physical instances, 16/40 bodies, zero contacts, exact retained world
   poses, saved reopen. Full active gate 47559854838 passed 30 variants / 29 parameter contracts / 131 edits / 15 STEP comparisons. Squash 276ddd85 enables both owners; check permanent exp CI.
3. Guide rail #466: both retained Festool and Makita profiles independently
   passed 47559670250 and reconciled 47559973371. One editable length_mm,
   original aluminium appearance/density, independent polygon area × length
   and bounds, all six saved edits. Candidate enables the two variants after focused qualification; integrate after full 32-variant active regression; preserve the two canonical variant IDs and reference-only
   warning (third-party original STEP absent).
4. Continue remaining catalog owners by actual source dependency, not by
   adding placeholder geometry. MFT assembly requires native MountingRailM8
   sheet metal (Forge #413). Hinge needs native revolute joint parity
   (#412); do not substitute a static pose as a qualified joint. Plastic
   enclosure needs associative native Lip/SnapFit/Boss/Rest positions for
   width/length/wall edits (existing #210 placement scope); the current
   S100 plastic feature API documents literal support positions. Verify
   actual consumer before requesting a further upstream change.
5. Remaining HUB75 design decisions: #408 Small Center and #411 Small/
   Large Edge/Corner tangent-domain corrections need explicit changed
   geometry/fit approval before new STEP reference or tolerance. Keep
   Installed/elastic preload and Small/Large tube configurations parked.
   Reuse existing #17 for mechanically sourced rear/electrical integration.
6. Wall Hook #348 / #349 and Sample Plate: retain source geometry and
   independent STEP references; native drawing parity remains separate.
   Review the stale Wall Hook diagnostic before further work. Close #350
   only after checking all existing CornerBracket variant and tip-view
   evidence; do not infer acceptance from a green body-only test.

### Scope and acceptance

- Keep the original model-owner directory structure and canonical public
  variant IDs; no parallel duplicate owners.
- The model owns reusable geometry, creation wrappers choose representation
  and physical material when applicable; ordinary Python enum options do
  not need new Forge APIs. Use S100 public instance() for linked occurrences
  and immutable factory presentation variants where appropriate.
- Use independent retained source geometry, native parameter/edit/reopen
  and ownership/fit checks; no tolerance relaxation or private Forge
  imports. Qualification-only cases never appear as published products.
- Work only on exp-targeted branches, exact accepted Forge pin; no main/dev
  or Forge DEV changes. Review genuine upstream blockers in existing
  issues before creating any new issue. Do not activate unqualified owners.

## Mandatory integration rule

Every source-branch integration uses a PR conversation comment:

```text
/merge
```

Direct merge API calls, auto-merge and UI/manual merge fallback are forbidden.

## Accepted architecture

- work branch selection from matching `build.yml`;
- incremental `dev` CI from the last successful integration baseline;
- full `main` CI;
- `process: false` keeps a model owner discoverable and explicitly selectable
  on a matching work branch while excluding it from automatic/full permanent-lane
  model selection and automatic dependent expansion;
- production and experimental toolchain pins are owned by root ci.yml;
- generated `build` branch with permanent source scopes;
- Basic / Components / Sub Assemblies / Assemblies taxonomy;
- metadata-driven Display / MFT grouping.
