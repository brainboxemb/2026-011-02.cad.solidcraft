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

1. Activate the three existing HUB75 display frames on exp (maintainer-approved
   #467). All five S100 cases passed #461, permanent 47559750065 green.
   Keep the two patterned qualification cases internal; Free versus Installed
   is a separate physical design question, not a publication restriction.
   Full active catalog regression: expect 35 public variants plus 2 internal
   cases. Check permanent build inventory and Pages after integration.
2. GuideRail #466 and screen #465 are accepted, with 32 public variants
   and 137 saved edits in final full run 47560336137. Check permanent
   publication of #466 squash 8174d3ab before integrating #467.
3. Next: qualify Sample Plate source geometry and its native feature pattern;
   drawing parity is a separate capability, not a reason to block qualified
   geometry. Retain the original drawing reference and document the limitation.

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
   Review the stale Wall Hook diagnostic before further work. CornerBracket #350
   closed after verifying all three published variants, 35 saved edits and six tip views.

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
