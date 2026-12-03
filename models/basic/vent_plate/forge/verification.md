# Vent Plate qualification

Preserve the original 120 × 80 × 4 mm plate at (0,0,0), R8 vertical
fillets, and 18 through openings of 6 × 14 mm. The seed center is (21,19),
with 16 × 22 mm pitch. Step0058's attached top sketch frame uses the
corner origin (0,0,4); no half-width offsets are needed.

One rectangle, one through-all cut, and one native solid feature pattern
referencing the applied cut. No feature context and no sketch pattern.
Independent volume = thickness * (length*width - (4-pi)*fillet² -
columns*rows*vent_length*vent_width). Default volume 32132.247719318984 mm³.
Check bounds, closed body, native command counts, user parameters and
sequential save/reopen edits. Volume alone does not distinguish translated
openings or equal-volume pitch changes; the exact upstream S58 native
direct-vent regression additionally checks all vent side-face coordinates,
pattern feature binding and through-all cut flags. Catalog-specific
side-face position checks remain a separate verification requirement.

Upstream S58 permanent dev CI 47066036902 passed. Independent catalog
CI is pending.
