#!/usr/bin/env python3
"""E.4-M interconnect model, version 2 (supersedes mod_e4m.py for decisions; mod_e4m.py is kept as the first pass).

What is new against version 1, as asked in the owner's brief of 2026-12-16 (afternoon):
  * three interconnect options with their own physical model:
      C   DIN 41612 half-size type C, RF pin with dedicated ground pins: pin self-inductance + pin capacitance, PLUS each card's
          ground joined to the backplane ground through its ground pins (shared card-ground inductance), PLUS mutual inductance and
          capacitance between the PA card's input (FE -> PA) and output (PA -> DIST) pins, which sit in the same connector;
      M   DIN 41612 type M with 50 ohm coaxial contacts: a 50 ohm line (length of the angled male + straight female contact) with
          small launch inductances; card ground through the coax shells and the signal-contact grounds;
      H   hybrid: signal / power connector for DC and control + separate blind-mate SMP RF links (PCB jack, bullet, PCB jack);
          a short 50 ohm line, card ground through the SMP shells and the power-connector grounds;
  * every card has its own ground node (FE, PA, each DA), joined to the chassis / backplane ground through the connector ground
    contacts in parallel with the card's rear-plate bond (the BNCs and the rear plate are on the card);
  * supply pins modelled as inductance between the backplane rail and each card's local decoupling;
  * the actual backplane geometry: DIST at the centre, 12 ohm R190 / R191, each half line a 50 ohm microstrip of the real slot
    spacing (lumped in 5 mm sections), pair feeds at the slot positions of the chosen card pitch;
  * the power-off bypass relay contact (EC2, both poles) in BOTH outputs of every DA card (interchangeable cards, section 4 of the
    interface specification), with the bypass line terminated on BP-01;
  * connector tolerance corners (all parasitics x0.7 and x1.3);
  * the stability screen extended to 2 GHz (beyond the useful gain of every transistor model), plus a transient check that the
    50-ohm-terminated network itself is stable (a small kick must decay).
All connector and backplane parasitics are ENGINEERING ESTIMATES from geometry (stated below), not maker data and not measured.
Every result is a simulation prediction. A screen below unity over a finite band is a sufficient-condition test under these models
and parasitics only; it is not a proof of unconditional stability of the hardware.
"""
import os, sys, json, re
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc, tmc2, tmc3
from tmc2 import D, refine, ch
from charb_study import REF, OPT, MODELS
_base = tmc2.net
# ---------------- interconnect options (estimates; see the interface specification for the geometry) ----------------
OPTIONS = {
    "E.4 monolithic": None,
    # decomposition: everything modular (backplane geometry, card grounds, relays in every output) but connectors of zero size
    "0  ideal connectors (backplane, relays, card grounds only)": dict(kind="pin", Ls=1e-12, Cp=1e-17, Lg=1e-12, k=0.0, Cm=0.0, Lsup=1e-12),
    # type C: 12 mm signal path, nearest grounds 2.54 mm away; 16 ground contacts per card in parallel with mutual coupling ~ 1.5 nH;
    # PA IN (b4) and PA OUT (b6) 5.08 mm apart with a ground row between: k ~ 0.03, 0.05 pF
    "C  DIN 41612 type C/2, G-S-G": dict(kind="pin", Ls=6e-9, Cp=0.8e-12, Lg=1.5e-9, k=0.03, Cm=0.05e-12, Lsup=4e-9),
    # type M: angled male coax contact (~14 mm) + straight female (~10 mm) = 24 mm of 50 ohm line, 0.5 nH per PCB launch;
    # ground: 8 coax shells (only the used ones count) + 24 signal contacts, ~ 0.8 nH; shells screen the PA IN / OUT pair (k ~ 0)
    "M  DIN 41612 type M, 50 ohm coax": dict(kind="coax", len_mm=24.0, Ll=0.5e-9, Lg=0.8e-9, k=0.0, Cm=0.0, Lsup=4e-9),
    # hybrid: SMP PCB jack + bullet + PCB jack, ~ 12 mm of 50 ohm line, 0.4 nH per launch; ground through SMP shells + power connector
    "H  power/control connector + SMP blind-mate RF": dict(kind="coax", len_mm=12.0, Ll=0.4e-9, Lg=1.0e-9, k=0.0, Cm=0.0, Lsup=4e-9),
}
REAR_PLATE_L = 3e-9          # card ground to chassis through the BNC flanges / rear plate and its two screws (estimate)
TRACE_L, TRACE_C = 0.30e-9, 0.12e-12     # per mm, 50 ohm microstrip on 1.6 mm FR-4 over a solid plane
RELAY_L, RELAY_C = 4e-9, 0.8e-12          # EC2 contact path (estimate): series L and capacitance to ground at the contact
def tline(name, a, b, g, length_mm, z0=50.0, vf=0.69, nseg=6):
    """Lossless 50 ohm coax as an LC ladder (accurate far beyond 2 GHz for these lengths). g = shield node at one end."""
    lt = z0 / (3e8 * vf) * length_mm * 1e-3; ct = lt / z0**2; s = ""; nodes = [a] + [f"{name}_{k}" for k in range(1, nseg)] + [b]
    for k in range(nseg): s += f"L{name}{k} {nodes[k]} {nodes[k+1]} {lt/nseg:.4g}\nC{name}{k} {nodes[k+1]} {g} {ct/nseg:.4g}\n"
    return s
