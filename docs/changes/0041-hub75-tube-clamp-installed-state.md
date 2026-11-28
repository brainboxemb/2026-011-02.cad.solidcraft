# 0041 — HUB75 tube-clamp Free / Installed history

Status: Proposed — history qualified; target-profile body feature still required  
Issue: #281

## Proposed model

Free and Installed are two states of the same clamp.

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

The CAD history must be:

~~~text
Free Sketch
-> Free Extrude
-> Installed Sketch
-> Installed feature     [suppressed in Free]
~~~

The Free Sketch is not edited after the Extrude.

The Installed Sketch is new helper/reference geometry authored later in history.
The dependent Installed feature is the actual state-changing operation and is
the suppression/configuration target.

## Installed Sketch geometry

The clamp profile consists of four circular arcs.

For the current defaults:

~~~text
tube_d             = 10.0 mm
clamp_interference = 0.4 mm
clamp_wall         = 2.0 mm

Free inner radius  = 4.8 mm
Free outer radius  = 6.8 mm
Free opening       = 90 deg
~~~

Using the selected neutral-axis approximation:

~~~text
Free neutral radius       = 5.8 mm
Free occupied sweep       = 270 deg

Installed inner radius    = 5.0 mm
Installed outer radius    = 7.0 mm
Installed neutral radius  = 6.0 mm
Installed occupied sweep  = 270 * 5.8 / 6.0 = 261 deg
Installed opening         = 99 deg
~~~

The corresponding profile references are approximately:

~~~text
Free:
  outer endpoints = (4.8083, ±4.8083)
  inner endpoints = (3.3941, ±3.3941)
  lip arc centres = (4.1012, ±4.1012)

Installed:
  outer endpoints = (4.5461, ±5.3228)
  inner endpoints = (3.2472, ±3.8020)
  lip arc centres = (3.8967, ±4.5624)
~~~

The Installed Sketch is drawn directly from the Installed coordinates.

The earlier Forge point-move probe remains useful evidence that these target
coordinates produce the expected Ø10.0 body, but editing the original Free
Sketch is no longer the proposed history.

## Forge / SolidCraft history qualification

Forge #669 now proves the intended later-Sketch history on SolidCraft 0.50:

~~~text
Base Sketch
-> Base Extrude
-> Installed Sketch
-> Installed dependent feature
~~~

The correct suppression target is the dependent Installed feature, not the
helper Sketch.

Suppressing only the source Sketch while leaving its dependent feature active is
an invalid dependency state.

Run 46184409085 proves that:

- Sketch 2 may be authored after the base Extrude;
- a later feature may depend on Sketch 2;
- suppressing that dependent feature restores the base body;
- re-enabling it restores the later body;
- that feature is a normal direct configuration suppression target.

The same contract is now permanent in Forge:

- PR #688 merged to `dev` as
  `a0f012a97ca24c52c0c0fcdfe769446d954db365`;
- exact-head full PR qualification run `46185493594` is green;
- permanent `dev` qualification/build/publication run `46185984795` is
  green;
- the permanent `build.yml` lane is restored to `branch: dev`.

Forge also has library coverage for the same public authoring pattern using:

~~~python
with Sketch(
    name="InstalledSketch",
    on=body,
    parent=Anchor.TOP,
) as installed_sketch:
    ...

with feature("installed", suppressed=True) as installed:
    body = body.<feature_using>(installed_sketch)

body.configure(
    active="Normal",
    columns=(installed,),
    rows={"Normal": (True,)},
)
~~~

No new configuration/state abstraction is required.

## Positioning verification

The second independent verification requested for #669 is also implemented.

One later Shape.transform(...) feature can contain both translation and
rotation. SolidCraft stores both changes in one native solid.move feature.

Suppressing that one feature removes the complete positional change.

This proves that one semantic later state may contain multiple related
positioning changes while remaining one suppressible history feature.

## Configuration presentation

The clamp uses one normal row and one direct feature-suppression checkbox:

~~~text
Configuration     Suppress: Installed
Normal                    [x]
~~~

Meaning:

~~~text
[x]  Installed feature suppressed -> Free
[ ]  Installed feature active     -> Installed
~~~

There is no:

- Free / Installed row pair;
- Configuration Rule;
- drive mechanism;
- Sketch suppression column;
- feature group.

## Remaining geometry feature

The history/configuration problem is solved.

The remaining requirement is now purely geometric:

> Use the later Installed Sketch as the new cross-section of the already
> extruded constant-section clamp, in one normal CAD history feature.

The target cannot be represented by one plain Cut or one plain Join:

- the bore becomes larger, removing material;
- the outer radius also becomes larger, adding material;
- the opening becomes wider.

So the target is neither a subset nor a superset of the Free body.

SolidCraft 0.50 currently exposes no generic feature that replaces/reprofiles
an existing straight extrusion from a later target Sketch in one history item.

The required capability is therefore a generic Sketch-driven profile/body edit,
conceptually:

~~~text
existing constant-section body
+ later target Sketch
-> same body with target cross-section
~~~

Its required behavior is:

- target one existing body created by a straight Extrude;
- use one later planar target Sketch normal to the same extrusion direction;
- apply that target profile over the existing extrusion extent;
- retain body identity;
- create exactly one native history feature;
- suppression restores the Free body;
- editing the Installed Sketch recomputes the feature.

This is not flex/FEA and does not infer elastic behavior. Sketch 2 is the
authoritative Installed geometry.

The exact backend/API name is not part of this CAD change. Replace Profile or
reprofile is descriptive vocabulary only.

## Implementation gate

The CAD model can be completed when SolidCraft provides that one generic
Sketch-driven profile feature.

Then the implementation is:

1. keep the current Free Sketch and Free Extrude;
2. add a new Installed Sketch using the qualified Ø10.0 coordinates;
3. apply the Installed Sketch through the generic profile-change feature;
4. name that dependent feature installed;
5. keep it suppressed by default;
6. configure only that feature through Suppress: Installed;
7. keep Free as the standalone/STL state;
8. use the same mechanism for female and male variants.

Do not substitute:

- an oversized bore cut;
- body scaling;
- parameter-driven clamp_bore;
- two independent clamp bodies;
- a flex/deformation solver;
- hidden multiple history operations;
- rules or drive-based state.

## Approval gate

Approval of this record means approval of:

- the Free and Installed target geometry above;
- a second Installed Sketch after the Free Extrude;
- one dependent suppressible Installed feature;
- direct feature suppression in one ordinary configuration row;
- the generic target-profile body-edit requirement described above.

It does not approve a geometric workaround in place of that feature.
