# Repository plan

This file contains unfinished work only.

## Now

### #331 — Forge DEV catalog migration (exp only)

Step0060 candidate at 26f8e3c144872c92e1144ca3ce02035609798ec3
with SolidCraft 0.54.1 / runtime v0.3.11. Upstream PR #248 and dev run
47077415025 passed. Consumer run 47079639411 passed all five active models,
110 module tests, 20 saved-design edits, six byte-identical PNGs and two
persistent native processes with zero snapshot CLI starts.
Park every model owner with process: false until qualified; retain sources and metadata.
Simple Box qualified independently on S45 in consumer CI run 46930503803:
one closed body, bounds (-20,-15,0) to (20,15,10), volume 12000 mm³,
SC/STEP/STL/PNG artifacts. Simple Box enabled. Requalify it on S46 alongside
CSG Cube, whose original sphere radius and bore diameters are preserved.
Both models qualified independently on S46 in CI run 46953393497.
CSG Cube: one closed body, 50 × 50 × 50 mm bounds, measured volume
36621.83545183249 mm³; independent expected 36621.8354519 mm³.
Enable CSG Cube; Plate is next. Maintainer-approved authoring uses ordinary derived radius variables and
explicit mm suffixes. Exactly one native parameter (`size_mm`); derived
radius variables inline symbolic formulas, not native named parameters.
Require native table and save/reopen edit regression in addition to geometry.
S49 accepted in run 46962851232 and integrated into exp. Native user parameter
and save/reopen edit checks passed. #333 Plate candidate uses a native fillet,
face-relative through hole and 2x2 rectangular feature pattern.
S49 failed at composite face reference (#228). S52 closes #228/#229.
S52 independent CI 46980091851 passed all three models and 99 module tests.
Plate: one closed body, volume 57955.04440784614 mm³, exactly seven mm user
parameters, one native box/fillet/hole/rectangular pattern each. Reopened
thickness and both spacing edits passed with symmetric bore centers.
Enable Plate; Bracket is next (#335). S56 upstream permanent run 47054287284
passed. Requalify all three accepted owners and Bracket on the pinned candidate.
Use Path2D, Edges.between, and two native through_all holes with inferred
absolute entry direction and symmetric symbolic positions. Keep Bracket parked
until independent catalog CI passes. S56 catalog CI 47055814823 was green.
S58 upstream dev CI 47066036902 passed; use the direct applied Hole and
cut-tool pattern API (#242). Requalify Plate and Bracket and qualify Vent
Plate with one sketch rectangle, through-all cut, and native solid feature
pattern. S58 catalog CI 47067665303 passed all five models, including Vent Plate's
12 user parameters, nine reopen edits and native command counts. Expanded native wall-position gate passed in 47068561456, including all
nine edits. PR #336 integrated into exp as 5897a91d; Bracket and Vent Plate are enabled.
Bolted Flange (#343 / draft #344) remains parked pending independent consumer
qualification. Forge DEV Step0062 at 0b957540b305c4ccd0b278bf9af8e20b4372ca3c is the
candidate for #249: upstream PR #254 merged and permanent run 47087013451
passed; unchanged flange source and native edits qualified upstream. Requalify
all five enabled owners and Bolted Flange with the same runtime v0.3.11.
Keep approved source and verification contract unchanged. Prepare Wall Hook independently. PR #345 readability changes passed
and are integrated into exp. Wall Hook must preserve original geometry;
qualify advanced features separately and retain drawing/appearance requirements.
Explicitly select parked owners in build.yml for qualification; enable only
after native artifact and geometry parity checks. Order: CSG Cube, Plate,
Bracket, Vent Plate, Bolted Flange, Wall Hook, remaining basic models,
components, subassemblies and assemblies. Keep main/dev unchanged.
Open upstream API gaps rather than locally approximating geometry.

### #250 — adopt Forge v0.26 / SolidCraft 0.50 configuration baseline

Adopt released Forge v0.26.0 and immutable runtime v0.3.8 / SolidCraft 0.50.0.
Keep HUB75 tube-clamp Free/Installed on direct Parameter configuration and
migrate the real frame-coupler panel-pin history cut to scoped
`feature(..., suppressed=True)` authoring.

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
- Forge v0.26.0 / SolidCraft 0.50.0 / runtime v0.3.8 baseline after #250;
- generated `build` branch with `dev/` and `main/` scopes;
- Basic / Components / Sub Assemblies / Assemblies taxonomy;
- metadata-driven Display / MFT grouping.
