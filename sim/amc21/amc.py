#!/usr/bin/env python3
"""AMC-21-architecture study: TMC AMC-21 as drawn (pub. 210308C figs 7.2/7.4) vs a cooler 12 V variant.
Transistor models are APPROXIMATE Gummel-Poon fits (datasheet fT/Cob/hFE class), so absolute
intercepts carry several dB of uncertainty; differences between variants are more trustworthy."""
import subprocess, numpy as np, json, sys, os, re, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = """
.model Q3866 NPN(IS=4e-14 BF=110 VAF=60 IKF=0.7 ISE=5e-14 NE=1.6 BR=5 RB=6 RE=0.25 RC=1.2 CJE=11p VJE=0.75 MJE=0.36 CJC=5.5p VJC=0.6 MJC=0.35 TF=0.19n XTF=4 ITF=0.5 VTF=6 TR=20n XTB=1.5)
.model Q5160 PNP(IS=5e-14 BF=70 VAF=45 IKF=0.6 ISE=8e-14 NE=1.7 BR=4 RB=7 RE=0.3 RC=1.5 CJE=14p VJE=0.75 MJE=0.36 CJC=7p VJC=0.6 MJC=0.35 TF=0.26n XTF=4 ITF=0.5 VTF=6 TR=25n XTB=1.5)
"""
def port_amc(i, bus):
    return f"""
CI{i} {bus} pi{i} 47n
RI{i} pi{i} b{i} 100
RBA{i} b{i} veef 4.7k
RBB{i} b{i} 0 3.3k
QP{i} 0 b{i} e{i} Q3866
RE{i} e{i} el{i} 220
LE{i} el{i} veef 220u
RO{i} e{i} oc{i} 47
CO{i} oc{i} p{i} 100n
"""
def port_cool(i, bus, P):
    return f"""
CI{i} {bus} pi{i} 220n
RI{i} pi{i} b{i} {P['RI']}
RBA{i} b{i} vcc {P['RBA']}
RBB{i} b{i} 0 {P['RBB']}
QP{i} vcc b{i} e{i} Q3866
{('IE%d e%d 0 DC %g\nRE%d e%d 0 100k' % (i,i,P['ISINK'],i,i)) if P.get('ISINK') else ('RE%d e%d 0 %g' % (i,i,P['RE']))}
RO{i} e{i} oc{i} {P['RO']}
CO{i} oc{i} p{i} 1u
"""
def core(variant, N=8, P=None):
    half = N//2
    if variant == 'amc':
        s = MODELS + """
VEE vee 0 -27
LS1 vee veef 33u
CS1 veef 0 100n
* T1 step-up, 8 dB voltage (1:2.5)
LP in 0 400u
LSEC s 0 2500u
KT LP LSEC 0.99997
R1 s 0 510
C3 s b1q 10n
R2 b1q veef 8.2k
R3 b1q 0 3k
Q1 veef b1q e1q Q5160
R4 e1q e1l 330
L3 e1l 0 220u
C4 e1q b2q 10n
C5 e1q b3q 10n
R5 veef b2l 2k
L4 b2l b2q 220u
VSP b3q b2q {VSP}
L5 b3q b3l 220u
R7 b3l 0 2k
Q2 veef b2q e2q Q5160
Q3 0 b3q e3q Q3866
R8 e2q o 7.5
R9 e3q o 7.5
C7 o bus 100n
RB1 bus busa 12
RB2 bus busb 12
RBLD bus 0 1Meg
"""
        for i in range(1, N+1):
            s += port_amc(i, 'busa' if i <= half else 'busb')
    else:
        s = MODELS + f"""
VCC vcc 0 {P['VCC']}
* T1 1:2 voltage step-up (bifilar autotransformer equivalent)
LP in 0 1m
LSEC s 0 4m
KT LP LSEC 0.999988
RT s 0 {P['RT']}
CC1 s b1q 1u
RQ1A b1q vcc {P['RQA']}
RQ1B b1q 0 {P['RQB']}
Q1 vcc b1q e1q Q3866
RE1Q e1q 0 {P['REQ1']}
Q2 vcc e1q e2q Q3866
{('IE2Q e2q 0 DC %g\nRE2Q e2q 0 100k' % P['ISINK2']) if P.get('ISINK2') else ('RE2Q e2q 0 %g' % P['REQ2'])}
C7 e2q bus 2.2u
RB1 bus busa {P['RBUS']}
RB2 bus busb {P['RBUS']}
RBLD bus 0 1Meg
"""
        for i in range(1, N+1):
            s += port_cool(i, 'busa' if i <= half else 'busb', P)
    return s

