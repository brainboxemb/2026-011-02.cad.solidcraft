# Independent geometry reference

`production-reference.step` is the unchanged production CAD build's
`build:dev/models/sheet-metal-bracket/model.step` Git blob
`c6323c6ebe53cfcdc5f5af10e0578235ab646326`. It predates the S106 port.
The original supplied SolidCraft JSON and SC are retained in ../reference.
The fixed edge picks, sheet rule and feature sequence are copied from that
source, not reverse-engineered from the new candidate.

This candidate remains process-disabled until native history, independent
STEP parity, saved parameters and the complete consumer pin regression pass.
