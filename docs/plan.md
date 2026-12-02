# Repository plan

This file contains unfinished work only.

## Now

### #331 — Forge DEV catalog migration (exp only)

Pin Step0045 at 24400e45779f6b80c97305fc0114663a315a0bc2
with SolidCraft 0.53.0 / runtime v0.3.10. Start with Simple Box.
Park every model owner with process: false until qualified; retain sources and metadata.
Simple Box qualified independently on S45 in consumer CI run 46930503803:
one closed body, bounds (-20,-15,0) to (20,15,10), volume 12000 mm³,
SC/STEP/STL/PNG artifacts. Enable Simple Box; migrate CSG Cube next.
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
