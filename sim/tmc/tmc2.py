#!/usr/bin/env python3
"""Revision E.4 candidates built on the TMC AMC-21C RF circuitry (sim/tmc/tmc.py is the faithful reconstruction; this file generalises it).

What can be varied, each independently, so that the effect of the driver topology can be separated from supply voltage and standing current:
  VS     supply magnitude (the RF circuit runs from a negative rail with the NPN collectors at ground, as in the TMC)
  IO     output-follower standing current, and VCEO its collector-emitter voltage (the emitter resistor takes the rest of the supply)
  IQ1    current in the 2N5160 input follower Q1
  DRV    driver topology:  'PP'  TMC complementary push-pull 2N5160 / 2N3866 behind the 2N5160 follower (original)
                           'SE'  2N5160 follower, then a single class-A 2N3866 emitter follower (choke + resistor emitter load) at ISE
                           'DIR' a single class-A 2N3866 follower driven straight from T1 (no PNP buffer): the topology of our E.3 driver, transplanted
  IQPP   quiescent current of the push-pull pair (found by adjusting R6), ISE the class-A driver current
  RSTOP  output-follower base stopper (TMC: 100 ohm), FB optional ferrite bead in series with it (see FERRITE)
Bias resistors are recomputed at every voltage so that the requested currents and voltages are met; the DC operating point is then checked by simulation.
Every figure this produces is a simulation prediction."""
import os, sys, json, copy
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc
from tmc import ch, run, LIB, scaled, TYP3866, MIN3866
LT = scaled("Q2N3866", "Q3866T", **TYP3866); LM = scaled("Q2N3866", "Q3866M", **MIN3866)
# 2N5160: data-sheet corners are applied the same way as for the 2N3866 once a maker's model is in hand; until then the library set is used (stated in the progress record)
D = dict(VS=27.0, IO=0.062, VCEO=12.0, IQ1=0.019, IQPP=0.039, ISE=0.039, DRV='PP', TN=3.0, TLP=300e-6, TLK=50e-9, NMOD=4, LCH=220e-6, CCH=2e-12, RCH=30e3,
         Q1='Q2N5160', Q2='Q2N5160', Q3='Q3866T', QO='Q3866T', XLIB=LT, LBUS=20e-9, CJACK=0.05e-12, RSTOP=100.0, RO=47.0, REPP=7.5, FB=None, RIN=510.0,
         HFE=60.0, R4=330.0, R6=250.0, RE=220.0, RSE=300.0, VBE=0.75)
# Fair-Rite 2743007112 (shield bead, 43 material?) is NOT used: the bead below is a fitted R-L ladder to Fair-Rite's published impedance curve for the chosen part, see FERRITE_NOTE
FERRITE = None
def bias(P):
    """Bias resistors for the requested currents (first estimate; refine() corrects them against the simulated operating point)."""
    P = dict(P); VS = P['VS']
    vb = -(P['VCEO'] - P['VBE']); idiv = 3.4e-3*1.0; ib = P['IO']/P['HFE']                                # output-follower base divider: same 3.4 mA divider current as the TMC
    P['RBB'] = -vb/(idiv + ib); P['RBA'] = (vb + VS)/idiv
    P.setdefault('RE', (VS - P['VCEO'])/P['IO'])
    return P