def run(net):
    with tempfile.NamedTemporaryFile('w', suffix='.cir', delete=False) as f:
        f.write(net); fn = f.name
    r = subprocess.run(['ngspice', '-b', fn], capture_output=True, text=True, timeout=1800)
    out = r.stdout + r.stderr
    if re.search(r"(singular matrix|timestep too small|unknown (model|parameter)|aborted|no such vector|bail out|Error on line|interrupted|already exists)", out, re.I):
        raise RuntimeError(out[-3000:])
    return out

def terms(N, skip=()):
    return "".join(f"RL{i} p{i} 0 50\n" for i in range(1, N+1) if i not in skip)

def op(variant, N, P, VSP=2.2):
    net = "* op\n" + core(variant, N, P).replace('{VSP}', str(VSP)) + "VS src 0 0\nRS src in 50\n" + terms(N) + """
.control
op
print all
.endc
.end
"""
    out = run(net); d = {}
    for m in re.finditer(r"^([\w#\[\]\.]+)\s*=\s*([-+0-9.eE]+)", out, re.M):
        d[m.group(1).lower()] = float(m.group(2))
    return d

def ac(variant, N, P, VSP, freqs):
    res = {}
    fl = " ".join(f"{f:g}" for f in freqs)
    def sweep(extra, meas):
        net = "* ac\n" + core(variant, N, P).replace('{VSP}', str(VSP)) + extra + f"""
.control
set wr_singlescale
foreach f {fl}
  ac lin 1 $f $f
  print frequency {meas}
end
.endc
.end
"""
        out = run(net); vals = []
        blocks = re.findall(r"frequency = ([-+0-9.eE]+)(.*?)(?=frequency =|\Z)", out, re.S)
        for fr, body in blocks:
            nums = re.findall(r"=\s*([-+0-9.eE]+),?\s*([-+0-9.eE]+)?", body)
            vals.append([complex(float(a), float(b or 0)) for a, b in nums])
        return vals
    # forward: 2 V emf behind 50 ohm -> S21 = v(p1); S11 = v(in)-1
    v = sweep("VS src 0 AC 2\nRS src in 50\n" + terms(N), "v(p1) v(in)")
    res['gain_dB'] = [20*np.log10(abs(x[0])) for x in v]
    res['s11_dB'] = [20*np.log10(abs(x[1]-1)+1e-12) for x in v]
    # isolation: drive port 1, read port 2 (same half) and port N (other half), and input
    v = sweep("RS in 0 50\nVS src 0 AC 2\nRG src p1 50\n" + terms(N, skip=(1,)), f"v(p2) v(p{N}) v(in) v(p1)")
    res['iso_same_dB'] = [-20*np.log10(abs(x[0])) for x in v]
    res['iso_other_dB'] = [-20*np.log10(abs(x[1])) for x in v]
    res['iso_out_in_dB'] = [-20*np.log10(abs(x[2])) for x in v]
    res['s22_dB'] = [20*np.log10(abs(x[3]-1)+1e-12) for x in v]
    return res

def noise(variant, N, P, VSP, freqs):
    nf = []
    for f in freqs:
        net = "* noise\n" + core(variant, N, P).replace('{VSP}', str(VSP)) + "VS src 0 AC 1\nRS src in 50\n" + terms(N) + f"""
.control
noise v(p1) VS dec 1 {f:g} {f*10:g}
setplot noise1
print inoise_spectrum
.endc
.end
"""
        out = run(net)
        m = re.search(r"^0\s+[-+0-9.eE]+\s+([-+0-9.eE]+)", out, re.M)
        vin2 = float(m.group(1))**2   # V^2/Hz referred to source emf
        nf.append(10*np.log10(vin2/(4*1.380649e-23*290*50)))
    return nf

