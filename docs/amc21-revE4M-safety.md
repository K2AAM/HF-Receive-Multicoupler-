# AMC-21M (E.4-M) — mains safety and fault-energy review

Branch `amc21-revE4-M`. **This is a design review by analysis. It is not a certification, and it does not authorise mains
operation.**

Before any connection to mains, the owner must:
- arrange a review by a person qualified in mains equipment safety;
- carry out the tests below.

The circuit values are those of E.4 (`hardware/amc21/design_e4.py`, design record section 35). Standards are named for orientation only:
the applicable clauses and limits must be taken from the current edition of the standard itself (IEC / UL 62368-1 for audio/video and
ICT equipment, or IEC 61010-1 if the unit is treated as laboratory equipment). No limit value is quoted from memory where it matters.

## 1. Classification and hazard zones

| Zone | Voltage (E.4 values) | Class | Note |
| --- | --- | --- | --- |
| Primary | 120 VAC: IEC inlet, primary fuse, POWER switch, transformer primary, optional thermostat | Hazardous | Class I construction: protective earth (PE) to chassis |
| Raw DC secondary | Up to about 40 V (high mains, light load) on C601 / C602, 2 × 2200 µF | Below 60 V DC (extra-low voltage) | The hazard is stored energy and fire, not shock |
| Regulated rails | −24 / −27 V, −12 V | Extra-low voltage | — |

## 2. Protective earth (PE) bonding

1. IEC C14 inlet with an integral fuse drawer. Its PE pin goes by a green/yellow conductor, at least as large as the line conductors,
   to a **dedicated M5 PE stud** welded or pressed into the rear panel / chassis. The stud is not used to fix anything else. Use a ring
   terminal, a star washer and a locking nut, and label it with the earth symbol.
2. Make the PE connection so it is the last to break if the lead is strained: PE lead longer than L and N at the stud and the inlet.
3. Bond every metal part that a single fault could make live to the chassis:
   - front panel, by its own bonding lead to the PE stud or by serrated washers on its fixings;
   - top and bottom covers, by bonding springs or a bonding lead (anodising insulates: scrape or use serrated washers);
   - the PSU partition;
   - the external Q601 heatsink (the device is insulated from it).
4. **Test:** protective-bonding resistance from the inlet PE pin to every accessible metal part, at the test current and limit set by
   the chosen standard. Record the readings.

## 3. Primary fuse, inrush and switch

- **Primary current:** about 0.47 A for a 56 VA transformer at 120 V (arithmetic).
- **Inrush:** a toroidal transformer can draw a large inrush, many times its rated current, for a few half-cycles. A fast fuse at 0.5 A
  would blow at switch-on. The revision-1 panel note "T 0.5 A" is therefore **withdrawn**.
