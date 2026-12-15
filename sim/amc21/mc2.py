#!/usr/bin/env python3
"""Round 2: 12 V AMC-21-architecture multicoupler with a BFQ19S-class NPN, real current sinks,
board parasitics, and stability checks. All-NPN (no fast PNP is in production).
Models are approximate; see README."""
import subprocess, numpy as np, json, os, re, tempfile, copy
from amc import run, MODELS as OLD_MODELS
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = OLD_MODELS + """
* BFQ19S-class NPN (fT ~5.5 GHz, 120 mA, SOT-89), approximate, with package parasitics
.model QBFQ19I NPN(IS=2e-16 BF=110 VAF=35 IKF=0.35 ISE=3e-14 NE=1.8 BR=10 RB=4 RBM=1.5 IRB=0.05 RE=0.35 RC=1.0 CJE=4.2p VJE=0.8 MJE=0.4 CJC=1.6p VJC=0.7 MJC=0.35 XCJC=0.3 TF=24p XTF=8 ITF=0.4 VTF=3 TR=2n XTB=1.5)
.subckt QBFQ19 c b e
LB b bi 0.8n
LE e ei 0.6n
LC c ci 0.6n
CCE ci ei 0.2p
CCB ci bi 0.1p
Q1 ci bi ei QBFQ19I
.ends
.subckt Q3866P c b e
LB b bi 3n
LE e ei 3n
LC c ci 2n
Q1 ci bi ei Q3866
.ends
.model Q4401 NPN(Is=26.03f Xti=3 Eg=1.11 Vaf=90.7 Bf=4.292K Ne=1.244 Ise=26.03f Ikf=.2061 Xtb=1.5 Br=1.01 Nc=2 Isc=0 Ikr=0 Rc=.5 Cjc=11.01p Mjc=.3763 Vjc=.75 Fc=.5 Cje=24.07p Mje=.3641 Vje=.75 Tr=233.7n Tf=466.5p Itf=0 Vtf=0 Xtf=0 Rb=10)
"""
BASE = dict(N=8, VCC=12, Q='QBFQ19', RT=220, RQA=4.7e3, RQB=5.6e3, RS1=33, REQ1=390, RS2=22,
            IDRV=0.040, IPORT=0.032, SINK='real', VREF=1.8, RBUS=2.2, RI=100, RBA=3.3e3, RBB=4.7e3,
            RO=47, PAR=True, RCW=0, LBUS=8e-9, CADJ=0.03e-12, RV=4.7, TLP=1e-3, LLEAK=30e-9,
            RSEP=33, RSED=27,            # sink emitter resistors as fitted (R115.., R8)
            REF='real', RREF=1.5e3,        # R12 + red LED D9 reference, loaded by all nine sink bases
            RAIL='real')                 # regulator output impedance, C20-C23 and the VCC rail trace

# ---- revision C hardware-correspondence models. Every number in this block is an ASSUMPTION, not a measurement.
RELAY = dict(RC=0.05, LC=4e-9, COPEN=1e-12, CNODE=2e-12)   # closed contact 50 mohm + 4 nH; open contact 1 pF; 2 pF of pad/trace per switched node
LED_IS, LED_N, LED_RS = 1.08e-18, 1.9, 8.0                  # red 3 mm LED: 2.0 V at 20 mA, about 1.81 V at 5 mA (typical datasheet curve); EG set for about -2 mV/K
RAIL_R, RAIL_L = 0.164e-3, 0.45e-9                          # per mm of 1.5 mm, 70 um (2 oz) trace over the ground plane; L is an estimate
RAIL_X = [('s', 5.5), (1, 16.6), (2, 41.6), (3, 66.6), (4, 91.6), (5, 116.6), ('d', 124.0), (6, 141.6), (7, 166.6), (8, 191.6), ('e', 220.4)]

