# 0041 — HUB75 tube-clamp Free / Installed history

Status: Proposed — blocked by SolidCraft sketch-edit history  
Issue: #281

## Change being proposed

The clamp has two physical states of the same manufactured part:

~~~text
Free
  printed / uninstalled clamp
  bore Ø9.6 mm
  wall 2.0 mm
  opening 90 deg

Installed
  same clamp fitted around Ø10.0 mm tube
  wall remains 2.0 mm
  opening approximately 99 deg
~~~

Installed must not be produced by cutting the bore larger, scaling the whole
body, or rebuilding an unrelated second clamp.

The intended CAD history remains:

~~~text
Free clamp
    |
    +-- Installed geometry adjustment    [suppressed in Free]
~~~

That last step should move the existing clamp geometry to its Installed
position and be the only state-changing history step.

## Installed geometry

The existing ring is a connected profile made from four circular arcs.

For the current defaults:

~~~text
tube_d             = 10.0 mm
clamp_interference = 0.4 mm
clamp_wall         = 2.0 mm

Free inner radius  = 4.8 mm
Free outer radius  = 6.8 mm
Free opening       = 90 deg
~~~

Using the neutral-axis approximation:

~~~text
Free neutral radius       = 5.8 mm
Free occupied sweep       = 270 deg

Installed inner radius    = 5.0 mm
Installed outer radius    = 7.0 mm
Installed neutral radius  = 6.0 mm
Installed occupied sweep  = 270 * 5.8 / 6.0 = 261 deg
Installed opening         = 99 deg
~~~

The Free profile uses approximately:

~~~text
outer endpoints    = (4.8083, ±4.8083)
inner endpoints    = (3.3941, ±3.3941)
lip arc centres    = (4.1012, ±4.1012)
~~~

Installed uses approximately:

~~~text
outer endpoints    = (4.5461, ±5.3228)
inner endpoints    = (3.2472, ±3.8020)
lip arc centres    = (3.8967, ±4.5624)
~~~

So the geometry change is exactly six point movements in the existing
four-arc profile.

## Forge verification completed

Forge issue #669 now contains two separate verified cases.

### 1. Clamp profile geometry

Forge now exposes Sketch.move_points(...).

The HUB75-style qualification performs:

~~~text
draw Ø9.6 four-arc profile
-> finish Sketch
-> Extrude
-> reopen the same Sketch
-> move all six defining points / arc centres in one operation
-> finish Sketch
-> dependent Extrude rebuilds
~~~

A second profile is drawn independently at the Ø10.0 target coordinates.
SolidCraft compares the rebuilt first body against that independent target.
They match within the probe tolerance.

This proves that:

- the six-point geometry change is valid;
- the dependent Extrude rebuilds from that edit;
- Forge can author it without exposing SolidCraft curve ids.

Forge evidence:

- PR #677 introduced the point-edit and compound-transform authoring;
- PR #680 corrected the lowering so the point edit occurs after the dependent
  Extrude, exactly as qualified;
- permanent Forge dev head after #680:
  d83d9fcc3489a0a7b4b33afdca8cd1010a8633b4;
- permanent Forge run 46177936502 is green.

### 2. Suppressible multi-operation position step

Forge now exposes Shape.transform(...) as one real history feature.

One transform may contain both translation and rotation:

~~~python
with feature("installed_position", suppressed=True) as installed_position:
    body = body.transform(
        translate=(30, 20, 5),
        axis=Axis.Z,
        angle=30,
    )
~~~

SolidCraft stores that as one native solid.move history feature.

Suppressing that feature suppresses the complete translation + rotation
together.

This proves the generic state-history rule:

~~~text
base state
-> one later CAD step containing the complete state change
-> suppress that one later step
~~~

## Critical result: the clamp edit is not yet suppressible

The clamp geometry edit and the suppressible transform are deliberately two
different verification cases.

SolidCraft 0.50 stores only:

~~~text
Sketch
Extrude
~~~

both before and after the post-Extrude point edit.

The point coordinates inside the original Sketch change and the Extrude
rebuilds, but no third timeline feature is created for that edit.

Therefore this works:

~~~text
Sketch -> Extrude -> edit Sketch points
                       |
                       +-- geometry rebuild works
~~~

but this does not yet exist:

~~~text
Sketch -> Extrude -> Installed point edit
                       |
                       +-- separate suppressible timeline feature
~~~

Forge cannot truthfully make that point edit the Installed suppression target,
because SolidCraft has no separate history feature to suppress.

That is the remaining blocker for this CAD change.

## Configuration behavior

No new configuration abstraction is required.

Once Installed exists as one real history feature, the configuration is one
ordinary row with one direct suppression column:

~~~text
Configuration     Suppress: Installed
Normal                    [x]
~~~

Meaning:

~~~text
[x]  Installed feature suppressed  -> Free
[ ]  Installed feature active      -> Installed
~~~

There is:

- no Free / Installed row pair;
- no Configuration Rule;
- no drive_suppression;
- no synthetic state parameter.

## What is still required

The geometry algorithm no longer needs design work: the six point moves are
qualified.

The configuration mechanism no longer needs design work: direct feature
suppression is qualified.

The remaining requirement is specifically:

> SolidCraft must retain the post-Extrude clamp geometry adjustment as one
> later suppressible history feature instead of only rewriting the original
> Sketch.

Forge must not work around this missing history capability with:

- a larger bore cut;
- body scaling;
- parameter-driven clamp_bore;
- two clamp bodies;
- a fake flex / deformation API;
- hidden multiple history operations;
- a rule / drive state mechanism.

## Implementation gate

Do not implement the CAD Free / Installed state yet.

Implementation may start when the backend can produce:

~~~text
Free Sketch
-> Extrude
-> Installed geometry adjustment     [one real history feature]
~~~

and that last feature can be used directly as the existing Forge suppression
target.

At that point the CAD implementation is straightforward:

1. keep the current Free clamp as the manufacturing / STL state;
2. apply the already-qualified six-point Installed target;
3. name the resulting later feature installed;
4. keep it suppressed by default;
5. expose one direct Suppress: Installed checkbox;
6. use the same shared ring mechanism for female and male variants.

## Approval gate

Approval of this record means approval of:

- the Ø9.6 Free geometry;
- the Ø10.0 / 2.0 mm-wall / approximately 99 deg Installed target;
- the six-point profile adjustment as the geometric operation;
- one later suppressible Installed history feature as the state model;
- one direct suppression checkbox as the configuration presentation;
- the current conclusion that SolidCraft 0.50 does not retain the verified
  Sketch edit as that separate history feature.

Approval does not authorize a geometry workaround while that backend history
capability is missing.
