"""Mechanical clearance audit (KiCad 9, run in the board directory with ybar.txt = place_e4.Y_BAR): heatsink discs around Q101-Q103,
clamp-bar band, parts overhanging the outline, parts near mounting holes. Heights are ASSUMED by footprint class (table H)."""
import pcbnew, re, json, math
b=pcbnew.LoadBoard("amc21_e4.kicad_pcb"); O=40.0
YBAR=float(open("ybar.txt").read())+O
H=[(r"CP_Radial_D18",35.5),(r"CP_Radial_D8",11.5),(r"CP_Radial_D6.3",11.2),(r"CP_Radial_D5",11),(r"C_Rect_L7.2mm_W7.2",13),(r"C_Rect_L7.2mm_W4.5",9.5),(r"C_Disc",7.4),
   (r"Relay",9.4),(r"TO-220",19),(r"Potentiometer",10),(r"Fuseholder",10),(r"L_Toroid_Vertical",14),(r"L_Axial.*Horizontal",4.5),(r"L_Axial.*Vertical",11),
   (r"R_Axial_Power",7),(r"DIN0414.*Vertical",12.5),(r"DIN0414.*Horizontal",4.5),(r"DIN0207.*Vertical",8),(r"R_Axial",2.6),(r"TO-39",6.6),(r"TO-92",5.3),(r"DO-201",5.6),(r"DO-41",3),(r"DO-35",2),
   (r"BNC",13),(r"PinHeader|IDC",8.6),(r"TestPoint",5),(r"T_Binocular",10),(r"LED",5),(r"MSOP|SOD-123",1.2),(r"Fuse_Littelfuse_RXEF",13),(r"GDT",8),(r"Pads_",0),(r"Mounting",0),(r"Shield|Fence|FN",12)]
def ht(fp):
    for p,h in H:
        if re.search(p,fp): return h
    return None
def box(f):
    cy=f.GetCourtyard(pcbnew.F_Cu)
    bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False,False)
    return [bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6]
F={f.GetReference():f for f in b.GetFootprints()}
def disc_hits(ref,R,hmin):
    c=F[ref].GetPosition(); cx,cy=c.x/1e6,c.y/1e6; out=[]
    for r,f in F.items():
        if r==ref or f.GetLayer()!=pcbnew.F_Cu: continue
        x0,y0,x1,y1=box(f); dx=max(x0-cx,0,cx-x1); dy=max(y0-cy,0,cy-y1)
        d=math.hypot(dx,dy); h=ht(f.GetFPIDAsString())
        if d<R and (h is None or h>hmin): out.append((r,f.GetFPIDAsString().split(':')[1][:28],round(d,1),h))
    return out
res={}
res["Q101 star heatsink 15.6 mm OD (r 7.8)"]=disc_hits("Q101",7.8,2.0)
res["Q102 12.7 mm OD (r 6.35)"]=disc_hits("Q102",6.35,2.0)
res["Q103 12.7 mm OD (r 6.35)"]=disc_hits("Q103",6.35,2.0)
c2=F["Q102"].GetPosition(); c3=F["Q103"].GetPosition(); res["Q102-Q103 centre distance mm"]=round(math.hypot(c2.x-c3.x,c2.y-c3.y)/1e6,2)
bar=[]
for r,f in F.items():
    if f.GetLayer()!=pcbnew.F_Cu or f.GetFPIDAsString().endswith("TO-39-3"): continue
    x0,y0,x1,y1=box(f); h=ht(f.GetFPIDAsString())
    if y1>YBAR-6 and y0<YBAR+6 and (h is None or h>4.0) and x1>60+O-28 : bar.append((r,f.GetFPIDAsString().split(':')[1][:28],round(y0,1),round(y1,1),h))
res["clamp-bar band y=%.1f+/-6 (bar underside 4.2 mm) tall parts"%YBAR]=bar
edge=[]
for r,f in F.items():
    x0,y0,x1,y1=box(f)
    if x0<40 or y0<40 or x1>340 or y1>258: edge.append((r,f.GetFPIDAsString().split(':')[1][:30],[round(v,1) for v in (x0,y0,x1,y1)]))
res["parts overhanging the board outline"]=edge
mh=[]
for r in ("MH1","MH2","MH3","MH4","MH5","MH6","HB1","HB2"):
    c=F[r].GetPosition(); cx,cy=c.x/1e6,c.y/1e6; near=[]
    for q,f in F.items():
        if q==r: continue
        x0,y0,x1,y1=box(f); d=math.hypot(max(x0-cx,0,cx-x1),max(y0-cy,0,cy-y1))
        if d<5.5: near.append((q,round(d,1)))
    mh.append((r,round(cx,1),round(cy,1),near))
res["mounting holes: parts within 5.5 mm of centre (M3 screw head / 10 mm standoff ~ 5.5 mm radius)"]=mh
nohs=[(r,f.GetFPIDAsString()) for r,f in F.items() if ht(f.GetFPIDAsString()) is None]
res["no height class"]=nohs[:30]
print(json.dumps(res,indent=1))
