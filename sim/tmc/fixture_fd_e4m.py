#!/usr/bin/env python3
"""E.4-M DA-02 frequency-dependent source fixture (MF-DA-FD). SIMULATION / ARITHMETIC - nothing built or measured.

1. Z_src: Thevenin impedance a DA-02 sees at its backplane connector in the ACCEPTED configuration (owner 2026-12-16 12:40):
   PA-01 on BP-01, DIN 41612 type 2C, 8 HP pitch (40.64 mm), 47 ohm push-pull base stoppers, other three DA-02 fitted, antenna jack
   terminated in 50 ohm. Computed for an outer slot (1) and an inner slot (2), OPT and REF, 10 kHz - 50 MHz.
2. Fit of a realisable two-element-plus model: R_s + L_s (series), checked against Z_src.
3. Fixture network: 50-ohm generator -> shunt R1 -> series R2 -> series L (+ estimated fixture strays) -> BUS pin, simulated and
   compared with Z_src (|error|), plus the simple resistive fixture of the original MF-DA (23.5 ohm shunt) for comparison.
4. Expected response of the calibration standards and of the fixture through-response into a 50-ohm termination (for checking the
   fixture on the VNA before a card is fitted).
"""
import os, sys, json, re, contextlib, io
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mod2_e4m as M, tmc
import stab_campaign_e4m as S
F = np.logspace(4, np.log10(50e6), 120)

def zsrc(base, slot):
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(base, _scale=1.0, _pitch_mm=40.64, RSPP=47.0)
    n = M.mod_net(P) + tmc.terms(P)
    n = re.sub(rf"^RLBU{slot} .*$", f"RLBU{slot} bp{slot} bpl{slot} 1G", n, flags=re.M)
    t = n + "RS in 0 50\n" + f"IZ 0 bp{slot} AC 1\n"
    d = tmc.run(t, "ac dec 60 5e3 6e7", f"v(bp{slot})"); f = d[:, 0]; z = d[:, 1] + 1j*d[:, 2]
    return np.interp(F, f, z.real) + 1j*np.interp(F, f, z.imag)

def fit_rl(z, fmax=50e6):
    """Least-squares fit of X = w L - 1/(w C) over 10 kHz - fmax; R = median 0.3-7 MHz."""
    m = F <= fmax; w = 2*np.pi*F[m]
    A = np.vstack([w, -1/w]).T; (L, b), *_ = np.linalg.lstsq(A, z.imag[m], rcond=None)
    R = float(np.median(z.real[(F >= 3e5) & (F <= 7e6)]))
    return R, float(L), (float(1/b) if b > 0 else float("inf"))

def fixture_z(R1, R2, L, Cstray=1.5e-12, Lconn=3e-9, Cser=None):
    """Thevenin impedance at the BUS pin of: 50-ohm generator || R1 (shunt), then R2 and L in series, with the fixture's own strays
    (shunt C at the pin, connector inductance) - ESTIMATES."""
    w = 2*np.pi*F; zg = 50*R1/(50 + R1)
    zs = zg + R2 + 1j*w*(L + Lconn) + (1/(1j*w*Cser) if Cser else 0)
    return 1/(1/zs + 1j*w*Cstray)

E96 = [10.0, 10.2, 10.5, 10.7, 11.0, 11.3, 11.5, 11.8, 12.1, 12.4, 12.7, 13.0, 13.3, 13.7, 14.0, 14.3, 14.7, 15.0, 15.4, 15.8, 16.2, 16.5, 16.9, 17.4, 17.8, 18.2,
       18.7, 19.1, 19.6, 20.0, 20.5, 21.0, 21.5, 22.1, 22.6, 23.2, 23.7, 24.3, 24.9, 25.5, 26.1, 26.7, 27.4, 28.0, 28.7, 29.4, 30.1, 30.9, 31.6, 32.4, 33.2, 34.0]
