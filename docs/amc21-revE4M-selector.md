# AMC-21M (E.4-M) — four-position FILTER selector, revision 2

Replaces the separate E.4 AM-reject and high-pass toggles with one rotary selector. The RF stays on FE-01. The switch carries DC only:
it connects the relay coil returns to the −12 V relay rail, exactly as the E.4 toggles did. No firmware, no microcontroller.

**Revision 2 (2026-12-16) adds:**
- the confirmed Grayhill part and indexing;
- a transition analysis using the actual relay contact topology, the EC2 timing and the flyback diodes.

It **corrects** revision 1's statement that a transition is "never an open on the RF line": inside each relay, the RF path is momentarily
open during every transfer (section 3).

## 1. Truth table

| Position (legend) | Pole A → KC3 (K703) | Pole B → KC4 (K704) | AM band-stop | 2 MHz high-pass | AM REJ LED | HIGH PASS LED | FM-reject low-pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 **OUT** | open | open | bypassed | bypassed | off | off | **in** |
| 2 **AM** | to URLY | open | **in** | bypassed | on | off | **in** |
| 3 **HP** | open | to URLY | bypassed | **in** | off | on | **in** |
| 4 **AM+HP** | to URLY | to URLY | **in** | **in** | on | on | **in** |

The fixed FM-reject low-pass (E.4 L701–L703 chain) has no relay. ANTENNA A/B (K701), ATTEN (K702), OVERLOAD AUTO/LATCH and RESET keep
their own controls.

## 2. Switch: exact part

**Grayhill 71B30-01-2-04N:**

| Code | Meaning |
| --- | --- |
| 71 | 71 series |
| B | 1/4 in shaft |
| 30 | 30° indexing |
| 01 | one deck |
| 2 | two poles per deck |
| 04 | four positions, fixed stop |
| N | non-shorting (break-before-make) |

Distributor listings: DP4T, 250 mA, 30 VDC / 115 VAC, silver contacts, solder lugs. One listing showed about US$36 each at 1–24 pieces
(IBS Electronics, minimum 5).

- The PC-pin variant **71BF30-01-2-04N** is equivalent if FP-01 ever becomes a board. It is listed by Future and IBS as non-shorting,
  30°, DP4T.
- **Confirm from the Grayhill 71-series drawing before machining:** shaft length and flat, bushing (3/8-32), anti-rotation tab position,
  and the panel-thickness range for the 3 mm front panel.

**Knob:** traditional black pointer knob with a white index line, for a 1/4 in shaft (set-screw), skirt diameter 28–38 mm. The specific
knob is to be chosen for its look against the panel; it is not electrically relevant.

**Wiring:**
- Pole A common to URLY; positions 2 and 4 strapped to KC3.
- Pole B common to URLY; positions 3 and 4 strapped to KC4.
- Positions 1 and 3 on pole A, and 1 and 2 on pole B, are unconnected.
- No decoding diodes are needed.

**Load per contact:** one EC2-12NU coil, 1028 Ω, 140 mW at 12 V (KEMET), so about 11.7 mA. That is under 5 % of the switch rating, and
resistive at the switch: the flyback diodes are at the coils, on FE-01 / CTRL-01.

## 3. Transitions with the actual relay topology

**Relay contact topology** (E.4 `design_e4_fe.py`):

| Relay | Pole 1 (COM / NC / NO) | Pole 2 (COM / NC / NO) |
| --- | --- | --- |
| K703 (AM band-stop) | FA / BYP1 / BS_IN | FC / BYP1 / BS_OUT |
| K704 (high-pass) | FC / BYP2 / HP_IN | FB / BYP2 / HP_OUT |

- **Released:** FA → BYP1 → FC → BYP2 → FB, i.e. both filters bypassed.
- **Energised:** each relay inserts its filter between the same two nodes.

**Relay facts used:**
- EC2-12NU, 2 Form C (KEMET R7002_EC2_EE2, 2026-07-15): operate time about 2 ms, release time about 1 ms.
- Each Form C pole is break-before-make **inside the relay**. During a transfer, the moving contact is in transit between NC and NO, and
  touches neither, for a fraction of the operate or release time. Contact bounce on the closing contact follows.
