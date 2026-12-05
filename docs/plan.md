# Repository plan

This file contains unfinished work only. Historical migration evidence is in
[migration-history.md](migration-history.md); model-local verification files
and exact CI/PR records remain the source of acceptance evidence.

## Now — isolated Forge DEV consumer (#331)

Current accepted exp baseline: Forge DEV Step0100
`a9668ebd386b1858b1803d767fb71b290a026807`, SolidCraft 0.54.1 / runtime
v0.3.11. Wooden HUB75 cabinet #471 squash 013517b3:
full gate 47569237916, permanent build 47572709441 and exact-source exp
Pages verified. 42 variants, 41 parameter contracts, 191 saved edits and
20 STEP contracts.

### Current delivery order

1. Wooden HUB75 cabinet V2 #472: 14 root dimensions / 28 saved edits,
   original STEP 25/26 pairs pass; sole historical rear-board defect is
   independently reconstructed and corrected reference 26/26 accepted
   in focused run 47575064430. Original bytes and failed historical status
   retained. Full catalog candidate and review of explicit reference
   correction policy required before merge/publication.
2. Continue remaining catalog owners by actual source dependency, not by
   adding placeholder geometry.
   MFT assembly requires native MountingRailM8 sheet metal (Forge #413).
   Hinge needs native revolute joint parity (#412); do not substitute a
   static pose as a qualified joint. Plastic enclosure needs associative
   native Lip/SnapFit/Boss/Rest positions for width/length/wall edits
   (existing #210 placement scope); the current S100 plastic feature API
   documents literal support positions. Verify actual consumer before
   requesting a further upstream change.
3. Remaining HUB75 design decisions: #408 Small Center and #411 Small/
   Large Edge/Corner tangent-domain corrections need explicit changed
   geometry/fit approval before new STEP reference or tolerance. Keep
   Installed/elastic preload and Small/Large tube configurations parked.
   Reuse existing #17 for mechanically sourced rear/electrical integration.
4. Native drawing generation parity for SamplePlate and Wall Hook remains
   a separate capability; retained production drawing references are not
   newly generated drawings.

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
