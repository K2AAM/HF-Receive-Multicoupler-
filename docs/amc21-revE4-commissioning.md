# AMC-21 rev E.4 — commissioning and characterization procedure (controlled engineering prototype)

Revision 4, 2026-12-17 (rc2c; replaces revision 3; rc2d-review notes 22:08: AN/URM-25D for 10–50 kHz, DC blocks reconciled, L409 with the pair-3 dummy load). rc2c changes: LK1 is refitted before any antenna-to-output measurement (step 5);
the pair-3 dummy load is removed before pair 3 is populated (step 6); the 47 Ω supply-test
load is withdrawn (100 Ω only); every VNA step starts at 50 kHz, the SV4401A's lower limit; deliberate supply-short and crowbar fault
tests are deferred pending separate approval and a qualified safety review (step 2.6); OPT R115 / R116 = 47 Ω and R602 = 2.0 kΩ.
Revision 3 (rc2) changes: R112 / R115 / R116 population, current limits corrected (steps 2–4 did not allow for the logic and relay
current), the owner's own bench equipment (B&K 1652 supply) and the thermal acceptance rule. Index and change record:
`amc21-revE4-prototype-rc2.md`, `amc21-revE4-rc2c.md`. **For one controlled engineering prototype, only once the owner authorises
building it. Nothing here has been carried out: every expected value is a prediction (simulation or arithmetic), not a measurement.**
Parts, values and jumper settings come from `amc21-revE4-as-built.md`; blank record sheets are in `amc21-revE4-worksheets.md`.

**Two kinds of deviation, handled differently:**

- **Unexpected result.** Anything outside the stated expectation: a current, a voltage, an oscillation, a gain. **Stop at that step, power
  down, record it and investigate.** Do not change parts to make the result agree.
- **Authorised configuration experiment.** One of the changes listed in as-built section 6, for example stepping R112. Record the
  configuration before and after, and measure both.

## 0. Equipment, coverage and protection

