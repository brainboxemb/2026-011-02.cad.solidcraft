# Repository plan

This file contains unfinished work only. Historical migration evidence is in
[migration-history.md](migration-history.md); model-local verification files
and exact CI/PR records remain the source of acceptance evidence.

## Now — isolated Forge DEV consumer (#331)

Current accepted exp baseline: Forge DEV Step0100
`a9668ebd386b1858b1803d767fb71b290a026807`, SolidCraft 0.54.1 / runtime
v0.3.11. Benchdog Clamp #470 squash 92f0bae5: full gate 47565259156,
41 variants, 40 parameter contracts, 167 saved edits and 19 STEP contracts.

### Immediate priority — CBPF identity migration

The maintainer renamed the upstream repository to
`brainboxemb/lib.py.cad.cbpf` and selected the Python library name `cbpf`.
First update the source URL, CI/build validation and local bootstrap while
retaining the exact S100 pin. Upstream CBPF #526 / PR #527 owns the package
and namespace change; the current dev and historical S100/S106 revisions
still use `forge-dev` / `forge`. Once the new namespace is accepted, switch
wheel selection, runtime adapter imports, model imports and authoring
documentation together on a separate exp branch; qualify all active models
with unchanged independent contracts. Do not modify production SCPF
sources or historical evidence. Draft Sheet Metal Bracket PR #497 stays
parked until the identity migration is complete.

The original namespace work branch qualified 42 active variants against S107
candidate `563c549804609bbc6938af4a4f8c05769a8692bd` (run 47639008919).
The pin now targets accepted S107 source `bfc300f6c6aced8dbbc8c9f28967f5ee1e4928d0`
(primary qualification 47639554392, archive tag snapshot/step0107). Rerun the
complete catalog at this exact pin before integration. Upstream extended run
47639908233 failed because SimpleMFT was imported from the previous namespace;
keep this distinct from primary acceptance and verify the consumer independently.
Preserve the S100 rollback path. Model-owner `forge/` folders
and the neutral existing CI schema are intentionally unchanged in this
identity-only migration; Python imports and installed distribution change.

### Current delivery order

1. Wooden HUB75 cabinet #471: corrected thickness binding and all 24 native
   edit/restore states pass 47568537585, 23/23 independent STEP bodies and
   four local bore axes per bracket verified at baseline, edits and reopen.
   Run complete catalog gate before merge/publication. Then migrate cabinet
   v2 using common subassemblies and independently retained geometry.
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
