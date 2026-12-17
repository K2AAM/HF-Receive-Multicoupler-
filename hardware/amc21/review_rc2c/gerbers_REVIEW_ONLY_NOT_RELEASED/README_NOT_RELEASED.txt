AMC-21 rev E.4 rc2c - REVIEW-ONLY fabrication data.  *** NOT RELEASED FOR FABRICATION ***

These Gerber (X2), Excellon (PTH and NPTH separate) and IPC-D-356 files were exported with KiCad 9.0.3 from the rc2c board file
(hardware/amc21/amc21_e4.kicad_pcb) for inspection in a Gerber viewer and for obtaining quotations only.
The owner has not authorised fabrication. Do not place an order with these files.

rc2c copper change from rc2b (owner-instructed review corrections, docs/amc21-revE4-rc2c.md): F601 (RXEF250) on a corrected
10.16 mm footprint, moved between J601 and D603, AC1 / ACF re-joined on In2.Cu; L601 (Bourns 5800-330-RC, vertical, 7.62 mm pitch)
with the VM In2.Cu track shortened to its new pad 2. Nothing else in the copper changed.

Stackup: the board file carries NO stackup definition. amc21_e4-job.gbrjob therefore shows KiCad's default (0.48 mm dielectrics),
which is NOT the intended stackup. Use docs/amc21-revE4-jlcpcb-config.md (JLCPCB JLC04161H-3313 recommended, JLC04161H-7628
acceptable) and read docs/amc21-revE4-rc2c.md section 3 first.
Paste layers are near-empty (through-hole board; SOD-123 / MSOP parts are hand-soldered) and are not needed for the bare board.