def net(P, src="50", load="50"):
    s = f"* E.4 candidate on the TMC architecture\n{LIB}\n{P.get('XLIB', '')}\nVSUP vm 0 -{P['VS']}\n"
    k = np.sqrt(1 - P['TLK']/P['TLP']); VS = P['VS']
    s += ch("PL1", "vm", "vp", P, 33e-6) + "CP1 vp 0 0.1u\nCP6 vp 0 0.1u\nCP8 vp 0 0.01u\nCP9 vp 0 0.01u\n"
    tin = "in"
    if P.get('FE'):        # E.4 stage-2 front end in its default state (pad, AM reject and high-pass bypassed): clamp strings at FA, fixed low-pass / FM reject, C707 + R756 damper at FEOUT
        s += "LKR1 in fa 15n\n"                                                                                    # relays K701/K705/K707/K702-K704 contacts and wiring, lumped
        _n = int(P.get('NCLAMP', 4)); _na = ["fa"] + [f"pa{k}" for k in range(1, _n)] + ["cls"]; _nb = ["fa"] + [f"pb{k}" for k in range(1, _n)] + ["0"]
        s += "".join(f"DCA{k} {_na[k+1]} {_na[k]} D1N4148\n" for k in range(_n))          # string A: anodes toward CLS, conducts on negative peaks into the 27 ohm sense resistor
        s += "RCLS cls 0 27\n" + "".join(f"DCB{k} {_nb[k]} {_nb[k+1]} D1N4148\n" for k in range(_n))
        s += "CF1 fa 0 43p\nLF1 fa f2 220n\nRLF1 fa f2 3k\nCF2 f2 0 100p\nLF2 f2 f3 270n\nRLF2 f2 f3 3k\nCF3 f3 0 100p\nLF3 f3 feout 220n\nRLF3 f3 feout 3k\n"
        s += f"CF4 feout cfd 43p\nRCF4 cfd 0 {P.get('R756', 22.0)}\nLLK1 feout tfe 10n\n"; tin = "tfe"
    if P.get('CJIN'):      # TMC chassis input: C1A (+ C1B, 50 ohm units) 22 pF mica at J1, A10859 diode strings (3 x 1N914B each way), wiring to the preamp through S1A/S1B
        s += f"CJ1A in 0 {P['CJIN']}\nDPA in dpa1 D1N914\nDPB dpa1 dpa2 D1N914\nDPC dpa2 0 D1N914\nDPD 0 dpb1 D1N914\nDPE dpb1 dpb2 D1N914\nDPF dpb2 in D1N914\n"
        s += f"LWIN in tw {P.get('LWIN', 60e-9)}\nRWIN tw tw2 0.2\n"; tin = "tw2"
    if P.get('DPX') and not P.get('FE'):      # E.4: constant-resistance diplexer at the T1 primary: low-pass arm to T1, high-pass arm into a 50 ohm absorber, so the jack sees ~50 ohm above fc whatever T1 does
        wc = 2*np.pi*P['DPX']; L = np.sqrt(2)*50/wc; C = 1/(np.sqrt(2)*50*wc); tin = "tin"
        s += f"LDX1 in dx1 {L:.4g}\nRDX1 dx1 tin 0.3\nCDX1 tin 0 {C:.4g}\nCDX2 in dx2 {C:.4g}\nLDX2 dx2 0 {L:.4g}\nRDX2 dx2 0 50\n"
    s += f"LP1 {tin} 0 {P['TLP']}\nLS1 sec 0 {P['TN']**2*P['TLP']}\nKT LP1 LS1 {k:.9f}\nCT1 sec 0 3p\n"
    s += f"RP1 sec 0 {P['RIN']}\nCP3 sec b1 {P.get('CIN', 0.01e-6)}\nRP2 b1 vp 8.2k\nRP3 b1 0 3k\n"
    if P['DRV'] in ('PP', 'SE'):
        s += f"RSQ1 b1 bq1 {P.get('RSQ1', 0) or 1e-3}\n" + (f"CSQ1 b1 bq1 {P['CSQ1']}\n" if P.get('CSQ1') else "") + (f"LSQ1 b1 lq1 {P['LSQ1']}\nRLQ1 lq1 bq1 {P.get('RLQ1', 0.3)}\nCLQ1 b1 bq1 0.3p\n" if P.get('LSQ1') else "")      # E.4: optional base stopper on Q1 (the TMC has none), optionally bypassed by CSQ1
        if P.get('CDQ') and P.get('LDQ'): s += f"RDQ b1 xdq {P['RDQ']}\nLDQ xdq xdq2 {P['LDQ']}\nRLDQ xdq xdq2 {P.get('RLQ', 1e5)}\nCDQ xdq2 0 {P['CDQ']}\n"     # series-resonant R-L-C absorber
        elif P.get('CDQ'): s += f"RDQ b1 xdq {P['RDQ']}\nCDQ xdq 0 {P['CDQ']}\n"     # optional shunt R-C damper at the Q1 base node
        if P.get('SNC'): s += f"RSN1 e1 xsn {P['SNR']}\nCSN1 xsn 0 {P['SNC']}\n"     # optional R-C snubber from the Q1 emitter to ground
        qc = "vp"
        if P.get('LCQ'): s += f"LCQ cq1 cqb {P['LCQ']}\nCCQ cqb cqe {P.get('CCQ', 10e-9)}\nLCQE cqe 0 1n\nRCQ cqb vp {P.get('RCQ', 0) or 1e-3}\n"; qc = "cq1"
        s += f"XQ1 {qc} bq1 e1 {P['Q1']}\nRP4 e1 x4 {P['R4']}\n" + ("DQ1R bq1 e1 D1N4148\n" if P.get('DQ1') else "") + ch("PL3", "x4", "0", P); drv_in = "e1"
    else: drv_in = "b1"
    if P['DRV'] == 'PP':
        s += f"CP4 {drv_in} b2 {P.get('CIN', 0.01e-6)}\nCP5 {drv_in} b3 {P.get('CIN', 0.01e-6)}\n"
        s += "RP7 0 y7 2k\n" + ch("PL5", "y7", "b3", P) + f"RP6 b3 z6 {P['R6']}\nDCR1 z6 b2 D1N456A\n" + ch("PL4", "b2", "w5", P) + "RP5 w5 vp 2k\n"
        rs = P.get('RSPP', 0) or 1e-3; s += f"RSB2 b2 bq2 {rs}\nRSB3 b3 bq3 {rs}\n"
        s += f"XQ2 vp bq2 e2 {P['Q2']}\nXQ3 0 bq3 e3 {P['Q3']}\nRP8 e2 o {P['REPP']}\nRP9 e3 o {P['REPP']}\n"
        if P.get('DQ23'): s += "DQ2R bq2 e2 D1N4148\nDQ3R e3 bq3 D1N4148\n"     # optional reverse B-E clamps on the drivers (D103, D104)
    else:   # class-A NPN follower: base at about half the supply, emitter load = resistor + choke to the negative rail
        s += f"CP5 {drv_in} b3 {P.get('CIN', 0.01e-6)}\nRP7 0 y7 {P.get('RSA', 2e3)}\n" + ch("PL5", "y7", "b3", P) + ch("PL4", "b3", "w5", P) + f"RP5 w5 vp {P.get('RSB', 2e3)}\n"
        s += f"XQ3 0 b3 e3 {P['Q3']}\nRP9 e3 o {P['REPP']}\nRSE e3 xse {P['RSE']}\n" + ch("PL6", "xse", "vp", P)
    if P.get('L6'): s += f"CP7 o o6 {P.get('CBUS', 0.1e-6)}\nL6 o6 bus0 {P['L6']}\nRL6P o6 bus0 20k\nRBLD bus0 0 1Meg\n"        # TMC L6 1.5 uH in series with the preamp output (A10735-6 parts list; 'may not be required')
    else: s += f"CP7 o bus0 {P.get('CBUS', 0.1e-6)}\nRBLD bus0 0 1Meg\n" + (f"RCORE {tin} 0 {P['RCORE']}\n" if P.get('RCORE') else "")
    for m in range(1, P['NMOD'] + 1):
        if P.get('RDIST'):      # TMC main chassis R1 / R2 (12 ohm): preamp output feeds two halves of the distribution line through its own resistor each
            half = "dA" if m <= P['NMOD']//2 else "dB"
            if m in (1, P['NMOD']//2 + 1): s += f"RD{half} bus0 {half} {P['RDIST']}\nLW{half} {half} {half}w {P.get('LDW', 30e-9)}\n"
            s += f"LBU{m} {half}w bus{m} {P['LBUS']}\n"
        else: s += f"LBU{m} bus0 bus{m} {P['LBUS']}\n"
        s += "" + ch(f"M{m}L1", "vm", f"vm{m}", P) + f"CM{m}1 vm{m} 0 0.1u\n"
        for j in (1, 2):
            i = 2*(m - 1) + j; b, e = f"bo{i}", f"eo{i}"
            st = f"RI{i} ri{i} {b} {P['RSTOP']}\n" if not P.get('FB') else f"RI{i} ri{i} fb{i} {P['RSTOP']}\n" + bead(f"FB{i}", f"fb{i}", b, P['FB'])
            s += f"CI{i} bus{m} ri{i} {P.get('CIB', 0.047e-6)}\n" + st + f"RBA{i} {b} vm{m} {P['RBA']:.1f}\nRBB{i} {b} 0 {P['RBB']:.1f}\nXQO{i} 0 {b} {e} {P['QO']}\n" + (f"DBE{i} {e} {b} D1N4148\n" if P.get('DBE') else "")
            s += f"RE{i} {e} k{i} {P['RE']:.2f}\n" + ch(f"LE{i}", f"k{i}", f"vm{m}", P, P.get('LEM', P['LCH'])) + f"RO{i} {e} oo{i} {P['RO']}\nCO{i} oo{i} p{i} {P.get('COUT', 0.1e-6)}\nCJ{i} p{i} 0 2p\n"
            if i > 1: s += f"CJX{i} p{i-1} p{i} {P['CJACK']}\n"
    return s
def bead(n, a, b, fb):
    """Ferrite bead as an R-L ladder: list of (R, L) sections in series, each R in parallel with its L (a Foster form fitted to the maker's R and X curves), plus a parallel capacitance."""
    s = ""; nodes = [a] + [f"{n}_{k}" for k in range(1, len(fb['RL']))] + [b]
    for k, (R, L) in enumerate(fb['RL']): s += f"R{n}{k} {nodes[k]} {nodes[k+1]} {R}\nL{n}{k} {nodes[k]} {nodes[k+1]} {L}\n"
    return s + f"C{n}P {a} {b} {fb.get('C', 0.5e-12)}\n"
tmc.net = net        # tmc.ac / tmc.noise / tmc.twotone build their netlists through tmc.net
def op(P):
    nodes = ["b1", "o", "bo1", "eo1", "b3", "e3"] + (["e1"] if P['DRV'] in ('PP', 'SE') else []) + (["b2", "e2"] if P['DRV'] == 'PP' else [])
    d = run(net(P) + tmc.terms(P), "op", " ".join(f"v({x})" for x in nodes) + " i(VSUP)")
    return dict(zip(nodes + ["isup"], [float(x) for x in d[0, 1:]]))
def currents(P, o):
    VS = P['VS']; r = dict(io_mA=(o['eo1'] + VS)/P['RE']*1e3, vce_out=-o['eo1'], isup_mA=abs(o['isup'])*1e3)
    if 'e1' in o: r['iq1_mA'] = -o['e1']/P['R4']*1e3; r['vce_q1'] = o['e1'] + VS
    if P['DRV'] == 'PP': r['iqpp_mA'] = max(o['e3'] - o['e2'], 0)/(2*P['REPP'])*1e3; r['vce_q3'] = -o['e3']; r['vce_q2'] = o['e2'] + VS
    else: r['ise_mA'] = (o['e3'] + VS)/P['RSE']*1e3; r['vce_q3'] = -o['e3']
    return r
def refine(P):
    """Adjust RE, R4 and R6 (or RSE and the class-A base divider) until the simulated operating point meets the requested currents."""
    P = bias(P); VS = P['VS']
    vb1 = -VS*3/11.2; P['R4'] = (-(vb1 + 0.72))/P['IQ1']
    if P['DRV'] != 'PP':     # class-A driver: base at -VS/2, divider current 3 mA
        vb3 = -VS/2; P['RSA'] = -vb3/3e-3; P['RSB'] = (vb3 + VS)/3e-3 - 0; P['RSE'] = (VS/2 - 0.75)/P['ISE']
    for it in range(4):
        o = op(P); c = currents(P, o)
        P['RE'] *= c['io_mA']/(P['IO']*1e3)
        if P['DRV'] in ('PP', 'SE'): P['R4'] *= c['iq1_mA']/(P['IQ1']*1e3)
        if P['DRV'] != 'PP': P['RSE'] *= c['ise_mA']/(P['ISE']*1e3)
    if P['DRV'] == 'PP':     # R6 by bisection on the push-pull quiescent current (monotonic in R6)
        lo, hi = 10.0, 3000.0
        for it in range(18):
            P['R6'] = np.sqrt(lo*hi); c = currents(P, op(P))
            if c['iqpp_mA'] > P['IQPP']*1e3: hi = P['R6']
            else: lo = P['R6']
        for it in range(2): o = op(P); c = currents(P, o); P['RE'] *= c['io_mA']/(P['IO']*1e3)
    o = op(P); P['_dc'] = currents(P, o); return P
# ---------- thermal: device dissipation and junction temperature estimates ----------
RTH = dict(Q3866=dict(jc=35.0, ja=175.0), Q5160=dict(jc=35.0, ja=175.0))     # 2N3866 / 2N5160 TO-39: 5 W at Tc 25 C and 1 W at Ta 25 C to Tj 200 C (data sheets) -> 35 and 175 K/W
def thermal(P, r, rth_sa=None, t_in=45.0):
    """Dissipation per device and junction temperature at an internal enclosure air temperature t_in, with no heatsink or with a clip-on fin of rth_sa (K/W) and 1 K/W for the interface."""
    d = P['_dc']; out = {}
    pd = dict(out=d['io_mA']*1e-3*d['vce_out'], q1=d.get('iq1_mA', 0)*1e-3*d.get('vce_q1', 0))
    if P['DRV'] == 'PP': pd['q2'] = d['iqpp_mA']*1e-3*d['vce_q2']; pd['q3'] = d['iqpp_mA']*1e-3*d['vce_q3']
    else: pd['q3'] = d['ise_mA']*1e-3*d['vce_q3']
    for k, p in pd.items():
        rj = RTH['Q3866']; th = rj['ja'] if rth_sa is None else rj['jc'] + 1.0 + rth_sa
        out[k] = dict(P_W=p, Tj_C=t_in + p*th)
    out['re_W'] = (d['io_mA']*1e-3)**2*P['RE']; out['total_W'] = d['isup_mA']*1e-3*P['VS']
    return out
# ---------- performance ----------
def perf(P, full=False):
    P = refine(P); r = dict(dc=P['_dc'], bias={k: P[k] for k in ('RE', 'R4', 'R6', 'RSE', 'RBA', 'RBB') if k in P})
    try: r['ac'] = tmc.ac(P)
    except Exception as e: r['ac_error'] = str(e)[-200:]
    try: r['nf'] = tmc.noise(P)
    except Exception as e: r['nf_error'] = str(e)[-200:]
    for f in (7e6, 28e6):
        for pin in ((0.0, 5.0) if full else (0.0,)):
            key = f"tt_{f/1e6:g}" + ("" if pin == 0.0 else "_p5")
            try: r[key] = tmc.twotone(P, f, pin=pin)
            except Exception as e: r[key] = dict(error=str(e)[-200:])
    r['thermal_bare'] = thermal(P, r); r['thermal_fin'] = thermal(P, r, rth_sa=40.0)
    return r, P
def show(name, r):
    d = r['dc']; a = r.get('ac', {}); s = f"{name[:44]:44s} Io {d['io_mA']:.0f} Vce {d['vce_out']:.1f}"
    s += (f" Iqpp {d['iqpp_mA']:.0f}" if 'iqpp_mA' in d else f" Ise {d.get('ise_mA', 0):.0f}") + f" Isup {d['isup_mA']:.0f} mA"
    if a: s += f" | g7/30 {a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl {a['flat_0p1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} pk {a['gain_peak_above_band']:+.1f}@{a['f_peak_MHz']:.0f}"
    if 'nf' in r: s += f" | NF {r['nf'][0]:.1f}/{r['nf'][1]:.1f}/{r['nf'][2]:.1f}"
    for k in ('tt_7', 'tt_28'):
        t = r.get(k, {}); s += f" | {k[3:]}: " + (t['error'][-40:] if 'error' in t else f"IIP3 {t['iip3']:.1f} IIP2 {t['iip2']:.0f}")
    th = r['thermal_bare']; s += f" | Pout {th['out']['P_W']:.2f} W Tj bare {th['out']['Tj_C']:.0f} fin {r['thermal_fin']['out']['Tj_C']:.0f}"
    print(s, flush=True)
def _p(a):
    n, k = a[0], a[1]; full = a[2] if len(a) > 2 else False; P = dict(D); P.update(k)
    try: r, P = perf(P, full)
    except Exception as e: return dict(case=n, error=str(e)[-300:])
    r['case'] = n; r['P'] = {x: (y if not isinstance(y, str) or len(y) < 200 else '(library text)') for x, y in P.items() if x != '_dc'}; return r
def go(ex, part, cases):
    R = list(ex.map(_p, cases)); json.dump(R, open(os.path.join(HERE, f"results_tmc2_{part}.json"), "w"), indent=1, default=float)
    for r in R: print(r['case'], "ERROR", r['error']) if 'error' in r else show(r['case'], r)
    return R
# ---------- parts ----------
VOLTS = (15.0, 18.0, 20.0, 24.0, 27.0)
def part_volts(ex):
    """Candidates 1 and 2 and the voltage study: TMC push-pull driver, eight 2N3866 followers, bias optimised independently at each supply.
    At each voltage: output-follower current 45 / 62 / 75 mA, and the follower's Vce either half the supply or the supply less 4 V (emitter resistor takes the rest)."""
    c = []
    for V in VOLTS:
        for io in (0.045, 0.062, 0.075):
            for split in ("half", "high"):
                vce = V/2 if split == "half" else V - 4.0
                c.append((f"PP {V:.0f} V, Io {io*1e3:.0f} mA, Vce {vce:.1f}", dict(VS=V, IO=io, VCEO=vce)))
    go(ex, "volts", c)
def part_topo(ex):
    """Controlled comparison of the driver topology at equal supply voltage and equal standing currents (the output stage identical in every case)."""
    c = []
    for V, vce in ((24.0, 12.0), (18.0, 9.0)):
        for iq in (0.039, 0.060):
            c += [(f"{V:.0f} V PP  Iq {iq*1e3:.0f}", dict(VS=V, VCEO=vce, DRV='PP', IQPP=iq)),
                  (f"{V:.0f} V SE  Ise {iq*1e3:.0f} (with PNP buffer)", dict(VS=V, VCEO=vce, DRV='SE', ISE=iq)),
                  (f"{V:.0f} V DIR Ise {iq*1e3:.0f} (no PNP buffer, E.3-type)", dict(VS=V, VCEO=vce, DRV='DIR', ISE=iq))]
        c += [(f"{V:.0f} V SE  Ise {(iq+0.019)*1e3:.0f} (= PP total driver current)", dict(VS=V, VCEO=vce, DRV='SE', ISE=0.058)),
              (f"{V:.0f} V DIR Ise 77 (= PP total driver current incl. Q1)", dict(VS=V, VCEO=vce, DRV='DIR', ISE=0.077))]
    go(ex, "topo", c)
def part_cand(ex):
    """E.4 candidates 1-3 with the stability fix (220 ohm Q1 base stopper), full two-tone at 0 and +5 dBm per tone."""
    LMX = dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')
    c = [("C1 TMC original 27 V as reconstructed (no Q1 stopper)", dict(VS=27.0, VCEO=13.5), True),
         ("C3 27 V TMC bias + Q1 stopper 220", dict(VS=27.0, VCEO=13.5, RSQ1=220.0), True),
         ("C2 24 V, Io 62, Vce 12, Q1 stopper 220", dict(VS=24.0, VCEO=12.0, RSQ1=220.0), True),
         ("C2 24 V, Io 45, Vce 12, Q1 stopper 220", dict(VS=24.0, VCEO=12.0, IO=0.045, RSQ1=220.0), True),
         ("C2 24 V, Io 45, Vce 12, Q1 stopper 220, 2N3866 limits", dict(VS=24.0, VCEO=12.0, IO=0.045, RSQ1=220.0, **LMX), True),
         ("18 V, Io 45, Vce 14, Q1 stopper 220", dict(VS=18.0, VCEO=14.0, IO=0.045, RSQ1=220.0), True)]
    go(ex, "cand", c)
def part_cand2(ex):
    """Frequency-selective Q1 damping: 220 ohm in parallel with a small inductor (shorts the resistor's noise in band, damps above it)."""
    c = [(f"24 V, Io 45, Q1 220 || {L*1e9:.0f} nH", dict(VS=24.0, VCEO=12.0, IO=0.045, RSQ1=220.0, LSQ1=L), True) for L in (150e-9, 330e-9)]
    c += [("27 V TMC bias, Q1 220 || 330 nH", dict(VS=27.0, VCEO=13.5, RSQ1=220.0, LSQ1=330e-9), True)]
    go(ex, "cand2", c)
def part_cand3(ex):
    c = [("24 V, Io 45, Q1 47 + emitter snubber 47R+47p", dict(VS=24.0, VCEO=12.0, IO=0.045, RSQ1=47.0, SNR=47.0, SNC=47e-12), True),
         ("24 V, Io 45, emitter snubber 22R+100p only", dict(VS=24.0, VCEO=12.0, IO=0.045, SNR=22.0, SNC=100e-12), True)]
    go(ex, "cand3", c)
def part_cand4(ex):
    c = [("24 V, Io 45, input diplexer 100 MHz, no Q1 stopper", dict(VS=24.0, VCEO=12.0, IO=0.045, DPX=100e6), True),
         ("24 V, Io 45, input diplexer 100 MHz + Q1 stopper 47", dict(VS=24.0, VCEO=12.0, IO=0.045, DPX=100e6, RSQ1=47.0), True)]
    go(ex, "cand4", c)
if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in sys.argv[1:]: print("====", p, flush=True); globals()["part_" + p](ex)