def supply(P):
    """Returns (netlist, tap) where tap[k] is the VCC node for port k (1..N), 'd' (followers), 's' (rail start: reference)."""
    N = P['N']
    if P.get('RAIL', 'ideal') != 'real':
        return f"VCC vcc 0 {P['VCC']}\n", {k: 'vcc' for k in ['s', 'd', 'e'] + list(range(1, N + 1))}
    # SUPPLY-IMPEDANCE MODEL ONLY: an ideal source behind 60 mohm (the LM2940's 120 Hz output impedance) + 5 uH (assumed), then C20 with its
    # damping resistor R24, C21-C23 and the rail trace. It says how much the rail couples the stages. It contains no error amplifier or pass
    # device and therefore says NOTHING about whether the real regulator's feedback loop is stable; that is a bench measurement.
    s = f"VCC vreg 0 {P['VCC']}\nRRLG vreg vrx 0.06\nLRLG vrx vcc 5u\nRZLG vrx vcc 100\n"
    s += f"RD20 vcc c20p {P.get('RD20', 0.33)}\nCZ20 c20p z20a 47u\nRZ20 z20a z20b {P.get('ESR', 0.15)}\nLZ20 z20b 0 5n\nRZP20 z20b 0 20\nCZ21 vcc z21a 100n\nRZ21 z21a z21b 0.05\nLZ21 z21b 0 3n\nRZP21 z21b 0 20\n"
    tap = {}; prev, px = 'vcc', 5.5 - 68.6                    # 68.6 mm of trace from the regulator to the start of the port rail
    for k, x in RAIL_X:
        if isinstance(k, int) and k > N: continue
        n = f"vl{k}"; d = x - px
        s += f"RRL{k} {prev} vm{k} {RAIL_R*d:.5f}\nLRL{k} vm{k} {n} {RAIL_L*d:.4g}\nRZL{k} vm{k} {n} 100\n"
        tap[k] = n; prev, px = n, x
    s += f"RD22 {prev} c22p {P.get('RD22', 0.33)}\nCZ22 c22p z22a 47u\nRZ22 z22a z22b {P.get('ESR', 0.15)}\nLZ22 z22b 0 5n\nRZP22 z22b 0 20\nCZ23 {prev} z23a 100n\nRZ23 z23a z23b 0.05\nLZ23 z23b 0 3n\nRZP23 z23b 0 20\n"
    return s, tap

def reference(P, vnode):
    if P.get('REF', 'ideal') != 'real':
        return f"VREFS vr0 0 {P['VREF']}\nRVR vr0 vref 10\n"
    isat = LED_IS*np.exp(-P.get('DVLED', 0.0)/(LED_N*0.025852))
    return f".model DLED D(IS={isat:.4g} N={LED_N} RS={LED_RS} CJO=20p EG=2.2 XTI=3)\nRREF {vnode} vref {P['RREF']}\nDREF vref 0 DLED\n"

def _closed(name, a, b): return f"RK{name} {a} k{name} {RELAY['RC']}\nLK{name} k{name} {b} {RELAY['LC']}\n"
def _open(name, a, b): return f"CK{name} {a} {b} {RELAY['COPEN']}\n"
def switched(tag, a, b, body, engaged):
    """A network between {tag}i and {tag}o, switched in or bypassed by the two poles of one relay."""
    i, o, y = tag + 'i', tag + 'o', tag + 'y'
    s = body(i, o) + f"RZ{tag}i {i} 0 100Meg\nRZ{tag}o {o} 0 100Meg\nRZ{tag}y {y} 0 100Meg\nCKN{tag} {b} 0 {RELAY['CNODE']}\n"
    if engaged: return s + _closed(tag + '1', a, i) + _closed(tag + '2', o, b) + _open(tag + '3', a, y) + _open(tag + '4', y, b)
    return s + _closed(tag + '1', a, y) + _closed(tag + '2', y, b) + _open(tag + '3', a, i) + _open(tag + '4', o, b)

def sink(name, node, I, P, white_from=None):
    """current sink from `node` to ground"""
    if P['SINK'] == 'ideal':
        return f"I{name} {node} 0 DC {I}\nRZ{name} {node} 0 1Meg\n"
    rse = P['RSED'] if name == 'D' else P['RSEP']
    rb = 1000 if white_from else 100
    qm = 'Q4401V' if P.get('BF4401') else 'Q4401'
    s = f"QS{name} {node} sb{name} se{name} {qm}\nRSE{name} se{name} 0 {rse:.2f}\nRSB{name} sb{name} vref {rb}\n"
    if white_from:
        s += f"CW{name} {white_from} sw{name} 10n\nRWS{name} sw{name} sb{name} {P.get('RWS', 0.01)}\n"
    return s

