"""Outer-layer clearance from the nets above 30 V (/AC1 /AC2 /ACF /RNEG /RNF /PRE /PREB /QE) to any other net, from the copper geometry
exported by hv_geom_e4.py (KiCad 9: python3 hv_geom_e4.py -> geom.json).  Lists every pair closer than 0.6 mm (IPC-2221B B2, uncoated,
31-50 V).  Usage: python3 hv_clearance_e4.py geom.json > hv_clearance_e4.txt"""
import json, sys, collections
from shapely.geometry import Polygon
from shapely.strtree import STRtree
g = json.load(open(sys.argv[1])); HV = {'/AC1', '/AC2', '/ACF', '/RNEG', '/RNF', '/PRE', '/PREB', '/QE'}; res = set()
for L in ('F.Cu', 'B.Cu'):
    items = [x for x in g if x['L'] == L and len(x['p']) >= 3]; polys = [Polygon(x['p']).buffer(0) for x in items]; tree = STRtree(polys)
    for i, x in enumerate(items):
        if x['net'] not in HV: continue
        for j in tree.query(polys[i].buffer(0.6)):
            y = items[j]
            if y['net'] == x['net']: continue
            d = polys[i].distance(polys[j])
            if d < 0.6: res.add((round(d, 3), L, *sorted([(x['net'], x['k'], x['ref']), (y['net'], y['k'], y['ref'])])))
res = sorted(res); print(f"{len(res)} pairs below 0.6 mm; minimum {res[0][0] if res else '-'} mm")
print("by net pair:", collections.Counter(tuple(sorted((r[2][0], r[3][0]))) for r in res).most_common())
for r in res: print(r)
