# Plate qualification

The approved source preserves the default 100 × 60 × 10 mm plate, four
R2 vertical fillets and four Ø8 through holes at (±35, ±15). The hole
placement is face-relative and the four holes share one native feature
pattern. Seven numeric input parameters retain mm units.

Independent area = 100*60 - (4-pi)*2^2 - 4*pi*4^2.
Volume = area * thickness. Expected default volume 57955.04440784613 mm³.
After native reopen and thickness edit to 12 mm, expected volume 69546.05328941534
mm³, minimum Z stays 0, and the same four cylindrical hole centers remain.
Also edit X spacing to 60 mm and Y spacing to 40 mm sequentially, checking
symmetric bore positions, unchanged volume and the seven user parameters.
Require one native box, fillet, hole and rectangular pattern command.
The edits stay in memory; the default native artifact is unchanged.

Unlike the previous source, spacing and fillet/hole sizes are independently
editable; the default geometry is unchanged. Independent S52 CI 46980091851 passed all geometry, parameter, command and
reopen-edit checks. Enable the owner for permanent exp regression.

Step0058 uses the exact applied Hole as the pattern source without a named
feature context. Requalify all existing expectations against S58.