def frontend(P):
    """Input network between the selected antenna jack (in) and T1 primary (tp), revision C order:
    GDT -> K1 antenna select -> K2 10 dB pad -> diode clamp -> K3 band-stop -> K4 high-pass -> fixed low-pass.
    FE keys: att, bsf, hpf (1 = relay energized, network in circuit); clamp = 'after' (rev C) or 'before' (rev B) the pad."""
    fe = P.get('FE')
    if fe is None:
        return "RLINK in tp 1m\n"
    s = ".model D4148 D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=20n BV=100 IBV=100u)\nCGDT in 0 1p\n"
    s += _closed('A', 'in', 'na') + "CKAB na antb 1p\nRZB antb 0 25\n"          # K1: selected jack; the other jack (terminated) through the open contact
    # rev E.1: K5 (power-off bypass, energized) and K7 (antenna disconnect, energized) in series; their open contacts look into the grounded bypass line and ground
    s += _closed('B5', 'na', 'nb') + "CKB5 na 0 1p\nCKNB5 nb 0 2p\n" + _closed('B7', 'nb', 'n0') + "CKB7 n0 0 1p\nCKNB7 n0 0 2p\n"
    PAD = dict(RPI1=200, RPI2=180, RPS1=160, RPS2=130, RPO1=200, RPO2=180); PAD.update(P.get("PADV", {}))
    def pad(i, o):      # 10 dB pi pad, rev E.1: 200 || 180, 160 || 130, 200 || 180 (1 W parts)
        return f"RPI1 {i} 0 {PAD['RPI1']}\nRPI2 {i} 0 {PAD['RPI2']}\nRPS1 {i} {o} {PAD['RPS1']}\nRPS2 {i} {o} {PAD['RPS2']}\nRPO1 {o} 0 {PAD['RPO1']}\nRPO2 {o} 0 {PAD['RPO2']}\n"
    def bsf(i, o):      # AM broadcast band-stop
        return f"LS1 {i} sx1 15u\nRS1x sx1 s1 0.8\nCS1 {i} s1 3.3n\nLS2 s1 sx2 4.7u\nRS2x sx2 sx3 0.4\nCS2 sx3 0 5.6n\nLS3 s1 sx4 10u\nRS3x sx4 {o} 0.8\nCS3 s1 {o} 1.5n\n"
    def hpf(i, o):      # 2 MHz high-pass
        return f"CH1 {i} h1 1.5n\nLH1 h1 hx1 3.3u\nRH1 hx1 0 0.4\nCH2 h1 h2 910p\nLH2 h2 hx2 3.3u\nRH2 hx2 0 0.4\nCH3 h2 {o} 1.5n\n"
    s += switched('at', 'n0', 'n1', pad, fe.get('att'))
    cn = 'n1' if fe.get('clamp', 'after') == 'after' else 'n0'
    s += f"RKD {cn} dcl 1m\n"                                                  # current-sense link for the clamp
    for k in range(4):   # two strings of four 1N4148, one each way
        s += f"DPA{k} {'dcl' if k==0 else 'pa%d'%k} {'pa%d'%(k+1) if k<3 else 'cls'} D4148\nDPB{k} {'0' if k==0 else 'pb%d'%k} {'pb%d'%(k+1) if k<3 else 'dcl'} D4148\n"
    s += "RCS cls 0 27\nDCS cls 0 D4148\nROV cls ovs 10k\nCOV ovs 0 47n\n"                                                     # overload sense resistor in string A's ground leg
    s += switched('bs', 'n1', 'n2', bsf, fe.get('bsf'))
    s += switched('hp', 'n2', 'n3', hpf, fe.get('hpf'))
    n = 'n3'
    # fixed low-pass (Build A values)
    s += f"CF1 {n} 0 43p\nLF1 {n} fx1 220n\nRF1 fx1 f2 1.0\nCF2 f2 0 100p\nLF2 f2 fx2 270n\nRF2 fx2 f3 1.3\nCF3 f3 0 100p\nLF3 f3 fx3 220n\nRF3 fx3 tp 1.0\nCF4 tp 0 43p\n"
    return s