- **Fuse:** a time-lag (T) 5 × 20 mm fuse in the inlet drawer, ceramic high-breaking-capacity type, rated at least 250 V. Starting value
  **T 1 A**, to be confirmed against the transformer maker's recommended primary fuse and against a measured inrush. How the inrush is measured is
  set out in section 3.1. (The revision-1 suggestion of a 0.1 Ω shunt read by the 2465A behind an isolation transformer is **withdrawn**:
  it puts the oscilloscope's earthed probe ground on a primary conductor.)
### 3.1 Primary inrush measurement — safe method (procedure for the qualified reviewer; not authorised by this document)

- **Never connect an oscilloscope probe or its ground clip to any primary conductor**, with or without an isolation transformer. The
  2465A's probe grounds are bonded to protective earth; an isolation transformer on the unit under test does not make a primary node a
  safe reference (a second fault, the transformer's own capacitance or a mis-wired connection can put mains on the probe ground), and an
  isolation transformer on the **oscilloscope** (defeating its earth) is never acceptable.
- **Measure current without touching the circuit:** a clamp-on AC/DC current probe rated for the circuit (CAT II 300 V or better, with a
  voltage output and at least 10–20 kHz bandwidth, e.g. a Hall-effect clamp) around the **line** conductor only, inside an inline
  measurement adapter (an IEC extension lead with the line conductor separated in an insulated, enclosed loop). The clamp output goes to
  the 2465A as an ordinary earthed low-voltage signal. Alternatively a purpose-made isolated (differential) probe rated CAT II 300 V
  across a shunt in a commercial enclosed adapter.
- Supply through an RCD/GFCI-protected outlet; unit under test closed (covers fitted), no hands inside.
- Record the peak current over 20 or more switch-ons (random phase), and the I²t from the waveform, and compare with the fuse's
  published melting I²t and time-current curve.
- If a suitable clamp probe or rated isolated probe is not available, **do not improvise**: rely on the transformer maker's inrush data
  and fuse recommendation, and leave the measurement to the reviewer.

- **POWER switch** (front panel, as on the AMC-21B):
  - a double-pole mains toggle, recognised for 125 VAC (or more) at ≥ 3 A, with an inductive / motor or "T" rating covering toroid
    inrush;
  - metal bushing bonded to the panel;
  - insulating boot over the terminals;
  - wiring in a sleeved, tied-down run along the PSU-side wall, insulated for mains voltage and mechanically secured, so a loosened
    wire cannot reach the card cage.
- **Alternative** (removes mains from the front panel; documented, not chosen): a rear mains switch at the PSU worked from the front
  through an extension shaft.
- **Insulation:** creepage and clearance on any PCB carrying mains (preferably none: the primary is wired point to point, inlet → fuse →
  switch → thermostat → transformer) to the chosen standard for 120 VAC, overvoltage category II. The transformer must have a recognised
  primary-to-secondary insulation system (reinforced or double), from its data sheet.

## 4. Secondary fuse coordination

| Device | Rating (E.4) | Protects | Coordination |
| --- | --- | --- | --- |
| F601 Littelfuse RXEF250 (PTC, AC side of the bridge) | 2.5 A hold / 5.0 A trip, 72 V | Transformer secondary and bridge against an overload | Normal secondary current 1.3–1.5 A rms with the capacitor-input filter (E.4): below hold |
| F602 T 1 A 5 × 20 (front FUSE holder, DC, after C601 / C602) | Time-lag, 1 A | Wiring and Q601 path against a hard fault downstream of the bulk capacitors | Normal load ≤ 0.71 A. Holds through the start-up surge into C605 / C606 (E.4 section 29). Opens on a sustained short that the regulators fail to limit |
| Primary fuse (T 1 A, starting value) | — | Transformer primary and wiring | Must not open for any secondary fault that F601 / F602 clear. To verify by test |

**FUSE / SPARE on the front panel:** these hold F602 and its spare. They are DC secondary, below 60 V. The holders need no mains rating,
but must carry the 1 A fuse at the raw-rail voltage.

## 5. Crowbar surge and I²t

The crowbar Q602 (2N6505 SCR) sits at VREG, **after** U601. When it fires:
- U601 limits the current, or cycles in thermal shutdown;
- the capacitor dumped into the SCR is C605 / C606 (100 µF each, at most about 30 V).

**Arithmetic:**

| Quantity | Value |
| --- | --- |
| Energy in C605 + C606 | ½ · 200 µF · (30 V)² = 90 mJ |
| I²t into the SCR, ESR + wiring about 0.2 Ω | about E / R = 0.45 A²s |
| U601 then supplies | ≤ 1.5–2.2 A until it cycles off |

The 2N6505's surge and I²t ratings (onsemi data sheet, **to confirm**; the E.4 BOM note gives 250 A surge) are far above this.

**If U601 has failed short** (E.4 section 35 case D), the raw bulk capacitors (4400 µF, up to about 40 V, 3.5 J) discharge through Q601
into the SCR:
- Q601's darlington gain and base drive limit the current;
- F602 (T 1 A) clears the sustained current.

E.4 section 35 found this case outside the TIP127 SOA *only* with R609 / Q603 fitted, which is why they are not fitted. With them not
fitted, the case is documented there and is unchanged by the modular build.

## 6. TIP127 (Q601) transient and steady-state SOA

Carried over from E.4 section 35 (onsemi TIP120/D Rev. 10, Figure 6, conservative derating):
- normal operation, start-up and a sustained output short are inside the dc SOA;
- the E.4-M external heatsink lowers the sustained-short peak junction from 138 °C to about 100 °C (`amc21-revE4M-mechanical.md`
  section 3).

**Transient:** start-up at the U601 low-differential limit (about 2.2 A at 14 V for ≤ 5 ms) is inside the dc curve, so no pulse-SOA
credit is needed.

## 7. Transformer thermal protection

- **Preferred:** a transformer with an internal thermal cut-out (non-resetting thermal fuse or resetting thermostat) on the primary,
  from the maker's catalogue.
- **Otherwise:** the optional external thermostat (Airpax / Sensata 67L series, 90 °C class, normally closed, in series with the
  primary, clamped to the transformer winding surface under the insulating cover). **Its AC voltage and current rating must be confirmed
  from the Sensata data sheet for the exact part before use.** It must interrupt the primary at 120 VAC with the transformer's inrush.
- **Never** place the thermostat in the secondary or DC side as a substitute.

## 8. Relay-rail protection

D611 (1N5351BG, 14 V, 5 W) clamps VLOG / URLY if U602 fails short. EC2 coils then see ≤ 125 % of nominal, inside the KEMET
maximum-coil-voltage curve up to 62.7 °C relay ambient (E.4 section 35.2). R605 (56 Ω, 5 W) limits the clamp current. In the 3U
enclosure, the shaded-REF relay ambient (about 56 °C) is inside that limit. In 2U it is not, unless the 1U rack gap is kept
(`amc21-revE4M-mechanical.md`).

## 9. Stored energy and safe discharge

- **C601 + C602:** 4400 µF at up to about 40 V, about 3.5 J. Bleeder R606 6.8 kΩ, 1 W gives τ ≈ 30 s, so the voltage falls below 1 V
  in about 2 minutes (arithmetic).
- **Rear-panel / PSU-cover label:** "Wait 2 minutes after switch-off before servicing PSU-01".
- **Service rule:** before touching PSU-01, check C601 with the 34401A. **Never discharge it with a screwdriver.** If needed, use a
  10 Ω 5 W resistor on insulated leads.
- The regulated rails discharge through their loads in well under a second.

## 10. Service access and accidental-contact protection

**PSU-01 zone, mains side:**
- an earthed metal partition plus an insulating cover over the inlet / fuse / switch / transformer-primary terminals;
- finger-safe (IP2X-style) when the top cover is removed, so the cards and BP-01 can be serviced with mains connected only if this is
  ever necessary;
- **the default procedure is to unplug the mains lead first.**

**Rear panel engraving:**
- "SWITCH OFF BEFORE REMOVING OR INSERTING CARDS — NO HOT SWAPPING"
- "RECEIVE ONLY — DO NOT CONNECT TO A TRANSMITTER OUTPUT" (the multicoupler is not a T/R switch and must not see transmitter power;
  its protection rating is unchanged from E.4 and is not increased here)

**Other provisions:**
- **Cards:** all card voltages are below 60 V DC. Card removal with power on is prohibited for equipment protection, not because of a
  shock hazard.
- **External Q601 heatsink:** "HOT SURFACE" legend. Its temperature in normal use and under a sustained output short must be measured and
  compared with the accessible-surface limit of the chosen standard.

## 11. Tests required before mains operation (not authorised by this document)

1. Visual and mechanical: PE stud, bonding leads, boots, cable ties, partition, cover.
2. Protective-bonding resistance (section 2.4).
3. Dielectric strength (hi-pot), primary to chassis and primary to secondary, at the voltage and duration of the chosen standard.
   Performed by the qualified reviewer with suitable equipment.
4. Earth leakage / touch current to the chosen standard.
5. Inrush measurement and primary-fuse confirmation (section 3).
6. Temperature rise at rated load, high mains, 40 °C (or corrected): transformer, Q601 / U601 / U602, the external heatsink, relays,
   2N3866s.
7. Abnormal operation, **only at the owner's explicit go-ahead and never as deliberate destructive testing:**
   - a brief output short as in the E.4 commissioning step 2.6 (bench-supply limits apply, see `amc21-revE4M-bench-procedures.md` §6);
   - the transformer secondary overload (F601 trip) on a current-limited source.