def link(name, a, b, ga, gb, o, scale=1.0):
    """RF link from card/board node a (ground ga) to node b (ground gb)."""
    if o is None: return f"R{name} {a} {b} 1m\n"
    if o["kind"] == "pin":
        return (f"C{name}a {a} {ga} {o['Cp']*scale/2:.4g}\nL{name} {a} {b} {o['Ls']*scale:.4g}\nC{name}b {b} {gb} {o['Cp']*scale/2:.4g}\n")
    return f"L{name}a {a} {name}x {o['Ll']*scale:.4g}\n" + tline(name, f"{name}x", f"{name}y", gb, o['len_mm']*scale) + f"L{name}b {name}y {b} {o['Ll']*scale:.4g}\n"
# ---------------- netlist ----------------
FE_NAMES = re.compile(r"^(LKR1|DCA\d|DCB\d|RCLS|CF\d|LF\d|RLF\d|RCF4|LLK1)\b")
def _reground(line, g):
    t = line.split()
    if not t or t[0][0] in "*." or t[0][0].upper() == "K": return line
    c = t[0][0].upper(); nn = {"R": 2, "L": 2, "C": 2, "D": 2, "V": 2, "I": 2}.get(c)
    if c == "X": idx = range(1, len(t) - 1)
    elif nn: idx = range(1, 1 + nn)
    else: return line
    for i in idx:
        if t[i] == "0": t[i] = g
    return " ".join(t)