| Item | Coverage / rating to confirm before use | Used for | Rule |
| --- | --- | --- | --- |
| **Floating** current-limited bench supply. Owner has a **B&K 1652**: 2 × 0–24 V / 0.5 A; **series 0–48 V / 0.5 A** is the only mode that reaches 34 V. It covers steps 2.1–2.5, 2.7, 3, 4, 5 and the 4-output stage of 6, **not** the 8-output stage (prototype package section 7) | Output terminals not linked to earth (remove any earth link) | Steps 2–6 | The board's ground is its **positive** rail. Earthing either supply terminal while an earthed instrument is connected to the board shorts a bridge diode through protective earth. Bench grounding: `amc21-revE4-rc2b-final-prep.md` section 5 |
| Variac or a 108–132 V source, isolation transformer ahead of it | – | Step 1, step 7.4 | Never earth the transformer secondary |
| HP 34401A | DC V; **DC current ranges 10 mA, 100 mA, 1 A and 3 A; current input fused at 3 A** | Voltages; currents through LK links | Use the **1 A range** for link currents (up to about 0.25 A per pair). Shunt drop is a few tens of mV. **Insert the meter only with the power off**, power up through the bench supply's current limit, and never across a link during switch-on of the full board (capacitor inrush) |
| Tek 2465A (350 MHz) | ×10 probes, ground springs at RF test points | Ripple, relay timing, oscillation search | Scope ground = board GND only |
| VNA: owner's **SV4401A** (50 kHz–4.4 GHz) | **Every VNA sweep starts at 50 kHz.** Nothing below 50 kHz: the OPT 10 kHz corner is measured with the AN/URM-25D and the scope (next row) | S-parameters | DC block on every port; −25 dBm port power into amplifier inputs |
| **Owner's AN/URM-25D** signal generator: 10 kHz–50 MHz (owner, per NAVSHIPS 92134(A)) | **Before use: verify its condition, output level into 50 Ω and frequency at 10, 30 and 50 kHz** (counter or the 34401A frequency function, scope for waveform and harmonics). If it fails, the contingency LF generator (shopping category E) replaces it | OPT 10–50 kHz gain (step 4.5, section 8); T1 Lp and saturation at 10 / 30 kHz (T1 worksheet) | Through the home-made low-frequency DC block where the port can carry DC |
| R&S SMG (one) + HP 8601A as the second tone; Mini-Circuits ZSC-2-1 combiner; Kay 431C attenuators | SMG 0.1–1000 MHz; 8601A 0.1–110 MHz: **record each source's maximum output and harmonics before use** | Two-tone, injection | 6 dB pad on each source |
| TinySA Ultra | Input maximum +10 dBm; its own IMD limits two-tone tests (step 8) | Spectrum checks | Always 30 dB of attenuation in front on amplifier outputs during overload tests |
| **DC blocks (rc2d review: reconciled)** | **Inner-conductor blocks, outer conductor continuous** (the board GND is meant to be at instrument ground: `amc21-revE4-rc2b-final-prep.md` section 5), **DC rating ≥ 50 V** (the highest DC that can reach a test port is a supply rail, ≤ 34.4 V PRE in a fault), and a passband that covers the test. **Two kinds:** (1) RF, **100 kHz upward:** Mini-Circuits BLK-89-S+ (published 0.1–8000 MHz, 50 V maximum, SMA female–SMA male, inner block) with SMA–BNC adapters on both ends; **not for use below 100 kHz.** (2) **Low frequency, 10–100 kHz (and the VNA's 50–100 kHz):** home-made, two 4.7 µF 63 V film capacitors in parallel in the inner conductor, BNC–BNC in a small metal box; measure its S21 on the VNA from 50 kHz and its loss at 10 kHz with the URM-25D and scope, and use it only up to the frequency where its loss stays within 0.1 dB | All VNA / analyser / generator connections; through-calibrate with the block in place | Check continuity and insulation with the ohmmeter before connecting |
| Attenuators 10 / 20 / 30 dB, ≥ 2 W | Same frequency range as the test | Analyser inputs, overload tests | – |
| **Load resistor for the supply test: 100 Ω, ≥ 25 W aluminium-housed (e.g. Arcol HS25 100R), bolted to a heatsink with compound.** (The 47 Ω load of revisions 1–3 is withdrawn in rc2c.) | 7.3 W at 27 V (100 Ω) | Step 2.5 | Never in free air: a housed resistor's rating assumes its heatsink |
| 50 Ω terminations ×8, ≥ 1 W | – | Every RF step | All outputs terminated unless the step says otherwise |

## 1. Transformer (before it is connected to the board)

**Mains operation is not authorised (rc2).** This step and step 7 are kept for when the owner authorises them after the mains safety
review; skip them until then.

1. Primary through its fuse; secondary open. Measure the no-load secondary RMS voltage and the mains voltage at the same time.
2. Load the secondary with a resistor at its rated current: 28 V / 2 A → 14 Ω, ≥ 60 W, mounted on a heatsink. Measure it again.
3. Regulation = (V no-load − V loaded) / V loaded. Record it. Any value from 5 % to 15 % is covered by the supply analysis (design record
   section 20).
4. Check that the secondary floats: no continuity to the chassis or earth.

## 2. Supply section only (LK1–LK7 open; relays not yet energised by the logic test)

DC is injected at **J601 (the AC input, either polarity)**, through the bridge, from the **floating** bench supply. The supply's terminals
connect only to J601 pins 1 and 2. Scope and meter grounds go to a board **GND** test point.

| Step | Bench supply | Current limit | Expect | Unexpected if |
| --- | --- | --- | --- | --- |
| 2.1 | 20 V | **100 mA** | Current < 60 mA. PRE ≈ −16 V; VREG below regulation | Current at the limit |
| 2.2 | 32 V | **200 mA** (relays and logic ≈ 110 mA once VREG regulates) | PRE ≈ −28 V (Q601 follows raw − 2 V); VREG regulates | |
| 2.3 | 40 V | **200 mA** | PRE stops at −30.4 to −34.4 V; record it | PRE beyond −34.4 V |
| 2.4 | 34 V | 200 mA | **Before step 2.1, power off:** turn RV601 to 0 Ω (ADJT to GND, ohmmeter): the lowest rail magnitude. Now set RV601 for **−27.00 V (REF, R602 2.2 kΩ)** or **−24.00 V (OPT, R602 2.0 kΩ)** at TP VREG. **Never past −28.0 V** (crowbar, about −29.3 V minimum) | The set value cannot be reached (check R602: OPT 2.0 kΩ) |
| 2.5 | 34 V | **0.5 A** (1652 series maximum) | Connect the **100 Ω, ≥ 25 W housed resistor on a heatsink** (0.27 A at 27 V, 0.24 A at 24 V) from VM to GND: VM moves less than 50 mV; ripple on VM < 2 mV p-p (scope, ×10, ground spring) | |
| 2.6 | — | — | **DEFERRED (rc2c): no deliberate supply short and no crowbar or fault test is part of commissioning.** The earlier brief output-short test (VREG to GND) and any SCR / F602 surge test need the owner's separate approval and a qualified safety review first (readiness items 6 and 15). Leave the 100 Ω load connected only for step 2.5 | Any crowbar firing during steps 2.1–2.7: power down and investigate |
| 2.7 | 34 V | 200 mA | VLOG −12.0 V (±0.5 V); D611 (1N5351B, 14 V) cold | VLOG beyond −12.6 V, or D611 warm (it must not conduct in normal use) |

## 3. Logic, relays and protection (LK2–LK7 still open)

Bench supply 32 V, **current limit 250 mA** (relays and logic about 110 mA).

1. **Power-up.** K705 / K706 energise at once. K707 connects when |VM| passes about 21.7 V. Record the VM value at which it connects (scope on KC7).
2. **Mute, closure to ground.** Short J10 MUTE to MRET. Expected: K707 coil current falls within about 0.6 ms, then the contacts open about
   1 ms later (KEMET release about 1 ms, excluding bounce). Measure contact opening with a 1 kHz signal through ANT A → K707 on the second
   scope channel.
3. **Mute, positive voltage.** +5 V, then +12 V, into MUTE through 1 kΩ, return to MRET. Same expectation.
4. **Optocoupler option:** only if U803 is fitted (and R865 removed).
5. **Overload trip.** SMG at 7 MHz into ANT A; the front end alone (LK1 open, so no amplifier is driven); scope on KC7 and on the
   clamp sense (CLS). Raise from −10 dBm in 1 dB steps. **Do not exceed +20 dBm (REF) or +27 dBm (OPT) at the jack**, and never with the SMG alone
   (it gives +13 dBm; a power amplifier is needed above that and is outside this procedure unless the owner decides otherwise). Record the
   trip level. LATCH: stays released until RESET. AUTO: reconnects about 1.5 s after the signal is removed.
6. **Brown-out.** Lower the supply slowly. K707 releases at |VM| ≈ 20.9 V and reconnects at ≈ 21.7 V; hold at 21.3 V for 10 s; no chatter.
7. **Power-off bypass.** Unpowered, JP702 at 1–2: ANT A reaches OUT 1 (VNA through DC blocks, expect a few tenths of a dB loss). At 2–3:
   isolated. Return JP702 to its as-built setting.

## 4. Preamplifier alone (LK1 open, LK3 open, LK2 fitted; J2 in, J3 out)

- **Supply:** 34 V. **Current limit 250 mA** (≈ 60 mA preamplifier + ≈ 110 mA logic and relays).
- **Configuration:** R112 = **220 Ω (both assemblies)**; R115 / R116 = **0 Ω links (REF) or 47 Ω (OPT, rc2c; 22 Ω is the characterisation option of section 10)** — check with the ohmmeter before power-up; D102 / D103 / D104 per assembly (as-built section 4); T101 per the worksheet. Test points for this
  step sit beside their nodes: TP7 (E1) by R104, TP9 (E2) and TP10 (E3) below R108 / R109, TP8 (O) below C107 / C117.
- **Meter:** in place of LK2 (power off when connecting), 1 A range.

1. Current through LK2: about 60 mA (19 mA Q101 + 39 mA push-pull + bias). Unexpected outside 45–80 mA.
2. E1 −6.5 V (REF) / −5.7 V (OPT). Set RV106 for **0.59 V between E3 and E2 (39 mA)**. Recheck after 30 minutes.
3. **Oscillation search.** Scope on O and E1; TinySA through 30 dB on J3, 100 kHz–350 MHz. J2 terminated, then open, then shorted. A spur
   that does not move with an input signal is an oscillation: unexpected result.
4. **J2 |S11|, 50 kHz (the SV4401A's lower limit) to 300 MHz,** DC blocked, −25 dBm. Interpretation: design record section 24.
5. **S21 J2 → J3** (J3 to the VNA through a DC block), **50 kHz–30 MHz**: about +2 to +3 dB from 100 kHz (REF) or across the whole sweep (OPT). The OPT response from 10 to 50 kHz is measured with the AN/URM-25D (verified first) and the scope, through the low-frequency DC block, not the VNA.

## 5. Distribution line and pair 1 (LK3, LK4 fitted; dummy load at pair 3; **LK1 refitted**)

- **LK1 (front end → preamplifier) was removed for steps 3.5 and 4. Power off and refit LK1 before any measurement from ANT A / ANT B to an output** (5.2 onwards, section 6 and section 8); without it the antenna input does not reach the preamplifier. J2 and J3 pigtails, if fitted, are terminated or removed.
- **Dummy loads at this stage:** pair 3 only (C415, R415, C416), **with its 0 Ω link L409 fitted** so the dummy load is connected to the distribution line. Pairs 2 and 4 are left open (the line half they share with pairs 1 and 3 is loaded by those).
- **Supply:** 34 V. **Current limit 400 mA** (expect ≈ 0.27 A OPT, ≈ 0.30 A REF).
- **Configuration:** OPT has D201 / D202 fitted on the bottom side (SOD-123, cathode band towards the base) before the 2N3866s; REF has
  those pads empty. Check with the diode tester across each follower's base and emitter (power off): OPT ≈ 0.6 V emitter→base, REF open
  (only the transistor's own B–E junction, ≈ 0.7 V base→emitter).

1. EO1 − K1 and EO2 − K2: 13.6 V (REF, 62 mA) / 12.2 V (OPT, 45 mA). Unexpected outside ±15 %.
2. **Check LK1 and LK3 are fitted.** S21 ANT A → OUT 1 / OUT 2, 50 kHz–50 MHz; S22 at each output; isolation OUT 1 ↔ OUT 2. Compare with design record section 17 and the rc2c tapped-line predictions (`amc21-revE4-rc2c.md` section 3).
3. Repeat the oscillation search at the outputs.

## 6. Four and eight outputs

- **Pairs 1 + 3:** power off; **remove the pair-3 dummy load (C415, R415, C416)** before pair 3's parts are fitted; fit LK6, **current limit 0.5 A** (expect ≈ 0.37 A OPT, ≈ 0.43 A REF; REF is close to the 1652's 0.5 A — an unexpected result is a current that reaches the limit).
- **All pairs:** power off; remove every remaining dummy load; fit LK5 and LK7, **current limit 0.75 A (OPT) / 0.9 A (REF)**. Expect ≈ 0.56 A OPT, ≈ 0.70 A REF. **Needs a supply larger than the 1652** (prototype package section 7).

At each stage, with LK1 and LK3 fitted, repeat 5.1–5.3 for the new pairs.

## 7. Transformer operation (not authorised — see step 1)

1. Disconnect the bench supply; connect the transformer to J601 (primary fused).
2. Record the raw rail (TP RNEG), PRE, VREG and VLOG at nominal mains.
3. After 30 minutes: the case temperatures of Q601, U601 and U602.
4. With a variac (optional), at 108 V and 132 V: PRE and VREG (U601 must stay in regulation at 108 V: VREG unchanged within 50 mV).

## 8. RF characterization (each assembly, 8 outputs, all outputs terminated, LK1 and LK3 fitted)

| Quantity | Method | Accuracy statement |
| --- | --- | --- |
| Gain and flatness, 50 kHz–50 MHz (VNA); 10–50 kHz for OPT with the AN/URM-25D and the scope or 34401A AC (relative level) | VNA S21 through DC blocks, through-calibrated **with the blocks in place**. Acceptance 1–30 MHz: REF 0.25 dB; OPT 0.40 dB provisional (objective 0.25 dB) — prototype package section 4 | About ±0.1 dB within the VNA's range |
| **Preamplifier-output-path check (rc2c section 3.2)** | Repeat the OUT 1 / OUT 2 S21 sweep with LK3's header and shunt replaced by a short flat strap (power off to change it; an assembly variant, not a design change), then restore LK3. Record both | Relative: the difference between the two sweeps |
| S11 at ANT A / ANT B, S22 at each output | One-port SOLT at the cable end | At the jack; no de-embedding |
| Isolation: same pair, next pair, opposite half | VNA S21 between outputs | Below about −60 dB the VNA's own leakage sets the floor: measure and quote it |
| **Noise figure, 1 / 7 / 30 MHz** | Y-factor with a **calibrated** noise source (ENR known within ±0.2 dB) into an analyser with a preamplifier, second-stage correction applied | **About ±0.5 to ±1 dB** at the expected 9–14 dB. Without a calibrated noise source (gain method with a generator) expect **±2 to ±3 dB**: then report it as an estimate. These two statements replace revision 1's conflicting ones |
| **IIP3** | SMG and HP 8601A (the owner has one SMG), each with a 6 dB pad, into the ZSC-2-1; **7.000 and 7.500 MHz**, then **28.000 and 28.500 MHz** (the same spacing as the simulation); tone levels 0 dBm and +5 dBm each at ANT A. Read the tones and the third-order products at **6.500 / 8.000 MHz** (and 27.500 / 29.000 MHz) at OUT 1 through 20 dB | First measure the combiner + pads + analyser **without the amplifier** (a 0 dB through): the system's own IIP3 must be at least 10 dB above the value claimed. If it is not, report "≥ system limit" |
| **IIP2** | Same tones; the second-order sum products at **14.500 MHz** (7 MHz test) and **56.500 MHz** (28 MHz test) — the products the simulation uses. As a check, also tones at 3.000 and 4.000 MHz with the sum product at 7.000 MHz | Same rule; IIP2 above about +60 dBm usually needs a low-pass filter on each generator and a high-dynamic-range analyser |
| Overload | As step 3.5 with the amplifier connected; S21 before and after | Limits as step 3.5 |

## 9. Thermal (bench, lid off first; then lid on if an enclosure exists)

**Acceptance is on calculated junction temperature, not on a case temperature.** For each transistor: measure the case temperature T_C
(thermocouple on the can rim) and its dissipation P = V_CE × I_C (both measured), then **T_J(calc) = T_C(meas) + P × R_thJC**.
R_thJC is the actual maker's figure when the transistor's maker is known, otherwise the conservative **60 °C/W** for TO-39 (Microsemi /
MIL 2N3866). **Design target T_J(calc) ≤ 100 °C.** Worksheet W7 and prototype package section 12 keep the measured and calculated columns
separate. Also record Q601, U601, U602, the clamp bar, one 2 W emitter resistor body and the air. Re-measure every EO − K pair afterwards.

## 10. Stability matrix

Prototype package section 11 (design record section 24 extended with R115 / R116 = 0 / 22 / 47 Ω), every cell, before R112 is changed
from 220 Ω or R115 / R116 from their as-built value.
