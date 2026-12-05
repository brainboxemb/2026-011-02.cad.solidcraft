# Family migration and qualification

The ten public model IDs match dev exactly. Their default native builds use
the plain geometry; reference markings remain optional at creation. The
previous twenty geometry entry points, their exact expectation JSON, pinned
STEP references and source replay utilities are retained under forge/center,
forge/edge and forge/corner. To repeat a non-default patterned qualification,
use the existing model-local ci.yml variant mechanism on a short-lived
verification branch and restore the canonical ten-entry list before merging.
No separate owner, new product, new test schema or build-pipeline exception.

S94 baseline: 47500027682 / 47500632496. Historical model-owner CI and metadata
are recoverable at 6edf4c868b4734bf7c5ab9495f01472d7f4046ce.
The default center entry is the already-qualified plain entry (formerly
center-plain); the patterned entry and its independent STEP comparison remain
in forge/center/model.py and its associated expectation. Other nine default
entries are the previously qualified plain geometry. Native configurations
and optional suppression are not represented as independently published
products while upstream support is outstanding.

Reference files and expected geometry values are unchanged; only Python
import paths and replay source lookup paths have been relocated. The shared
family camera is centered across the current native variants.

## Consumer-owned appearance — #445

On S95, standalone entrypoints select the retained red RGB #B80D0A using
public Component.with_appearance; shared Center/Edge/Corner geometry no longer
chooses color or exposes an appearance field. Optional rear patterns remain
unchanged. All ten canonical active coupler variants passed native geometry,
existing appearance contracts and independent STEP gates where defined in
47516129849 (3d34c60f). No physical material is selected. Patterned diagnostic
entrypoints retain the same explicit appearance; they are not published variants.
The mechanical subassembly consumer is separately qualified in #431.