def dbe(P):
    """Base-emitter protection diodes D26 (Q1) and D27 (Q2). LDB adds the inductance of the tracks that reach them, for the stability screen only."""
    if P.get('NODBE'): return ''
    l = P.get('LDB')
    if not l: return "DBE1 e1q b1c D4148P\nDBE2 e2q e1q D4148P\n"
    return f"DBE1 e1q xd1 D4148P\nLDB1 xd1 b1c {l}\nRDB1 xd1 b1c 3k\nDBE2 e2q xd2 D4148P\nLDB2 xd2 e1q {l}\nRDB2 xd2 e1q 3k\n"

def build(P):
    N = P['N']; half = N//2; par = P['PAR']; Q = P['Q']
    k = np.sqrt(1 - P['LLEAK']/P['TLP']) if par else 0.9999999
    sup, vtap = supply(P)
    s = MODELS + (f".options temp={P['TEMP']}\n" if 'TEMP' in P else "")
    if P.get('BF4401'):   # plain Gummel-Poon 2N4401 with an explicit current gain, for the tolerance runs
        s += f".model Q4401V NPN(IS=26.03f BF={P['BF4401']} VAF=90.7 IKF=0.3 BR=1.01 RB=10 RC=0.5 CJC=11.01p MJC=.3763 VJC=.75 CJE=24.07p MJE=.3641 VJE=.75 TR=233.7n TF=466.5p XTB=1.5)\n"
    s += ".model D4148P D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=6n BV=100 IBV=100u)\n"      # rev E.1: base-emitter protection diodes on Q1 and Q2
    s += "\n" + sup + reference(P, vtap['s']) + frontend(P) + f"""CVR vref 0 10u
LP tp 0 {P['TLP']}
LSEC s 0 {4*P['TLP']}
KT LP LSEC {k:.9f}
RT s 0 {P['RT']}
CC1 s b1c 1u
RQ1A b1c vcd {P['RQA']}
RQ1B b1c 0 {P['RQB']}
RS1 b1c b1q {P['RS1']}
XQ1 vcd b1q e1q {Q}
RE1Q e1q 0 {P['REQ1']}
RS2 e1q b2q {P['RS2']}
XQ2 vcd b2q e2q {Q}
""" + dbe(P) + f"""RVD {vtap['d']} vcd {P['RV']}
CVD vcd 0 100n
C7 e2q bus 2.2u
RBLD bus 0 1Meg
RB1 bus ja {P['RBUS']}
RB2 bus jb {P['RBUS']}
LCA ja ta0 {P.get('LCARD', 1e-12)}
LCB jb tb0 {P.get('LCARD', 1e-12)}
""" + sink('D', 'e2q', P['IDRV'], P)
    if par:
        s += "CT1 tp s 4p\nCT2 s 0 3p\n"
    for i in range(1, N+1):
        h, j = ('a', i) if i <= half else ('b', i-half)
        prev, tap = f"t{h}{j-1}", f"t{h}{j}"
        if par:
            s += f"LBS{i} {prev} {tap} {P['LBUS']}\nCBS{i} {tap} 0 0.8p\n"
        else:
            s += f"RBS{i} {prev} {tap} 1m\n"
        col = f"vc{i}"
        s += f"""
CI{i} {tap} pi{i} 220n
RI{i} pi{i} b{i} {P['RI']}
RBA{i} b{i} {vtap[i]} {P['RBA']}
RBB{i} b{i} 0 {P['RBB']}
RV{i} {vtap[i]} vr{i} {P['RV']}
CV{i} vr{i} 0 100n
"""
        if P['RCW']:
            s += f"RCW{i} vr{i} {col} {P['RCW']}\n"
        else:
            s += f"RCW{i} vr{i} {col} 1m\n"
        s += f"CES{i} e{i} 0 0.5p\nXQP{i} {col} b{i} e{i} {Q}\n" + sink(f"P{i}", f"e{i}", P['IPORT'], P, white_from=(col if P['RCW'] else None))
        if par:
            if i == 1:    # rev E.1: OUT 1 reaches its jack through K6 (energized); the open contact looks into the grounded bypass line
                s += f"RO1 e1 ol1 {P['RO']}\nLO1 ol1 oc1 3n\nCO1 oc1 p1a 1u\n" + _closed('K6', 'p1a', 'p1') + "CKK6 p1 0 1p\nCPC1 p1 0 2p\n"
            else:
                s += f"RO{i} e{i} ol{i} {P['RO']}\nLO{i} ol{i} oc{i} 3n\nCO{i} oc{i} p{i} 1u\nCPC{i} p{i} 0 2p\n"
            if i > 1:
                s += f"CADJ{i} p{i-1} p{i} {P['CADJ']}\n"
        else:
            s += f"RO{i} e{i} oc{i} {P['RO']}\nCO{i} oc{i} p{i} 1u\n"
    return s