- The KEMET release figure is normally specified **without** a coil suppression diode. The E.4 coils have plain flyback diodes
  (D812–D815 class, cathode to GND), which **lengthen the release time**. The actual figure must be measured (below).

**What happens on each knob movement:**

| Movement | Switch | Relays | RF path at FE-01 |
| --- | --- | --- | --- |
| OUT → AM (pole A closes onto KC3) | — | K703 operates in about 2 ms | **Open for the transfer interval**, plus bounce, then filter in |
| AM → OUT | — | K703 releases, slowed by the diode | Open for the transfer interval, then bypass |
| AM → HP (pole A opens, pole B closes) | Break-before-make: both poles are momentarily open | K703 releases and K704 operates | Two transfers, each with a momentary open, possibly overlapping |
| HP ↔ AM+HP (pole B goes 3 → 4: both positions drive KC4) | The break-before-make gap leaves KC4 undriven for the gap duration | If the gap is longer than K704's actual release time (with diode), K704 drops out and re-operates | Momentary open, bypass, open, filter in. Otherwise K704 holds and the path is undisturbed |
| AM ↔ AM+HP (pole A goes 2 → 4: both drive KC3) | Same as above, for K703 | Same | Same |

**Conclusion:** the RF path is **not** continuously connected during transitions. Each relay transfer opens it for up to a few
milliseconds. This is acceptable for a receive-only path: it causes a click or a brief dropout in the receivers, and puts no hazard or
stress on the amplifiers. With the antenna momentarily open, the preamplifier input sees the FE network rather than the antenna.

The selector is not used during transmit-adjacent operation. The transmitter MUTE path (K707) is unchanged and independent.

**Measure on CTRL-01's fixture (MF-CT) and on FE-01 (MF-FE) with the 2465A:**
- (a) the coil-current turn-off and the actual contact transfer time with the diode fitted (contact monitored with a 1 kΩ pull-up from
  5 V on COM–NO, channel 2);
- (b) the switch break-before-make gap when the knob is turned briskly (both poles monitored);
- (c) whether K704 / K703 drop out on HP ↔ AM+HP and AM ↔ AM+HP.

**Optional hold-up** (footprint only, not fitted by default): 22 Ω in the drive line and 47 µF across each coil.

| Quantity | Calculation | Result |
| --- | --- | --- |
| Discharge time constant through the coil | 1028 Ω × 47 µF | ≈ 48 ms |
| Hold time, if release happened as high as an assumed 75 % must-operate level (9 V) | 48 ms · ln(11.75 / 9) | ≥ 13 ms |
| Intended-release delay, worst case to an assumed 10 % (1.2 V) must-release level | 48 ms · ln(11.75 / 1.2) | up to ≈ 110 ms |

The 75 % / 10 % levels are a common relay convention used here as an **assumption**: take the actual must-operate and must-release
voltages from the KEMET table. Fit the hold-up only if measurement (c) shows drop-outs that matter in use.

**Start-up and shut-down.** The relays cannot energise until URLY rises, so the path starts bypassed and then takes the commanded
state. On power-off it returns to bypassed. The state is defined at rest in every position because the switch is passive.

**Negative-rail compatibility.** The switch carries only URLY (−12 V, inside its 30 VDC rating). The harness is keyed. "Pin 1 = −12 V,
not ground" is printed on FP-01's harness label.

## 4. Panel indicators (3 mm LEDs in bezels)

| LED | Driven from | Colour |
| --- | --- | --- |
| POWER (PWR) | LEDA, from GND through 3.3 kΩ (E.4 R813) | green |
| ANT B | LA1 (K701 drive) | amber |
| ATTEN | LA2 (K702) | amber |
| AM REJ | LA3 (K703) | amber |
| HIGH PASS | LA4 (K704) | amber |
| PROTECT | CTRL-01: K707 released by the overload latch or the undervoltage gate | red |
| MUTE | CTRL-01: mute input asserted | red |

Each LED is fed from its relay's drive line (LAn from GND through 3.3 kΩ to KCn). **The LEDs indicate commanded relay energisation;
they are not verified mechanical contact-state indicators.** A stuck relay would not be shown.

PROTECT and MUTE use one 2N3904 inverter each, with a 6.8 kΩ feed, on CTRL-01, from the existing G7 / GATE and MB nodes.

**Status:** circuit description. It is not yet in a schematic and has not been through ERC. Not built.
