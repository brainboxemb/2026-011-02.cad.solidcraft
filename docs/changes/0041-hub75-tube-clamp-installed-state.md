# 0041 — HUB75 tube-clamp Free / Installed state

Status: Proposed — one-parameter state qualified; Forge #693 pending  
Issue: #281

## Problem

The clamp has two physical states of the same parametric part:

~~~text
Free
  bore Ø9.6 mm
  wall 2.0 mm
  opening 90 deg

Installed
  fitted around Ø10.0 mm tube
  wall 2.0 mm
  opening approximately 99 deg
~~~

The current model changes only `clamp_bore`. That makes the bore larger but
does not preserve the intended wall/opening geometry.

The solution must not introduce a second clamp body, a deformation solver, an
oversized bore cut or Cartesian Free / Installed rows.

## Decision to review

Use one dimensionless state parameter:

~~~text
installed = 0  -> Free
installed = 1  -> Installed
~~~

The existing clamp Sketch and Extrude remain the only geometry history.
All state-dependent geometry is expressed from `installed`.

Conceptually:

~~~text
one parametric Clamp Sketch
-> one Extrude

installed changes:
  bore
  opening
  inner radius
  outer radius
  arc endpoints
  lip arc centres

SolidCraft recomputes the same Sketch + Extrude
~~~

No second Installed Sketch and no reprofile/deformation feature are required.

## Geometry

Current defaults:

~~~text
tube_d             = 10.0 mm
clamp_interference = 0.4 mm
clamp_wall         = 2.0 mm
~~~

State expressions:

~~~text
bore    = 9.6 mm + installed * 0.4 mm
opening = 90 deg  + installed * 9 deg

inner_r = bore / 2
outer_r = inner_r + 2.0 mm
mid_r   = (inner_r + outer_r) / 2
~~~

The four-arc profile derives its points from those values:

~~~text
outer_x = outer_r * cos(opening / 2)
outer_y = outer_r * sin(opening / 2)

inner_x = inner_r * cos(opening / 2)
inner_y = inner_r * sin(opening / 2)

lip_x = mid_r * cos(opening / 2)
lip_y = mid_r * sin(opening / 2)
~~~

This gives the already-reviewed target coordinates.

Free:

~~~text
outer endpoints = (4.8083, ±4.8083)
inner endpoints = (3.3941, ±3.3941)
lip arc centres = (4.1012, ±4.1012)
~~~

Installed:

~~~text
outer endpoints = (4.5461, ±5.3228)
inner endpoints = (3.2472, ±3.8020)
lip arc centres = (3.8967, ±4.5624)
~~~

The wall remains 2.0 mm because `outer_r = inner_r + wall`.

## Forge / SolidCraft qualification

Forge #669 now owns the consumer-faithful native probe
`configuration-installed-parameterized-clamp`.

The probe builds the real four-arc clamp from one `installed` parameter and
also builds independent numeric Free and Installed target bodies.

SolidCraft 0.50 qualification run `46187509022` proves:

1. `installed = 0` evaluates the live Clamp at the Free Ø9.6 / 90° geometry;
2. enabling the Installed drive and reapplying the active row sets
   `installed = 1`;
3. the same Clamp Sketch/Extrude recomputes to the Ø10.0 / 99° geometry;
4. checked outer endpoint, inner endpoint and lip-centre coordinates have
   maximum error `0.0` against the independent Installed target.

This removes the previously assumed need for a second Sketch or a generic
reprofile/deformation feature.

## Configuration presentation

The ordinary row stores the base value:

~~~text
Configuration     installed
Normal            0
~~~

Installed is one independent checkbox:

~~~text
Installed [ ]  -> installed = 0 -> Free
Installed [x]  -> installed = 1 -> Installed
~~~

The proposed Forge authoring is:

~~~python
model.configure(
    active="Normal",
    columns=(installed,),
    rows={
        "Normal": (0,),
    },
    drives={
        "Installed": (installed, 1),
    },
)
~~~

The drive target is the same `installed` Parameter that appears in the row.
When the checkbox is disabled, the active row therefore owns the restored value.

SolidCraft lowers this internally through its native Configuration Rule /
`drive_parameter` capability. CAD model code does not author raw rule objects.

## Forge status

Forge PR #693 implements the bounded public `drives={...}` form and retains
the native clamp probe.

The intended first slice is deliberately small:

- one named independent checkbox;
- one existing Parameter target;
- target Parameter must also be a configuration column;
- one finite number or expression as the driven value;
- disabled by default;
- SolidCraft-qualified lowering;
- unqualified backends fail closed.

The CAD implementation must use a released/accepted Forge version containing
this capability, not depend on an unreleased branch.

## Positioning case

The separate generic positioning requirement remains independent:

~~~text
normal body
-> one later transform containing translation + rotation
-> suppress the whole transform
~~~

Forge `Shape.transform(...)` already qualifies that case as one native
`solid.move` history feature.

That mechanism is not needed for the clamp geometry itself.

## Implementation plan after approval

After this change is approved and the Forge capability is available:

1. add one `installed` parameter with default `0`;
2. derive bore/opening/radii/profile points from that parameter;
3. keep one shared four-arc Sketch and one Extrude;
4. configure `installed = 0` in the normal/base row;
5. add one independent `Installed` drive to value `1`;
6. keep Free as the manufacturing/STL state;
7. use the same shared ring state mechanism for female and male variants;
8. verify both saved states without rerunning Forge Python.

## Non-solutions

Do not use:

- a second clamp body;
- a second Installed Sketch;
- a reprofile/deformation feature;
- a larger cylindrical cutter;
- whole-body scaling;
- Python branching on Installed;
- Free / Installed row pairs;
- feature suppression to emulate a parameter-driven state.

## Approval gate

Approval of this record means approval of:

- one `installed` state parameter with values 0 / 1;
- the Free and Installed geometry expressions above;
- one independent Installed checkbox that drives that Parameter to 1;
- one shared Sketch + Extrude for both states;
- Free as the default manufacturing/STL state;
- the same mechanism for female and male clamp variants.

This record remains Proposed until explicitly approved.