def terms(N, skip=(), R=50):
    return "".join(f"RL{i} p{i} 0 {R}\n" for i in range(1, N+1) if i not in skip)

def op(P):
    out = run("* op\n" + build(P) + "VS src 0 0\nRS src in 50\n" + terms(P['N']) + ".control\nop\nprint all\n.endc\n.end\n")
    d = {}
    for m in re.finditer(r"^([\w#\[\]\.]+)\s*=\s*([-+0-9.eE]+)", out, re.M):
        d[m.group(1).lower()] = float(m.group(2))
    return d

def acs(net, freqs, meas):
    fl = " ".join(f"{f:g}" for f in freqs)
    out = run(net + f"\n.control\nforeach f {fl}\n  ac lin 1 $f $f\n  print frequency {meas}\nend\n.endc\n.end\n")
    vals = []
    for fr, body in re.findall(r"frequency = ([-+0-9.eE]+)(.*?)(?=frequency =|\Z)", out, re.S):
        vals.append([complex(float(a), float(b or 0)) for a, b in re.findall(r"=\s*([-+0-9.eE]+),?\s*([-+0-9.eE]+)?", body)])
    return vals

def ac(P, freqs):
    N = P['N']; r = {}
    v = acs("* ac\n" + build(P) + "VS src 0 AC 2\nRS src in 50\n" + terms(N), freqs, "v(p1) v(in)")
    r['gain_dB'] = [20*np.log10(abs(x[0])) for x in v]
    r['s11_dB'] = [20*np.log10(abs(x[1]-1)+1e-12) for x in v]
    v = acs("* iso\n" + build(P) + "RS in 0 50\nVS src 0 AC 2\nRG src p1 50\n" + terms(N, skip=(1,)), freqs, f"v(p2) v(p{N}) v(in) v(p1)")
    r['iso_adj_dB'] = [-20*np.log10(abs(x[0])) for x in v]
    r['iso_far_dB'] = [-20*np.log10(abs(x[1])) for x in v]
    r['iso_out_in_dB'] = [-20*np.log10(abs(x[2])) for x in v]
    r['s22_dB'] = [20*np.log10(abs(x[3]-1)+1e-12) for x in v]
    return r

def noise(P, freqs):
    nf = []
    for f in freqs:
        out = run("* noise\n" + build(P) + "VS src 0 AC 1\nRS src in 50\n" + terms(P['N']) +
                  f".control\nnoise v(p1) VS dec 1 {f:g} {f*10:g}\nsetplot noise1\nprint inoise_spectrum\n.endc\n.end\n")
        m = re.search(r"^0\s+[-+0-9.eE]+\s+([-+0-9.eE]+)", out, re.M)
        nf.append(10*np.log10(float(m.group(1))**2/(4*1.380649e-23*290*50)))
    return nf

