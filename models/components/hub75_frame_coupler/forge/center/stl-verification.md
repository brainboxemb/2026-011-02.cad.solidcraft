# HUB75 Coupler STL tessellation qualification (#416)

The B-rep and STEP geometry are not changed by this export choice. The STL
export uses an explicit 0.04 mm chord tolerance in each of the three active
Coupler owners' ci.yml. This is build intent, not model geometry or presentation.
The generic shorthand remains adapter-owned default; quality and chord_mm
are mutually exclusive. The SolidCraft 0.54.1 native API maps chord_mm to
file.export's chord; the legacy CLI mapping uses --chord (0.001..1000 mm).
Template contract follow-up: brainboxemb/template.cad.model-project#152.

## Controlled evidence

All tests use reopened saved geometry at each preset. Actual binary STL
header counts, triangle edges welded on a 1e-5 mm coordinate grid,
connectedness, signed volume/bounds, and bidirectional sampled native
mesh/B-rep surface comparison. No skipped bodies; all meshes one component
with zero reported boundary/nonmanifold/winding/degenerate defects.

- Run 47386985861: 55 exports, five existing variants. Default equals
  standard. Chord 0.05 mm reduces 15-row total from 15.03 MB to 7.21 MB
  (sampled max 0.049930 mm). Chord 0.10 mm exceeds the 0.05 mm mesh target.
- Run 47387859388: 72 exports, all eight variants including patterned
  Edge/Corner. Sample spacing 0.25 mm, max_points 2 million. Default
  25.027 MB, max surface 0.028183 mm; 0.03 mm chord 17.955 MB, max
  0.029931 mm; 0.04 mm chord 13.789 MB, max 0.039449 mm, max absolute
  volume error 0.050751%. Select 0.04 mm for margin and 44.9% size reduction.
- Native exporter emitted angle/chord warnings at all resolutions
  (154 at default vs 121 at 0.04 mm across 24 rows). Full responses and
  STL files are in the audit artifacts. No claim of certified global
  surface bound or warning-free meshing. Physical print not performed.

Medium binary sizes (bytes):

| Model | Default | 0.04 mm |
|---|---:|---:|
| Center | 1528684 | 975484 |
| Center Plain | 981884 | 650884 |
| Edge Plain | 1009284 | 498984 |
| Edge Patterned | 1447484 | 717584 |
| Corner Left Plain | 645984 | 341784 |
| Corner Right Plain | 647184 | 341484 |
| Corner Left Patterned | 935584 | 482684 |
| Corner Right Patterned | 936184 | 481784 |

[First audit](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47386985861)
and [denser audit](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47387859388).
The radius-design drafts #410/#412 change actual geometry and must be
requalified independently if accepted. No change to STEP tolerance,
CAD dimensions, global quality defaults, main or dev.
