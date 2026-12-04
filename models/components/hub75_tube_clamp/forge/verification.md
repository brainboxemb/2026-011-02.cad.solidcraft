# Native Free clamp verification

Independent source replay reads the retained original female and male SolidCraft
authoring JSON (pinned Git blobs in reference-replay.py). It rebuilds the active
features from source expressions without importing the Forge candidate.
The female parent amendment is taken from source assembly feature 199; the
earlier recovered assembly source lacks independent original-upload digest
verification (#221). The original 0.14 mm entry chamfer selects three straight
edges; the numeric native replay propagates tangentially by default. Forge must
explicitly request tangent_chain=True to match it.

| Model | Default volume (mm³) | Default reference Git blob |
| --- | ---: | --- |
| Female Free | 1064.314862608 | `ae29af7116eeab3f93a8fd2235d64115cbe2d098` |
| Male Free | 1217.331135018 | `5be75eb0da0f84723f413cdab84cdb99e9614bd9` |

Independent source run [47403555890](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47403555890)
passes both default STEP comparisons (max 0.000406852 mm) and native saved-model
edit sequences (fit 0.3 -> 0.5 -> 0.4 mm, tube 10 -> 11 -> 10 mm).
Run [47442243087](https://github.com/brainboxemb/2026-011-02.cad.solidcraft/actions/runs/47442243087) additionally
compares full native edited geometry to eight independently rebuilt STEP
states: maximum 0.003488669 mm (Female, interference 0.5 mm).
Both exact original default STEP blobs were transferred from this run and
verified by Git blob identity before integration. The expected contracts
also require the complete 270-degree bore surface, correct radius and axial
length, open axial clearance, exactly two native user parameters, and restored
default bounds and volume.

Mesh acceptance uses the same limits as the qualified Couplers: zero welded
topology defects, one connected component, positive signed volume,
0.1% maximum relative volume error and 0.05 mm sampled surface/bounds error.
0.04 mm and 0.02 mm chord did not meet the volume criterion for these smaller
parts; do not silently relax the threshold. Only a separately qualified
clamp-local export chord may be integrated.

Free geometry only. Existing model IDs and historical SCPF sources remain.
No Installed deformation, physical print test, or assembly interference
acceptance is claimed. #281 / PR #282 remain gated; #426 is separate.