def mod_net(P, src="50", load="50"):
    o = P.get("_opt"); sc = P.get("_scale", 1.0); pitch = P.get("_pitch_mm", 30.48)
    P0 = dict(P); P0["NMOD"] = 0
    base = _base(P0, src, load).split("\n"); out = []
    for ln in base:
        if not ln.strip(): continue
        if ln.startswith(("VSUP", "*", ".", "+")) or ln.startswith(("LPL1", "CPL1P", "RPL1P")): out.append(ln); continue
        if o is not None and FE_NAMES.match(ln): out.append(_reground(ln, "gfe")); continue
        if o is not None: out.append(_reground(ln, "gpa")); continue
        out.append(ln)
    s = "\n".join(out) + "\n"
    if o is None:   # monolithic: rebuild the E.4 netlist exactly
        return _base(P, src, load)
    # card grounds: connector ground contacts || rear-plate bond
    for g in ("gfe", "gpa"): s += gnd(g, o, sc)
    # FE -> PA (replace the 10 nH link) and PA -> DIST
    if P.get("FE") and P.get("_fe_open"):
        s, nrep = re.subn(r"^LKR1 in fa (\S+)", r"LKR1 in fa2 \1\nRKOPEN fa2 fa 1G", s, flags=re.M); assert nrep == 1
    if P.get("FE"):
        s = s.replace("LLK1 feout tfe 10n", "*")
        s += link("CIN", "feout", "tfe", "gfe", "gpa", o, sc)
    else:   # no-FE screen (E.4 section 24 basis): antenna jack on FE-01 straight through the connector into T1 on PA-01
        s, nrep = re.subn(r"^LP1 in gpa ", "LP1 tfe gpa ", s, flags=re.M); assert nrep == 1, "T1 primary not found"
        s += link("CIN", "in", "tfe", "gfe", "gpa", o, sc)
    s = re.sub(r"CP7 o (\S+) (\S+)", lambda m: f"CP7 o pao {m.group(2)}", s, count=1)
    s = s.replace("RBLD bus0 gpa 1Meg", "RBLD bus0 0 1Meg")
    if o.get("pa_on_bp"):     # PA-01 as a mezzanine on BP-01: PA OUT is a board trace to DIST, PA ground is the backplane plane
        s += "RCPO pao bus0 1m\n"
    else: s += link("CPO", "pao", "bus0", "gpa", "0", o, sc)
    if o["kind"] == "pin" and o["k"] > 0 and not o.get("pa_on_bp"):   # PA IN / PA OUT pins in the same connector
        s += f"KPA LCIN LCPO {o['k']}\nCMPA {'feout' if P.get('FE') else 'in'} pao {o['Cm']*sc:.4g}\n"
    # PA supply pin
    for nm in ("LPL1", "CPL1P", "RPL1P"): s = s.replace(f"{nm} vm vp", f"{nm} vmpa vp", 1)
    s += f"LSPA vm vmpa {o['Lsup']:.4g}\n"
    # backplane: DIST -> R190 / R191 -> half lines; DA slots at pitch, symmetric about the centre
    s += f"RDA bus0 dA {P['RDIST']}\nRDB bus0 dB {P['RDIST']}\n"
    for half, slots in (("dA", (2, 1)), ("dB", (3, 4))):          # slot nearest the centre first
        prev = half; x_prev = 0.0
        for j, m in enumerate(slots):
            x = (j + 1) * pitch                                    # slot distance from the centre along the half line
            nsec = max(1, int(round((x - x_prev) / 5.0))); seg = (x - x_prev) / nsec
            for k in range(nsec):
                nxt = f"{half}{m}_{k}" if k < nsec - 1 else f"bp{m}"
                s += f"LT{half}{m}{k} {prev} {nxt} {TRACE_L*seg:.4g}\nCT{half}{m}{k} {nxt} 0 {TRACE_C*seg:.4g}\n"; prev = nxt
            x_prev = x
    # DA cards
    pop = P.get("_pop", (1, 2, 3, 4)); dum = P.get("_dummy", ())
    for m in range(1, 5):
        if m not in pop:          # absent DA-02: E.4 dummy-load footprint on BP-01 (2.2 uF film + 698 ohm, 8.2 pF C0G) or nothing
            if m in dum: s += f"CDM{m} bp{m} dm{m} 2.2u\nRDM{m} dm{m} 0 698\nCDN{m} bp{m} 0 8.2p\n"
            continue
        g = f"gda{m}"; s += gnd(g, o, sc)
        s += f"RLBU{m} bp{m} bpl{m} 1m\n" + link(f"CDA{m}", f"bpl{m}", f"bus{m}", "0", g, o, sc)
        s += f"LSDA{m} vm vmc{m} {o['Lsup']:.4g}\n" + _reground_block(ch(f"M{m}L1", f"vmc{m}", f"vm{m}", P), g) + f"CM{m}1 vm{m} {g} 0.1u\n"
        for jj in (1, 2):
            i = 2*(m - 1) + jj; b, e = f"bo{i}", f"eo{i}"
            blk = (f"CI{i} bus{m} ri{i} {P.get('CIB', 0.047e-6)}\nRI{i} ri{i} {b} {P['RSTOP']}\nRBA{i} {b} vm{m} {P['RBA']:.1f}\nRBB{i} {b} 0 {P['RBB']:.1f}\n"
                   f"XQO{i} 0 {b} {e} {P['QO']}\n" + (f"DBE{i} {e} {b} D1N4148\n" if P.get('DBE') else "")
                   + f"RE{i} {e} k{i} {P['RE']:.2f}\n" + ch(f"LE{i}", f"k{i}", f"vm{m}", P, P.get('LEM', P['LCH']))
                   + f"RO{i} {e} oo{i} {P['RO']}\nCO{i} oo{i} kq{i} {P.get('COUT', 0.1e-6)}\nLKQ{i} kq{i} kr{i} {RELAY_L:.4g}\nCKQ{i} kr{i} 0 {RELAY_C:.4g}\n"
                   f"RKQ{i} kr{i} p{i} 1m\nCJ{i} p{i} 0 2p\n")
            s += _reground_block(blk, g)
            if jj == 2: s += f"CJX{i} p{i-1} p{i} {P['CJACK']}\n"
            if jj == 1 and (m - 1) in pop and m > 1: s += f"CJY{i} p{i-1} p{i} {P['CJACK']}\n"
        if P.get("_extra_card"): s += P["_extra_card"].format(m=m, g=g)     # option footprints on each DA-02 (study hook)
    return s + P.get("_extra", "")
def gnd(g, o, sc):
    """Card ground to chassis: connector ground contacts in parallel with the rear-plate bond, as one inductance (+ 2 mohm)."""
    lg = o.get('Lg_' + g[:3], o['Lg']) * sc          # optional per-card override: Lg_gfe, Lg_gpa, Lg_gda
    if o.get('bond_' + g[:3]) is not None: lp = o['bond_' + g[:3]] * sc     # optional: total card-to-chassis bond inductance (e.g. FE+PA on one card, ground springs)
    else: lp = 1.0 / (1.0 / lg + 1.0 / REAR_PLATE_L)
    return f"LG{g} {g} x{g} {lp:.4g}\nRG{g} x{g} 0 2m\n"
