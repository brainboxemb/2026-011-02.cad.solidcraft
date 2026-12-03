# Bolted Flange candidate

Approved geometry-relative authoring: drill and pattern the flange first,
place the hub on its top, then drill the central bore on the highest top.
No absolute placement or feature context. Keep process disabled until qualified.

Independent expected volume 87289.15187999241 mm³, one closed
body with bounds (-50,-50,0) to (50,50,26). Check six bolt centers at radius
35 mm, eight user parameters, two native cylinders/holes and one circular
pattern, and eight sequential save/reopen edits. The existing hole verifier
checks the bolt-hole family; independent central-bore topology verification
remains to be added before acceptance. Step0058 may reject composite support
placement or ambiguous top selection; report exact native/IR diagnostics
upstream rather than modifying approved model code.
