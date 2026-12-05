# Benchdog Clamp — native WIP assembly probe

S100 consumer migration of the existing six visible bodies in the production WIP state, not a redesign or functional joint qualification. Preserve five definitions, two linked arm occurrences and the symbolic final Z translation of feature 83. The original source and production STEP are retained.

This first focused run only establishes whether the public assembly API and associative placements accept the real consumer. Publication remains disabled. Independent body geometry, occurrence transforms, linked edit/restore behaviour and multi-body reference comparison remain mandatory before activation. Do not silently freeze placement or replace the named rail fillets.

## Independent default and edit oracle

The second focused run (47564139693) constructs six closed bodies after moving the linked copy ahead of editable placement. Independently reconstructed original WIP geometry with CadQuery 2.8 / OCCT gives matching volumes and world bounds for all six bodies. Independent intersections are zero. The contract checks five native definitions, six occurrences, linked arm identity, exact world poses and zero interference. Four paired edits/restores cover a compensated common Z datum (body geometry stays fixed but occurrence frames change), linked pin/arm geometry, dog translation and rail length. Values are from the independent OCCT reconstruction, not from the candidate measurements. The original production STEP is retained but automated multi-body STEP comparison is not yet implemented. Full acceptance remains pending.

Run 47564307112 passed default and reopened assembly verification and reached the rail_top_mm=7 edit; independent body and occurrence-frame checks passed before the strict native telemetry assertion (recomputed=0, restored=0). This is the existing upstream #494 symptom. Use the existing explicit per-edit exception only for this compensated datum change and its restore; it still requires measured physical occurrence-frame change, matching independent geometry, stable occurrence identities and saved/reopened checks. All other edits retain strict counters. Reconcile accepted FlexBenchDog before further qualification.

Focused run 47564514787 passed all eight edit/restore states and independent
reopening, including the two tracked zero-counter datum changes. Native
10.10 s. All physical occurrence frames, identities and body geometry pass.

The retained production STEP contains five definitions and six physical
placements. Extend the existing generic STEP verification with explicit
body_count, unique world-bound/volume pairing, and one strict surface
comparison per physical solid. Do not compare a fused assembly, reorder by
name, or relax tolerances. The default single-body path remains intact.

Focused run 47565071479 passed the generic multi-body STEP contract:
six paired world-space solids, identical native surface comparisons,
maximum deviation 3.881e-13 mm; maximum absolute volume difference
7.276e-12 mm³. All eight edits/restores and reopened assembly checks
remain green; focused native 11.93 s. The independent CadQuery reconstruction
is reproducible from `reference/independent_oracle.py` (optional CadQuery,
not a dependency of Forge or CI). Activate the original WIP model only after
the full catalog gate; preserve the source camera metadata.