LPARTS = {22: "Coilcraft 0805CS-220XJLC", 27: "Coilcraft 0805CS-270XJLC", 33: "Coilcraft 0805CS-330XJLC", 36: "Coilcraft 0805CS-360XJLC", 39: "Coilcraft 0805CS-390XJLC"}
if __name__ == "__main__":
    out = {"doc": __doc__, "f_Hz": F.tolist(), "cases": {}}
    for base in ("OPT", "REF"):
        for slot in (1, 2):
            z = zsrc(base, slot); R, L, C = fit_rl(z)
            out["cases"][f"{base} slot {slot}"] = dict(Z=[[float(a.real), float(a.imag)] for a in z], fit_R=R, fit_L_nH=L*1e9, fit_C_uF=C*1e6)
            k = lambda f0: int(np.argmin(abs(F - f0)))
            print(f"{base} slot {slot} ({'outer' if slot == 1 else 'inner'}): Z(10k) {z[0]:.1f} Z(100k) {z[k(1e5)]:.2f} Z(1M) {z[k(1e6)]:.2f} Z(30M) {z[k(30e6)]:.2f} Z(50M) {z[k(50e6)]:.2f}"
                  f" | fit R {R:.2f} L {L*1e9:.1f} nH C {C*1e6:.3g} uF")
    Rs = np.mean([c["fit_R"] for c in out["cases"].values()])
    best = None
    for R1 in E96:
        for R2 in (0.0, 1.0, 1.5, 2.2, 2.7, 3.3, 3.9, 4.7):
            r = 50*R1/(50 + R1) + R2
            if best is None or abs(r - Rs) < best[0]: best = (abs(r - Rs), R1, R2, r)
    _, R1, R2, Rth = best; voc = 20*np.log10(R1/(50 + R1))
    out["design"] = dict(target_R=Rs, R1=R1, R2=R2, Rth=Rth, Voc_rel_EMF_dB=voc, fixture_strays="C 1.5 pF at the pin, 3 nH connector (EST)", variants={})
    print(f"R: target {Rs:.2f} -> R1 {R1} ohm (shunt, || 50 ohm generator) + R2 {R2} ohm series = {Rth:.2f} ohm; Voc {voc:.2f} dB re generator EMF")
    for base, Cs in (("OPT", 2.2e-6), ("REF", 0.1e-6)):
        for slot in (1, 2):
            c = out["cases"][f"{base} slot {slot}"]; z = np.array([complex(a, b) for a, b in c["Z"]])
            Lp = min(LPARTS, key=lambda n: abs(n*1e-9 + 3e-9 - c["fit_L_nH"]*1e-9))
            zf = fixture_z(R1, R2, Lp*1e-9, Cser=Cs); zres = fixture_z(23.5, 0.0, 0.0, Lconn=3e-9)
            b = F >= 1e5
            e = dict(L_part=f"{Lp} nH {LPARTS[Lp]}", C_series=f"{Cs*1e6:g} uF", max_err_FD_0p1_50=float(np.abs(zf - z)[b].max()),
                     max_err_res_0p1_50=float(np.abs(zres - z)[b].max()), err30_FD=float(abs(zf - z)[np.argmin(abs(F - 30e6))]), err30_res=float(abs(zres - z)[np.argmin(abs(F - 30e6))]),
                     err10k_FD=float(abs(zf - z)[0]), err10k_res=float(abs(zres - z)[0]))
            out["design"]["variants"][f"{base} slot {slot}"] = e
            print(f"  {base} slot {slot}: L {e['L_part']}, series C {e['C_series']}: max|dZ| 0.1-50 MHz FD {e['max_err_FD_0p1_50']:.2f} / resistive {e['max_err_res_0p1_50']:.2f} ohm;"
                  f" 30 MHz {e['err30_FD']:.2f} / {e['err30_res']:.2f}; 10 kHz {e['err10k_FD']:.1f} / {e['err10k_res']:.1f}")
    # expected VNA response of the bare fixture into 50 ohm (OPT, outer-slot inductor) - port 1 generator SMA, port 2 at the BUS pin via the monitor launch
    w = 2*np.pi*F; Lp = 36e-9
    def abcd_series(z): return np.stack([np.array([[1, zz], [0, 1]]) for zz in z])
    def abcd_shunt(y): return np.stack([np.array([[1, 0], [yy, 1]]) for yy in y])
    out["expected_vna"] = {}
    for tag, Cs in (("OPT", 2.2e-6), ("REF", 0.1e-6)):
        T = abcd_shunt(np.full(len(F), 1/R1, complex)) @ abcd_series(R2 + 1j*w*(Lp + 3e-9) + 1/(1j*w*Cs)) @ abcd_shunt(1j*w*1.5e-12); Z0 = 50
        den = T[:, 0, 0] + T[:, 0, 1]/Z0 + T[:, 1, 0]*Z0 + T[:, 1, 1]
        s21 = 2/den; s11 = (T[:, 0, 0] + T[:, 0, 1]/Z0 - T[:, 1, 0]*Z0 - T[:, 1, 1])/den
        out["expected_vna"][tag] = [dict(f_MHz=p/1e6, S21_dB=round(float(20*np.log10(abs(s21[np.argmin(abs(F - p))]))), 2), S21_deg=round(float(np.angle(s21[np.argmin(abs(F - p))], deg=True)), 1),
                                    S11_dB=round(float(20*np.log10(abs(s11[np.argmin(abs(F - p))]))), 2)) for p in (1e4, 1e5, 1e6, 7e6, 30e6, 50e6)]
        for r in out["expected_vna"][tag]: print("  VNA bare fixture", tag, r)
    json.dump(out, open(os.path.join(HERE, "results_fixture_fd_e4m.json"), "w"), indent=1, default=float)
