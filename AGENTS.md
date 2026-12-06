# Agent guidance

## Purpose

This repository owns the migrated SolidCraft CAD model catalog.

It uses the accepted architecture from
`brainboxemb/template.cad.model-project`. Do not reintroduce CI, build or Pages
patterns from the historical repository when the template already owns that
behavior.

Models and Python capabilities use the same ownership pattern: each item has
its own directory, configuration and tests/verification.

## Start work

Before changing anything:

1. read `docs/plan.md`;
2. create/switch to a short-lived branch from `dev` for production work,
   or from `exp` for the isolated Forge DEV migration;
3. update root `build.yml.branch` to the exact branch name;
4. select only the modules/models this branch changes;
5. select only the required tasks;
6. keep generated output below `build/`.

## Branch model

Permanent production source branches are `main` and `dev`. The isolated `exp`
branch qualifies Forge DEV (#331); issue branches targeting exp never merge
into production. All unqualified model owners stay process-disabled.

Required integration:

- short-lived branch -> `dev`: squash;
- Forge DEV migration branch -> `exp`: squash; never integrate into production;
- `dev` -> `main`: merge commit when promoting accepted development;
- `main` -> `dev`: merge commit only when `main` contains actual content
  that is not already present on `dev`, for example a stable-branch hotfix.

### Mandatory merge execution rule

This repository deliberately does **not** let an agent choose the merge method.

For every source-branch integration above, an agent MUST post `/merge` on the
pull request and let `.github/workflows/merge-policy.yml` perform the merge.

An agent MUST NOT:

- call GitHub's direct merge API;
- enable or use auto-merge;
- use a UI merge as a fallback;
- manually choose squash, merge or rebase.

If `/merge` fails, stop the integration and repair the merge-policy path.
Never bypass the policy. This rule exists specifically to prevent an agent from
selecting the wrong merge method.

Do not create a `main` -> `dev` PR merely to copy the promotion merge
commit back into `dev`.

Temporary branches use only configured prefixes from root `ci.yml`.

After a successful same-repository short-lived PR is merged into `dev`, its
source branch is removed by `modules/branch-cleanup`.

`main` and `dev` are never cleanup candidates.

The generated `build` branch is not a source branch. It stores generated
technical output for the permanent source scopes and is never a cleanup
candidate.

The generated `gh-pages` branch is also not a source branch. Pages are built
from `main + build/main` and `dev + build/dev`, assembled as one tree, and
published there after successful build publication.

## Migration discipline

The historical repository
`brainboxemb/2026-011-02.cad.solidcraft` is the source for model geometry and
open design work while migration is incomplete.

Migration widens only through the staged sequence recorded in #1:

1. one real model;
2. five real models;
3. ten real models;
4. remaining catalog.

Use directory groups for ordering:

- basic: priority 10;
- components: priority 20;
- subassemblies: priority 30;
- assemblies: priority 40.

Priority is ordering only. Do not encode dependencies through priority.

Do not copy the historical CAD-specific `model.yml` schema. Presentation stays
in canonical `model.yml`; source/build identity stays in model-local `ci.yml`.
Add verification, SCPC or dependencies only through an explicit supported
contract rather than repository-local exceptions.

## CI selection modes

CI has three modes.

### Work branch / PR

If `build.yml.branch` matches the actual branch, use its explicit
module/model/task selection.

If it does not match, ignore `build.yml` and run full. A stale build file is
not a CI failure.

### process-disabled model owners

A model-local `ci.yml` may set `process: false` to park that physical owner.

The owner remains discoverable and dependency-validated. A matching work-branch
`build.yml` may explicitly select it for focused work. Normal/full/incremental
automatic selection on permanent lanes excludes it, and dependent expansion
must not automatically re-add it.

### model-local qualification cases

A model owner may declare `qualifications` alongside `source` or `variants`.
Each case uses the ordinary `{id, source}` contract (optionally `snapshot`),
with a globally unique internal ID and an independent model-local expectation.
The normal selected-owner build executes these cases and records their native
evidence; they are not public product variants and never enter a generated
build scope or Pages catalog. Keep public IDs under `variants` only. A parked
owner remains parked for automatic selection, including its qualification cases.

### Experimental verification split (#394)

On Forge DEV exp, ordinary CI builds and verifies the native baseline. A work
branch can explicitly use `verification: focused` for model-owned Python
checks, or `verification: full` in matching `build.yml` for
focused model qualification (required for activation and new native capability).
On an exp-targeted work branch, explicit focused/full model selections are
exact: choose additional consumers when the change affects their design.
Ordinary baseline selection and permanent integration still expand downstream
dependencies; rolling test publication keeps its existing impact expansion.
This avoids requiring every downstream owner to have a focused sidecar or
repeating full assembly qualification when editing one component's tests.
A separate full catalog qualification run includes available model-owned
Python tests alongside legacy full contracts and is dispatched after exp promotion;
it does not publish artifacts or advance the incremental build baseline.
Keep its exact source SHA and toolchain evidence distinct from build success.
Qualification runs use the requested immutable exp commit, even if exp advances
before dispatch. Different source SHAs do not cancel each other. Do not wait
for an unrelated full qualification before continuing a work branch. Inspect
its actual outcome and retain independent reference evidence; never infer
qualification from Pages or baseline success. Production dev/main policy stays
unchanged until separately promoted.

### dev

Ignore `build.yml`.

Use the last successful dev **push/workflow_dispatch** CI SHA as baseline and
the current dev SHA as target. Build/test the changed items in that Git range,
plus item-declared impact.

A cancelled dev run never advances the successful baseline. If two squash
merges arrive quickly, the newer run therefore includes changes not completed
by the cancelled run.

If no safe successful baseline exists, run full.

### main

Ignore `build.yml` and run full.

## Build output

Successful permanent-branch model builds publish to the generated branch
configured by `ci.yml.generated.build_branch`.

The generated branch contains complete build scopes:

```text
dev/
  build-plan.json
  models/
main/
  build-plan.json
  models/
```

PR/work-branch output is verification-only and is never published. Incremental
`dev` publication replaces only rebuilt model directories and preserves other
active model output. `main` is full and replaces its complete scope.

## Pages

Hugo/Hextra presentation lives below `site/`.

The page data boundary is explicit:

- `model.yml`: presentation metadata;
- `ci.yml`: build/source identity and variants;
- generated `build/main`: accepted model artifacts;
- optional model-local `page.md`: additional background prose;
- optional model metadata `extra_views`: additional reference/build views;
- optional model metadata `source_files`: model-relative Python sources displayed after the selected entry point.

Shared layouts must not branch on model names. Model-specific content belongs in
model-owned metadata/resources. Pages never runs Forge or SolidCraft.

Pages runs separately from CAD CI. After successful permanent build
publication, CI dispatches `pages.yml` and finishes without waiting. That
workflow rebuilds both the stable root and `/dev/`, then publishes the
complete tree to `ci.yml.generated.pages_branch` (`gh-pages`).

## Item impact

Impact is declared by the item that owns it, not by a central model catalog.

- `modules/ci`: `impact: full`;
- `modules/build`: `impact: models`;
- other modules default to self;
- models default to self.

An item may add extra watched paths, for example its thin workflow YAML.

## Python modules

Every Python capability is a standalone item:

```text
modules/<id>/
  ci.yml
  pyproject.toml
  src/
  tests/
```

Tests for a capability live under that module. Root-level Python tests are not
allowed.

## Models

Every CAD model is a standalone item below `models/`.

Do not create a central model catalog in Python.

For the isolated exp migration, the existing dev model-owner directory structure
is authoritative. Move Forge sources and independent verification into the
corresponding existing family; do not introduce separate owners for partially
qualified variants or for a different modeling backend. Keep the existing
family variant IDs and use optional modeling features/configurations for
non-default states. Retain unqualified sources and diagnostic evidence without
publishing them as extra products. Do not alter the generated directory contract
to compensate for temporary migration fragmentation.

## Workflows

Workflow YAML stays thin and bootstraps only its owning module.

Normal CI verify/build jobs use ref-scoped concurrency with cancellation so a
newer run supersedes an older build. The exp qualification scheduler is not in
that concurrency group; full qualification is isolated by exact source SHA.

## External ownership

Forge compiler/API behavior remains owned by
`lib.py.solidcraft.forge`.

Normal repository CI/build/merge/cleanup behavior is inherited from the
accepted template architecture and remains local to this repository.

## CBPF consumer pin (exp only)

The upstream repository is `brainboxemb/lib.py.cad.cbpf` (renamed from
Forge DEV on 2026-12-06). The repository name does not determine the Python
package at an immutable revision. From S83 the historical upstream has one active root package (`src/forge`,
`pyproject.toml`, distribution `forge-dev`). Install from the exact accepted
commit in `dependencies.forge.version`, without a subdirectory. The
`snapshot: stepXXXX` field identifies the milestone in build evidence and
selects the native DEV adapter; it is not a filesystem path. Historical
standalone snapshots are archived upstream on `archive/steps` and tagged
`snapshot/stepXXXX`; resolve an exact commit before pinning. Never use a
moving branch as a consumer pin. Requalify all active exp owners when changing
this pin. Production release installation from `cadlib/` is unchanged.
The S107 consumer uses distribution and public namespace `cbpf`.
Promotion requires an accepted upstream CBPF namespace revision (#526/#527)
and full catalog qualification at the exact pin. Previous consumer commits retain their
original package and immutable upstream pins. Do not add a package alias,
change an old snapshot, or mix the identity migration with geometry.

## Forge model authoring boundary (exp)

Normal model sources, including imported model helpers, use only documented
public CBPF APIs. Do not import cbpf.frontend, cbpf.ir, cbpf.backend, or
other internal implementation modules, even for typing or temporary fixes.
A missing public capability is an upstream issue, not permission to bypass
it. Keep the affected model or variant unqualified or defer it; never merge
an internal API workaround just to obtain green CI.
