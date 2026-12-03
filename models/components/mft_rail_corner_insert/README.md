# MFT Rail Corner Insert

Separate printable outside-corner insert from the supplied native
`hoek_assembly` model.

The native SolidCraft document creates this as a distinct body named
`PETG-hoekinzetstuk`. The repository promotes it to a separate component
because it is a physically independent, replaceable print part.

## Native geometry

The base body is taken directly from the source:

- exact R18 outer quarter arc;
- inner diagonal relief with the source rounded notch;
- Forge DEV component-local Z range: 0 to 26.6 mm;
- two 17.5 mm clip lips are centered vertically on the body (4.55 mm
  above the base at default dimensions);
- each clip lip has a 1 mm diagonal lead-in;
- the two 12 mm C-profile lugs are centered on the same body height
  (7.3 mm above the base at default dimensions).

The legacy scpf model remains in the historical assembly frame. A future
Forge DEV assembly must place the local-origin insert at Z=-26.8 mm in that
frame; do not apply this placement to the independently authored component.

The complete `hoek_assembly.sc` and `hoek_assembly.json` are retained by
the owning subassembly under
`models/subassemblies/mft_rail_corner_assembly/reference/`.
