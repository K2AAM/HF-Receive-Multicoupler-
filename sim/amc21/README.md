# AMC-21 architecture study

Simulation of the TMC AMC-21 receive multicoupler as drawn (manual 210308C, figs 7.2 and 7.4)
against a cooler-running 12 V version of the same architecture: step-up transformer, follower
bus driver, low-impedance bus, one emitter follower per output.

- `amc.py` builds the netlists and runs gain, match, isolation, noise and two-tone tests (ngspice).
- `sweep.py` sweeps bias current and load options for the 12 V version.
- `summ.py results_v2.json` prints the results table.

## Results (8 ports, simulated)

| | Power | Gain | Isolation, 30 MHz, same bus half | IIP3, 7 MHz | IIP2, 7 MHz |
|---|---|---|---|---|---|
| AMC-21 as drawn (-27 V, 64 mA/port) | 16.9 W | +2.3 dB | 45 dB | +45 dBm | +73 dBm |
| Cooler A (12 V, 32 mA/port) | 3.9 W | -0.5 dB | 59 dB | +40 dBm | +58 dBm |
| Cooler B (12 V, 45 mA/port) | 5.4 W | -0.5 dB | 60 dB | +43 dBm | +60 dBm |

## Caveats

- Transistor models are approximate fits for a 2N3866-class NPN and a 2N5160-class PNP.
  Absolute intercepts may be off by several dB.
- Current sinks and the transformer are ideal. No board parasitics.
- Bus stability with 2.2 ohm series resistors (TMC used 12 ohm) is not yet checked.
- The driver quiescent current of the AMC-21 (set by R6) is assumed to be 60 mA.
- T1's turns ratio is inferred from the manual's stated 8 dB preamplifier voltage gain.

# Round 2 (2026-12-08): transistor choice, second-order distortion, real parts, stability

Scripts: `mc2.py` (netlist with real current sinks and board parasitics), `stab.py` (stability screen),
`wtest.py` (push-pull port stage trials), `final.py` (full run, writes `results_round2.json`).

## Parts (checked 2026-12-08)

Every suitable RF transistor checked is at or near end of life:

- 2N3866, 2N5109 (TO-39): obsolete at DigiKey. Surplus only.
- NXP BFU590G / BFU590Q: last-time-buy or obsolete.
- Fast PNPs (BFQ149, BFT93): no longer manufactured. The design is therefore all-NPN.
- Infineon BFQ19S (SOT-89, 15 V, 120 mA, 5.5 GHz): last-time-buy until 2027-05-15,
  about 13,000 in stock at DigiKey Canada at C$0.82 each. Chosen part; buy spares with the first order.
- Current sinks: 2N4401 (TO-92).

## Circuit (8 ports, 12 V, about 320 mA)

1. T1: 1:2 voltage step-up, 220 ohm across the secondary for the input match.
2. Q1: follower, 14 mA, 33 ohm base stopper, 390 ohm emitter resistor.
3. Q2: follower, 39 mA, 22 ohm base stopper, 2N4401 current sink.
4. Bus: 2.2 ohm to each half (4 ports per half).
5. Each port: 220 nF + 100 ohm into the base, 3.3 k / 4.7 k bias, follower at 31 mA with a
   2N4401 current sink (1.8 V reference, 33 ohm), then 47 ohm + 1 uF to the jack.
6. Option B, push-pull ("White") port stage: 33 ohm in the follower collector, coupled through
   10 nF + 68 ohm to the sink base (sink base fed through 1 k).

## Results (8 ports, simulated, with board parasitics)

| | Power | Gain | Isolation adjacent ports, 7 / 30 MHz | IIP3 7 / 28 MHz | IIP2 7 / 28 MHz |
|---|---|---|---|---|---|
| A: BFQ19S, plain ports | 3.8 W | -0.5 dB | 70 / 66 dB | +39 / +36 dBm | +62 / +57 dBm |
| B: BFQ19S, push-pull ports | 3.5 W | -0.4 dB | 74 / 67 dB | +43 / +38 dBm | +68 / +61 dBm |
| C: 2N3866, plain ports | 3.8 W | -0.5 dB | 67 / 53 dB | +39 / +34 dBm | +59 / +51 dBm |

IIP2 is the worse of the sum and difference products. Two-tone results hold a 3:1 slope from
-10 to +5 dBm per tone. Response is flat within 0.1 dB from 100 kHz to 50 MHz and 0.8 dB down at 10 kHz.
Simulated noise figure is about 10 dB (11.5 dB for C).

## Findings

- Port current sets the distortion. Doubling driver current changes almost nothing.
- 2.2 ohm bus resistors pass the stability screen; so does 0 ohm. TMC's 12 ohm is not needed here.
- Base stoppers are required. Without the driver stoppers the input shows negative resistance near 1.9 GHz.
  With 2N3866s (longer leads) the driver stoppers must rise to 100 and 47 ohm.
- The push-pull port stage oscillates with open outputs unless 68 ohm is in series with its coupling
  capacitor. With it, a kick on the bus dies away (late/early ringing 0.04).

## Stability screen

- Real part of the impedance looking into an output and into the input, 100 kHz to 10 GHz, with the other
  ports at 50 ohm, open, shorted, 100 pF, and open-ended cables: never negative for A, B or C.
- Kick test (20 mA, 0.5 ns pulse on the bus; 12 source/load combinations): ringing dies away in all three
  (late/early ratio 0.007, 0.041, 0.004).

## Caveats

- Transistor models are still approximations, including the BFQ19S. Absolute intercepts may be off by several dB.
- Parasitics are estimates (8 nH bus segments, 0.03 pF between adjacent jacks, lead inductances).
  Real isolation will be set by layout and grounding; treat 50 dB at 30 MHz as the working target.
- The stability screen does not prove stability. Option B in particular needs bench confirmation.

## Revision C

`mc2.py` now models the R12 / D9 reference, the regulator and VCC rail, the 10 dB pad and the relays (assumptions listed at the top of the file).
`tol.py` gives the bias spread (`results_revc_bias.txt`, `.json`); `revc.py` gives the switch combinations, overload, two-tone and stability results (`results_revc.txt`, `.json`).
The earlier result files (`results_v1`, `_v2`, `_round2`) were produced with the ideal reference and supply.

Revision C.1: `reg_esr.py` checks the regulator's whole output network against the LM2940's ESR window (`results_reg_esr.txt`); R24 is in the model; `stab.py` has a solver ladder for the kick test.
The supply in `mc2.py` is a supply-impedance model, not a model of the regulator's feedback loop.

Revision D: rail model changed to 1.5 mm, 2 oz copper; R26 added in series with C22. Bias and `reg_esr.py` results regenerated; `results_revc.txt` (two-tone, stability) is from revision C.1 and was not re-run.