def _reground_block(txt, g): return "\n".join(_reground(l, g) for l in txt.split("\n") if l.strip()) + "\n"
tmc2.net = mod_net; tmc.net = mod_net; tmc3.net = mod_net
# ---------------- analyses ----------------
def stab(P, f1=2e9):
    f, S = tmc3.smatrix(P, f0=20e6, f1=f1, ppd=50); g = tmc3.scaled_norm(S)
    bands = {"30-300 MHz": (30e6, 300e6), "300 MHz-1 GHz": (300e6, 1e9), "1-2 GHz": (1e9, 2e9)}
    r = {}
    for nm, (a, b) in bands.items():
        mk = (f >= a) & (f <= b); i = int(np.argmax(np.where(mk, g, -1))); r[nm] = (float(g[i]), float(f[i] / 1e6))
    r["points_above_1"] = int((g > 1).sum()); return r
def kick(P, t_stop=3e-6):
    """50-ohm-terminated network, a 1 ns 10 mV kick into the antenna port: compare the late-time envelope at OUT 1 with the early one."""
    t = mod_net(P) + tmc.terms(P) + "VK k 0 PULSE(0 0.01 100n 2n 2n 2n 1)\nRK k in 50\n"
    # relaxed tolerances: the 0.2 ns edge with reltol 1e-5 aborted at the pulse ("timestep too small"); 2 ns edges still excite to >100 MHz
    tries = [(t, ".options reltol=1e-4 abstol=1e-11 vntol=1e-7 method=gear itl4=100 gmin=1e-13"),
             (t.replace("PULSE(0 0.01 100n 2n 2n 2n 1)", "PULSE(0 0.01 100n 5n 5n 2n 1)"), ".options reltol=1e-3 abstol=1e-10 vntol=1e-6 method=trap trtol=7 itl4=200 gmin=1e-12"),
             (t.replace("PULSE(0 0.01 100n 2n 2n 2n 1)", "PULSE(0 0.01 100n 5n 5n 2n 1)"), ".options reltol=1e-3 abstol=1e-10 vntol=1e-6 method=gear maxord=2 itl4=400 gmin=1e-12")]
    for tx, op in tries:      # a run that stops early (ngspice 'timestep too small') is retried with softer settings, never accepted as a result
        d = tmc.run(tx, f"tran 0.2n {t_stop} 0 0.5n", "v(p1)", opts=op)
        if d[-1, 0] >= t_stop * 0.999: break
    else: raise RuntimeError(f"transient stopped at {d[-1,0]:.3g} s in every attempt")
    tt, v = d[:, 0], d[:, 1]
    v = v - np.mean(v[(tt > t_stop * 0.9)])
    early = np.max(np.abs(v[(tt > 120e-9) & (tt < 600e-9)]))
    m = tt > 2.2e-6; vl = v[m] - np.polyval(np.polyfit(tt[m], v[m], 1), tt[m])      # remove the slow (LF coupling) settling, keep any RF ringing
    late = np.max(np.abs(vl))
    return dict(early_V=float(early), late_V=float(late), ratio=float(late / early if early > 0 else 0))
def _job(a):
    n, k, what = a; P = dict(D); P.update(k)
    try:
        P = refine(P); r = dict(case=n)
        if "perf" in what: r["ac"] = tmc.ac(P); r["nf"] = tmc.noise(P)
        if "stab" in what: r["stab"] = stab(P)
        if "kick" in what: r["kick"] = kick(P)
        return r
    except Exception as e: return dict(case=n, error=str(e)[-300:])
