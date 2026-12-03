# Wall Hook migration candidate

Preserve the accepted production geometry and manufacturing requirements.
This first probe is a flat, sixteen-parameter model on Step0060. Its source is
not yet approved or qualified. The original scpf/model.py, reference images
and metadata are retained.

The sharp outer polygon is extruded symmetrically and its nine Y-parallel
sweep edges filleted natively. The sharp triangular window is subtracted
directly and its three internal sweep edges filleted separately, matching
production's feature order. DEV named edge selection currently traces the
material extrusion rather than cut-generated edges, so the three initial
native pick points use num() only for edge selection. The underlying sketch
and extrusion retain symbolic parameters; saved-design edge persistence
requires proof. No replacement with hand-authored rounded sketch geometry.
The rear and front countersinks retain explicit opposing directions and a
finite 6 mm depth: the already open bore center is not a planar face interior,
and through-all would not express the rear-spine-only intent.

Reference: published main model.sc blob 72d9961eef9990259af7875d5e43245dcfa8051c,
STEP blob 21eb544aef8ff4e80de28eb5db09ba4c9ea92eed and STL blob
9755f5605b26c079b9344dca71c1d6bd207279e3. Independently measured from all
32,946 triangles of the existing STL: approximate volume 10143.69471677 mm³,
bounds (0,-7.5,0)..(32,7.5,57). This mesh volume is diagnostic only, not a
BRep tolerance or acceptance baseline. Exact independent native reference
and saved-parameter/topology checks remain required.

The initial probe is geometry only. Public yellow appearance (#FFD21A) and
native A4 drawing are not available in S60. Keep process:false; do not treat
a green artifact-only probe as full qualification. Preserve original STL
and extra camera requirements.
