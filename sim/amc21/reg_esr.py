#!/usr/bin/env python3
"""Impedance of the complete LM2940 output network as the regulator sees it, against the datasheet's requirement (22 uF minimum,
ESR 0.1 to 1 ohm over temperature). Linear network arithmetic only: this is NOT a loop-stability simulation of the regulator.

Network: C20 47 uF behind damping resistor R24; C21 100 nF at the regulator; then about 70 mm of 1.5 mm, 2 oz trace to the rail, the rail to its far end
(R and L per mm from mc2.RAIL_*), C22 47 uF behind R26 and C23 100 nF at the far end; eight port bypasses and the follower bypass, each 100 nF behind 4.7 ohm.
ASSUMPTIONS (not manufacturer limits): Panasonic specifies only a MAXIMUM impedance for EEU-FR1E470 (0.30 ohm at 100 kHz, 20 C; 1.0 ohm at -10 C).
No minimum is published. Taken here: 0.03 ohm as a hot / best-unit floor, 0.15 ohm typical at 20 C."""
import numpy as np, mc2
def z_net(f, esr, r24, with_c22=True, r26=None):
    r26 = r24 if r26 is None else r26        # rev D: R26 in series with C22, same value as R24
    w = 2j*np.pi*f; C = 47e-6
    zc20 = r24 + esr + 1/(w*C) + w*5e-9
    zc21 = 1/(w*100e-9) + w*3e-9
    # ladder from the far end back to the regulator
    far = 1/(1/(r26 + esr + 1/(w*C) + w*5e-9) + 1/(0.05 + 1/(w*100e-9) + w*3e-9)) if with_c22 else 1/(1/(0.05 + 1/(w*100e-9) + w*3e-9))
    z = far; px = 220.4
    taps = [(x, k) for k, x in mc2.RAIL_X if k not in ('s', 'e')][::-1]
    for x, k in taps:
        d = px - x; z = z + mc2.RAIL_R*d + w*mc2.RAIL_L*d; z = 1/(1/z + 1/(4.7 + 1/(w*100e-9))); px = x
    d = px - 5.5 + 68.6; z = z + mc2.RAIL_R*d + w*mc2.RAIL_L*d
    return 1/(1/zc20 + 1/zc21 + 1/z)
if __name__ == '__main__':
    F = [1e3, 3e3, 1e4, 3e4, 1e5, 3e5]
    print("Series-equivalent of the whole output network: Re(Z) in ohm and C = -1/(w Im Z) in uF")
    print("case".ljust(58) + "".join(f"{f/1e3:>7.0f}k" for f in F) + "   C at 1 kHz")
    rows = []
    for name, esr, r24, c22 in (("no damping resistors, capacitor ESR 0.03 (hot / best unit)", 0.03, 0.0, True), ("no damping resistors, ESR 0.15 (typical 20 C)", 0.15, 0.0, True), ("no damping resistors, ESR 0.30 (20 C maximum)", 0.30, 0.0, True),
                                ("rev D: R24 = R26 = 0.33, ESR 0.03", 0.03, 0.33, True), ("rev D: R24 = R26 = 0.33, ESR 0.15", 0.15, 0.33, True), ("rev D: R24 = R26 = 0.33, ESR 0.30", 0.30, 0.33, True), ("rev D: R24 = R26 = 0.33, ESR 1.0 (-10 C maximum)", 1.0, 0.33, True),
                                ("rev D with C22 and R26 left out: R24 0.33, ESR 0.03", 0.03, 0.33, False), ("rev D with C22 and R26 left out: R24 0.33, ESR 1.0", 1.0, 0.33, False)):
        z = [z_net(f, esr, r24, c22) for f in F]
        print(name.ljust(58) + "".join(f"{x.real:8.3f}" for x in z) + f"   {-1/(2*np.pi*F[0]*z[0].imag)*1e6:6.1f}")
        rows.append((name, min(x.real for x in z[:5]), max(x.real for x in z[:5])))
    print("\nRe(Z) range, 1 kHz to 100 kHz:")
    for n, lo, hi in rows: print(f"  {n:58s} {lo:.3f} to {hi:.3f} ohm   {'inside' if lo >= 0.1 and hi <= 1.0 else 'OUTSIDE'} the 0.1 to 1 ohm window")
