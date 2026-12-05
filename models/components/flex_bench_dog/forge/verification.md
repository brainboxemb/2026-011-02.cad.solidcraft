# FlexBenchDog — S100 first native candidate

The production source and camera metadata remain authoritative. The existing
main STEP blob `cc7f2b938d999d4d460faeb823d158f07a5512b9` is retained
byte-for-byte as an independent geometric reference, not generated from the
candidate.

Preserve the worktop datum Z=0, 20 mm insertion and working heights,
native joined cone, three chamfers, two intersecting flex slots, four
material-side fillets and nine independently recessed logo strips. Five
editable dimensions retain the original nominal values and use the mm suffix.
No physical material or fit claim is added.

This is a focused execution probe only: `process: false` remains. Before
activation, require independent STEP comparison, closed-body measurements
and saved edit/reopen/restoration checks for the five input dimensions,
including slot edge persistence. Derive volume from the retained production
reference, not the candidate. Keep physical elastic preload/print behavior
outside geometric parity. No new upstream issue or private API workaround.

## First probe and independent edit oracle

Run 47562930385 failed during native execution: the composite TOP selector
requires one exact top face. Restore the original public point selection for
that circular chamfer; no geometry substitution. The initial cross fillet
uses the original four coordinate picks. Parameter persistence remains to be
proven, especially the slot width and head diameter edits.

The expected default and ten single-edit/restoration states are derived
independently from the production source using CadQuery 2.8.0 / OCCT, not
from the Forge candidate. The source reconstruction gives one valid closed
solid, bounds ±11 mm in X/Y and ±20 mm in Z, and default volume
11711.202666879943 mm³. Reference STEP comparison is a separate strict
requirement (0.05 mm / 0.05 mm³). If this source-derived oracle disagrees
with the original STEP, investigate the source chamfer/fillet semantics;
do not relax the tolerance. The candidate remains process-disabled.

Focused run 47563235919 passed on 9d4032f4: all five native inputs,
ten edit/restore states, two cylinders, native cone, three chamfers,
one fillet and eleven extrusions. Native volume 11711.202666878050 mm³;
independent production STEP volume 11711.202666878047 mm³. Local
CadQuery source oracle differs by less than 0.000000002 mm³. Native
9.27 s; host 28.05 s. The exact source STEP comparison passed without
a relaxed tolerance. Enable only in the candidate and run the complete
active catalog after reconciling the Wall Hook integration. Preserve STL
and underside camera requirements. Name the initial body FlexBenchDog
rather than the generic primitive name Cylinder; no geometry change.

The independent source reconstruction is reproducible with optional
CadQuery 2.8.0 via `python reference/independent_oracle.py` from the model
owner directory. It is not imported by the Forge model or required by CI.
