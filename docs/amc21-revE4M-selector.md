# AMC-21M (E.4-M) — four-position FILTER selector

Replaces the separate E.4 AM-reject and high-pass toggles with one rotary selector. The RF stays on FE-01: the switch only grounds relay
coil returns, exactly as the E.4 toggles did. No firmware, no microcontroller.

## 1. Truth table

| Position (panel legend) | Pole A (to K703 coil, KC3) | Pole B (to K704 coil, KC4) | AM band-stop (K703) | 2 MHz high-pass (K704) | AM REJ LED | HIGH PASS LED | FM-reject low-pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 **OUT** | open | open | bypassed (released) | bypassed (released) | off | off | **in** |
| 2 **AM** | closed | open | **in** (energised) | bypassed | on | off | **in** |
| 3 **HP** | open | closed | bypassed | **in** (energised) | off | on | **in** |
| 4 **AM+HP** | closed | closed | **in** | **in** | on | on | **in** |

The fixed FM-reject low-pass (E.4 L701–L703 chain) has no relay and is in circuit in every position. ANTENNA A/B (K701), ATTEN
(K702), OVERLOAD AUTO/LATCH and RESET stay on their own controls.

## 2. Circuit

E.4 polarity is kept. Each relay coil sits between GND and its KCn line, and a control energises the relay by connecting KCn to the
−12 V relay rail URLY.

- **Switch:** 2 poles × 4 positions, 30° indexing, non-shorting (break-before-make), panel mount, 1/4 in shaft for a large pointer
  knob. Grayhill 71-series DP4T class, 250 mA, 30 VDC, silver contacts; for example 71B30-01-2-04N. Confirm the exact suffix (decks,
  stop, terminations) against the Grayhill data sheet before ordering.
- **Pole A:** common to URLY. Positions 2 and 4 are wired together to KC3, positions 1 and 3 are not connected.
- **Pole B:** common to URLY. Positions 3 and 4 are wired together to KC4, positions 1 and 2 are not connected.
- **No decoding diodes are needed:** each relay has its own pole, so the two outputs are independent by construction. Diode decoding
  would only be needed with a single-pole switch, and it would add a failure mode for nothing.
- **Load per contact:** one EC2-12NU coil, 11.7 mA at 12 V (KEMET: 1 028 Ω), about 5 % of the switch rating. The E.4 flyback diodes
  D812–D815 (cathode to GND) stay on CTRL-01 at the coils. The switch never sees the inductive kick.
- **LEDs show the commanded relay state, not the knob position:** the E.4 indicator circuit is kept: each LED runs from its LAn
  node (fed from GND through 3.3 kΩ) to KCn, so it lights only when that coil's drive line is actually pulled to URLY. Brightness is
  about 3 mA ((12 − 2) V / 3.3 kΩ, E.4 values), which is restrained for a radio room; raise the 3.3 kΩ to 6.8 kΩ if it is still
  too bright.

## 3. Transitions, start-up, transients

- **Break-before-make:** between detents both poles are momentarily open (a few milliseconds of rotation), so for that instant both
  relays release and the RF path is in the OUT state (both filters bypassed).
- **Moving between AM+HP and HP:** pole B passes from contact 4 to contact 3, both of which drive KC4. The break-before-make gap can
  therefore drop K704 for a few milliseconds (EC2 release time about 1 ms, operate about 2 ms, KEMET). The effect is a brief filter
  bypass, which is harmless in a receive-only path; it is never an open or a short on the RF line.
  - Option, not fitted by default: if commissioning shows audible clicks that matter, add a footprint on CTRL-01 for 47 µF across
    each coil with 22 Ω in the drive line. That holds the relay through a gap of up to about 20 ms and delays the intended release by
    about 0.1 s.
- **Momentary muting during transitions:** not recommended. The relays switch between two connected states (filter or bypass), and the
  mute path (E.4 K707 disconnect) would add a dropout every time the knob is turned. The existing transmitter MUTE path is unchanged.
- **Start-up:** the relays cannot energise until URLY rises, so the RF path starts in the released state (filters bypassed), then
  takes the commanded state when the rail comes up. The E.4 undervoltage permission acts only on K707 (disconnect), as before. The state
  is defined at every instant because the switch is passive and stays where it was left.
- **Negative-rail compatibility:** the switch only ever carries URLY (−12 V) to coil returns, inside its 30 VDC rating. The panel
  harness carries URLY and is not grounded. A keyed header on FP-01 or the harness, and the E.4 warning that pin 1 is −12 V, not
  ground, still apply.

## 4. Panel indicators (all small 3 mm LEDs in bezels)

| LED | Driven from | Colour (suggested) |
| --- | --- | --- |
| POWER (PWR) | LEDA from GND through 3.3 kΩ (E.4 R813) | green |
| ANT B | LA1 (K701) | amber |
| ATTEN | LA2 (K702) | amber |
| AM REJ | LA3 (K703) | amber |
| HIGH PASS | LA4 (K704) | amber |
| PROTECT (overload / protection active) | CTRL-01: K707 released by the overload latch or the undervoltage gate | red |
| MUTE | CTRL-01: mute input asserted | red |

PROTECT and MUTE need two small LED drivers on CTRL-01, one per indicator: a 2N3904 inverter with a 6.8 kΩ feed, driven from the
existing G7 / GATE and MB nodes. These are the only new parts. They are logic-level only and draw no current from the RF rails.

**Status:** circuit description. It is not yet in a schematic, has not been through ERC, and is not built.
