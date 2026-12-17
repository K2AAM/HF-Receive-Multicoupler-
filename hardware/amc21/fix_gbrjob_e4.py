"""rc2d: correct the KiCad 9.0.3 Gerber job file for the review package.
KiCad 9.0.3 numbers the inner copper layers in the .gbrjob from its internal layer ids (In1.Cu -> L5, In2.Cu -> L7) while the Gerber
files themselves carry the correct %TF.FileFunction,Copper,L2,Inr% / L3.  This script (1) checks every copper Gerber header, (2) sets
the job file's FileFunction for each copper file to the value in that file's own header, (3) adds the dielectric constants that KiCad
does not write, (4) marks the job REVIEW ONLY.  It refuses to run if a header is missing or the copper order is not L1..L4 = F, In1, In2, B.
Usage: python3 fix_gbrjob_e4.py <gerber dir>"""
import json, os, re, sys
d = sys.argv[1]; job = [f for f in os.listdir(d) if f.endswith(".gbrjob")]; assert len(job) == 1, job
J = json.load(open(os.path.join(d, job[0])))
want = {"F_Cu": "Copper,L1,Top", "In1_Cu": "Copper,L2,Inr", "In2_Cu": "Copper,L3,Inr", "B_Cu": "Copper,L4,Bot"}
for fa in J["FilesAttributes"]:
    if not fa["FileFunction"].startswith("Copper"): continue
    hdr = re.search(r"%TF\.FileFunction,([^*]+)\*%", open(os.path.join(d, fa["Path"])).read()).group(1)
    key = [k for k in want if f"-{k}." in fa["Path"]][0]
    assert hdr == want[key], (fa["Path"], hdr)
    if fa["FileFunction"] != hdr: print(f"{fa['Path']}: job said {fa['FileFunction']}, header says {hdr} -> corrected"); fa["FileFunction"] = hdr
er = {"F.Cu/In1.Cu": 4.1, "In1.Cu/In2.Cu": 4.6, "In2.Cu/B.Cu": 4.1}
for m in J["MaterialStackup"]:
    if m.get("Type") == "Dielectric":
        assert "JLC04161H-3313" in m.get("Material", ""), m
        m["DielectricConstant"] = er[m["Name"]]
J["GeneralSpecs"]["ProjectId"]["Revision"] = "E.4 rc2d REVIEW ONLY - NOT RELEASED"
J.setdefault("Header", {})["Comment"] = "REVIEW ONLY - NOT RELEASED. Stackup JLCPCB JLC04161H-3313; layer order L1 F.Cu, L2 In1.Cu (GND plane), L3 In2.Cu, L4 B.Cu. Job file corrected by fix_gbrjob_e4.py (KiCad 9.0.3 inner-layer numbering)."
json.dump(J, open(os.path.join(d, job[0]), "w"), indent=2); print("job file checked and corrected:", job[0])
