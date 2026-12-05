# HUB75 single-component representation (CAD #462)

Maintainer-approved: one component class, ordinary Python RenderDetail enum
(as in CornerBracket.CornerType), thin Basic/Detailed creation wrappers, no
artificial material model. Uses existing accepted Forge S99 without any
upstream API changes. Both representations share a local XY/Z datum. Basic
wrapper retains the historical upright fixed cabinet-facing artifact datum.
No changes to canonical IDs or existing snapshot cameras.

The expected geometry and six edit/restore states are copied from the accepted
independent #460 source-derived oracle. All numerical tolerances, geometry,
parameter edits, colors and interference checks remain. Ownership is now one
physical component with eight directly owned bodies for Detailed, one for Basic,
without child components. Artificial density/mass checks are removed on explicit
maintainer direction. Retain the independent source replay under detailed/forge/.

Exact accepted S99 focused CI 47556795246 at 385ddb925 passed both variants,
120 build tests and 28 Pages tests. Basic retains zero native user parameters;
Detailed retains eleven and all six saved edits/reopens. The native component
tree has exactly one physical panel component and no children in either
representation. No unchecked bodies or unexpected interferences.
All six edits report nonzero recomputation/restoration counters, including the
two former #494 exceptions. Remove those two allowances from this model's
contract; require the ordinary strict counter gate for every edit again.
This does not prove upstream #494 is resolved in other models.
Native wall 26.88 s; host pipeline 45.64 s.

Final full active catalog qualification required before governed squash into exp.
PR #461 must be reconciled with the new panel ownership, not the old hierarchy.
