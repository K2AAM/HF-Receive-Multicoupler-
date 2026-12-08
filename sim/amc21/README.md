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