BASES = {"OPT": dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1, DQ23=1), "REF": dict(REF, FE=True, RSQ1=220.0)}
def cases(set_):
    c = []
    if set_ == "perf":
        for b, bp in BASES.items():
            for on, o in OPTIONS.items():
                for sc in ((1.0,) if o is None else (0.7, 1.0, 1.3)):
                    c.append((f"{b} | {on} | x{sc}", dict(bp, _opt=o, _scale=sc), "perf"))
        c.append(("OPT | C | pitch 40.64 mm (8 HP)", dict(BASES["OPT"], _opt=OPTIONS["C  DIN 41612 type C/2, G-S-G"], _pitch_mm=40.64), "perf"))
    if set_ == "stab":
        for b, bp in BASES.items():
            for nofe in (False, True):
                for on, o in OPTIONS.items():
                    for mn, m in MODELS:
                        sc_list = (1.0,) if o is None else (1.3,)
                        for sc in sc_list:
                            c.append((f"{b}{' no-FE' if nofe else ''} | {on} | x{sc} | {mn}", dict(bp, FE=not nofe, _opt=o, _scale=sc, **m), "stab"))
    if set_ == "kick":
        for b, bp in BASES.items():
            for nofe in (False, True):
                for on, o in OPTIONS.items():
                    for mn, m in MODELS[:2]:
                        c.append((f"{b}{' no-FE' if nofe else ''} | {on} | {mn}", dict(bp, FE=not nofe, _opt=o, _scale=1.3 if o else 1.0, **m), "kick"))
                # recommended arrangement: PA-01 ground solid to the backplane plane (mezzanine on BP-01), type C
                o = dict(OPTIONS["C  DIN 41612 type C/2, G-S-G"], bond_gpa=1e-13)
                c.append((f"{b}{' no-FE' if nofe else ''} | C, PA-01 on BP-01 | limits", dict(bp, FE=not nofe, _opt=o, _scale=1.3, **dict(MODELS)['limits']), "kick"))
    if set_ in ("rec", "recstab"):  # the recommended arrangement: PA-01 on BP-01, FE-01 and DA-02 as plug-in cards
        R_ = {"C, PA-01 on BP-01": dict(OPTIONS["C  DIN 41612 type C/2, G-S-G"], pa_on_bp=True, bond_gpa=1e-13),
              "H, PA-01 on BP-01": dict(OPTIONS["H  power/control connector + SMP blind-mate RF"], pa_on_bp=True, bond_gpa=1e-13),
              "M, PA-01 on BP-01": dict(OPTIONS["M  DIN 41612 type M, 50 ohm coax"], pa_on_bp=True, bond_gpa=1e-13)}
        for b, bp in BASES.items():
            for vn, o in R_.items():
                if set_ == "rec":
                    for sc in (0.7, 1.0, 1.3): c.append((f"{b} | {vn} | x{sc}", dict(bp, _opt=o, _scale=sc), "perf"))
                else:
                    for nofe in (False, True):
                        for mn, m in MODELS: c.append((f"{b}{' no-FE' if nofe else ''} | {vn} | x1.3 | {mn}", dict(bp, FE=not nofe, _opt=o, _scale=1.3, **m), "stab"))
    if set_ == "stab2":     # recommended arrangement and the PA-card variants, all models, x1.3
        C = OPTIONS["C  DIN 41612 type C/2, G-S-G"]; H = OPTIONS["H  power/control connector + SMP blind-mate RF"]; Mx = OPTIONS["M  DIN 41612 type M, 50 ohm coax"]
        V = [("C, PA-01 plug-in card", C), ("C, PA-01 on BP-01", dict(C, bond_gpa=1e-13)), ("C, PA-01 card + ground bar 0.1 nH", dict(C, bond_gpa=0.1e-9 / 1.3)),
             ("H, PA-01 on BP-01", dict(H, bond_gpa=1e-13)), ("M, PA-01 on BP-01", dict(Mx, bond_gpa=1e-13))]
        for b, bp in BASES.items():
            for nofe in (False, True):
                for vn, o in V:
                    for mn, m in MODELS:
                        c.append((f"{b}{' no-FE' if nofe else ''} | {vn} | x1.3 | {mn}", dict(bp, FE=not nofe, _opt=o, _scale=1.3, **m), "stab"))
    return c
if __name__ == "__main__":
    what = sys.argv[1]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        R = list(ex.map(_job, cases(what)))
    json.dump(R, open(os.path.join(HERE, f"results_mod2_e4m_{what}.json"), "w"), indent=1, default=float)
    for r in R:
        if "error" in r: print(r["case"], "ERROR", r["error"][-160:]); continue
        s = f"{r['case'][:74]:74s}"
        if "ac" in r:
            a = r["ac"]; s += f" g7/30 {a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} pk {a['gain_peak_above_band']:+.1f}@{a['f_peak_MHz']:.0f} NF {r['nf'][0]:.1f}/{r['nf'][1]:.1f}/{r['nf'][2]:.1f}"
        if "stab" in r:
            st = r["stab"]; s += " | " + " ".join(f"{k} {v[0]:.3f}@{v[1]:.0f}" for k, v in st.items() if k != "points_above_1") + f" | >1: {st['points_above_1']}"
        if "kick" in r: s += f" | kick early {r['kick']['early_V']*1e3:.3f} mV late {r['kick']['late_V']*1e6:.2f} uV ratio {r['kick']['ratio']:.2e}"
        print(s, flush=True)
