# Test-only rear reference pattern

Qualify the final reference features independently on the already green cross
of #382. Source: uploaded original hub75-screen-2panel-couplers-clamp(2).json,
features 145–146,153–155. No source geometry displaced outside the body to
fake suppression; use native symbolic count formulas. Native rectangular
pattern for straight bore and separate tapered Cone. A genuine size-dependent
pattern must grow/shrink in saved native edits, including return to Medium.
No revolutions, no hardcoded size-specific coordinates, no new configuration API.

Independent expected removal: cross area 2*6*0.8-0.8², each tick is 0.8*length,
0.4 depth; holes have cylindrical volume and a frustum with radii 1.5 and 1,
minimum 0.7 mm residual floor. Original nominal cross volumes from #382.
No volume tolerance relaxations. Test only, no integration before full model.

[
  {
    "size": 80,
    "base": 3,
    "marksVolume": 26.240000000000006,
    "holes": 16,
    "holeVolume": 209.43951023931956,
    "volume": 11888.769845531013
  },
  {
    "size": 60,
    "base": 2,
    "marksVolume": 18.304000000000006,
    "holes": 8,
    "holeVolume": 65.13568768442838,
    "volume": 5016.006549495794
  },
  {
    "size": 100,
    "base": 4,
    "marksVolume": 34.17600000000001,
    "holes": 24,
    "holeVolume": 314.1592653589793,
    "volume": 22936.63720900147
  },
  {
    "size": 80,
    "base": 3,
    "marksVolume": 26.240000000000006,
    "holes": 16,
    "holeVolume": 209.43951023931956,
    "volume": 11888.769845531013
  }
]

Run 47225085093: SolidCraft rejected pattern of a Combine feature (cone cutter).
Replace the separate bore and cone with one exact radial section containing
the actual tapered bottom, one native Revolve Cut and one pattern per arm.
This is a genuine tapered hole, not a revolve for two plain locator cylinders.
Same independent material-removal expectations. No source geometry changes.