# Transient solver settings. With the rail model of revision D the transient stops at its first step ("timestep too small" in a BFQ19S instance)
# unless every node has a little capacitance to ground. cshunt adds 1 fF per node: a numerical aid, far below any real stray.
# Results with 1 fF and 0.1 fF agree (see results_e1_lin.json, "cshunt_check").
TRAN_OPT = ".options reltol=1e-6 abstol=1e-13 vntol=1e-9 method=gear maxord=2 cshunt=1e-15"
def twotone(P, f1, f2, pdbm, grid=200e3, node='p1'):
    vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2
    T = 1/grid; ts = 30e-6; nper = 4; dt = 0.25e-9 if f1 < 20e6 else 0.1e-9
    fn = f"/tmp/tt2_{os.getpid()}.txt"
    run("* tt\n" + build(P) + f"VS1 src m 0 SIN(0 {vpk} {f1})\nVS2 m 0 0 SIN(0 {vpk} {f2})\nRS src in 50\n" + terms(P['N']) +
        f"{TRAN_OPT}\n.control\ntran {dt} {ts+nper*T} {ts} {dt}\nlinearize v({node})\nset wr_singlescale\nset wr_vecnames\nwrdata {fn} v({node})\n.endc\n.end\n")
    d = np.loadtxt(fn, skiprows=1); os.remove(fn)
    n = int(round(nper*T/dt)); t = d[:n, 0]; v = d[:n, 1] - np.mean(d[:n, 1])
    amp = lambda f: 2*abs(np.mean(v*np.exp(-2j*np.pi*f*(t - t[0]))))
    dbm = lambda a: 10*np.log10(a**2/2/50/1e-3 + 1e-30)
    fund = dbm(amp(f1)); im3 = max(dbm(amp(2*f1-f2)), dbm(amp(2*f2-f1))); im2 = dbm(amp(f1+f2)); im2d = dbm(amp(f2-f1))
    return dict(pin=pdbm, fund=fund, im3=im3, im2_sum=im2, im2_diff=im2d, iip3=pdbm+(fund-im3)/2,
                iip2=pdbm+(fund-im2), iip2_diff=pdbm+(fund-im2d), oip3=fund+(fund-im3)/2)

def power(P):
    o = op(P); return P['VCC']*abs(o['vcc#branch']) + (P['VREF']*abs(o.get('vrefs#branch', 0)) if P.get('REF') != 'real' else 0), o

def quick(name, upd):
    try:
        return _quick(name, upd)
    except Exception as e:
        return f"{name:30s} FAILED: {str(e)[-200:]!r}"

def _quick(name, upd):
    P = copy.deepcopy(BASE); P.update(upd)
    pw, o = power(P)
    a = ac(P, [7e6, 30e6])
    t7 = twotone(P, 7.0e6, 7.2e6, 0); t28 = twotone(P, 28.0e6, 28.2e6, 0)
    return (f"{name:30s} {pw:4.1f} W  G {t7['fund']:5.2f} | 7M IIP3 {t7['iip3']:5.1f} IIP2 {t7['iip2']:5.1f}/{t7['iip2_diff']:5.1f} | "
            f"28M IIP3 {t28['iip3']:5.1f} IIP2 {t28['iip2']:5.1f}/{t28['iip2_diff']:5.1f} | iso adj {a['iso_adj_dB'][0]:5.1f}/{a['iso_adj_dB'][1]:5.1f} far {a['iso_far_dB'][1]:5.1f}")

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    cases = [
     ("3866 ideal sinks, no parasitics", dict(Q='Q3866P', SINK='ideal', PAR=False)),
     ("BFQ19 ideal sinks, no parasitics", dict(SINK='ideal', PAR=False)),
     ("BFQ19 real sinks, no parasitics", dict(PAR=False)),
     ("BFQ19 real sinks + parasitics", dict()),
     ("  same, port 45 mA", dict(IPORT=0.045)),
     ("  same, driver 80 mA", dict(IDRV=0.080)),
     ("  same, White ports Rc=33", dict(RCW=33)),
     ("  same, White ports Rc=68", dict(RCW=68)),
     ("  same, 3866 (TO-39)", dict(Q='Q3866P')),
    ]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(quick, *zip(*cases)): print(r, flush=True)