def twotone(variant, N, P, VSP, f1, f2, pdbm, grid, node='p1'):
    vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2   # emf amplitude for available power pdbm
    T = 1/grid; tsettle = 30e-6; nper = 4; tstop = tsettle + nper*T; dt = 0.25e-9
    net = "* tt\n" + core(variant, N, P).replace('{VSP}', str(VSP)) + f"""VS1 src m 0 SIN(0 {vpk} {f1})
VS2 m 0 0 SIN(0 {vpk} {f2})
RS src in 50
""" + terms(N) + f"""
.options reltol=1e-6 abstol=1e-13 vntol=1e-9 chgtol=1e-16 method=gear maxord=2
.control
tran {dt} {tstop} {tsettle} {dt}
linearize v({node})
set wr_singlescale
set wr_vecnames
wrdata /tmp/tt_{variant}_{os.getpid()}.txt v({node})
.endc
.end
"""
    run(net)
    d = np.loadtxt(f'/tmp/tt_{variant}_{os.getpid()}.txt', skiprows=1)
    t, v = d[:, 0], d[:, 1]
    n = int(round(nper*T/dt)); t = t[:n]; v = v[:n] - np.mean(v[:n])
    def amp(f):
        return 2*abs(np.mean(v*np.exp(-2j*np.pi*f*(t - t[0]))))
    def dbm(a): return 10*np.log10(a**2/2/50/1e-3 + 1e-30)
    fund = dbm(amp(f1)); im3 = max(dbm(amp(2*f1-f2)), dbm(amp(2*f2-f1))); im2 = dbm(amp(f1+f2)); im2d = dbm(amp(f2-f1))
    g = fund - pdbm
    return dict(pin=pdbm, fund=fund, im3=im3, im2_sum=im2, im2_diff=im2d,
                iip3=pdbm + (fund-im3)/2, iip2=pdbm + (fund-im2), oip3=fund + (fund-im3)/2)

COOL = dict(VCC=12, RT=220, RQA=4.7e3, RQB=5.6e3, REQ1=390, REQ2=130, RBUS=12, RI=100, RBA=3.3e3, RBB=4.7e3, RE=180, RO=47)

def study(variant, N=8, P=None, tag=None):
    tag = tag or variant
    VSP = 2.2
    if variant == 'amc':
        lo, hi = 1.6, 3.2
        for _ in range(30):
            VSP = (lo+hi)/2
            o = op('amc', N, P, VSP)
            iq = abs(o.get('e3q', 0) - o.get('o', 0))/7.5
            if iq > 0.060: hi = VSP
            else: lo = VSP
    o = op(variant, N, P, VSP)
    isup = abs(o.get('vee#branch', o.get('vcc#branch', 0)))
    vs = 27 if variant == 'amc' else P['VCC']
    freqs = [1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 7e6, 14e6, 30e6, 40e6, 50e6]
    r = dict(tag=tag, N=N, supply_V=vs, supply_A=isup, power_W=vs*isup, freqs=freqs)
    r.update(ac(variant, N, P, VSP, freqs))
    r['nf_dB'] = noise(variant, N, P, VSP, [1e6, 7e6, 30e6])
    r['tt'] = [twotone(variant, N, P, VSP, 7.0e6, 7.2e6, p, 200e3) for p in (-10, 0)]
    r['tt28'] = [twotone(variant, N, P, VSP, 28.0e6, 28.2e6, 0, 200e3)]
    if variant == 'amc':
        r['iq_driver_mA'] = 1e3*abs(o['e3q'] - o['o'])/7.5
        r['i_port_mA'] = 1e3*abs(o['e1'] - o['veef'])/220
    else:
        r['i_port_mA'] = 1e3*o['e1']/P['RE']; r['i_q1_mA'] = 1e3*o['e1q']/P['REQ1']; r['i_q2_mA'] = 1e3*o['e2q']/P['REQ2']
    return r

if __name__ == '__main__':
    out = {}
    for v, P in (('amc', None), ('cool', COOL)):
        r = study(v, 8, P); out[v] = r
        print(json.dumps(r, indent=1, default=float))
    json.dump(out, open(os.path.join(HERE, 'results_v1.json'), 'w'), indent=1, default=float)
