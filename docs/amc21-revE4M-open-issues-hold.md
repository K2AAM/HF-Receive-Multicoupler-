# AMC-21M (E.4-M) — open issues and TEMPORARY DEVELOPMENT HOLD (2026-12-16)

**The modular branch `amc21-revE4-M` is placed on a temporary development hold** at the owner's direction. The owner will build and
validate the monolithic E.4 (branch `amc21-revE4`) before investing in the modular enclosure.

**Hold accepted by the owner, 2026-12-16 (14:48 brief).** Decisions recorded for resumption — **do not resume development now**:
- Retained AMC-21M decisions: Schroff 3U 84 HP; 8 HP DA-02 cards; 47 Ω push-pull base stoppers; PA-01 directly on BP-01; four
  interchangeable DA-02 cards; professionally finished front panel; the existing engineering and finished-instrument mechanical BOMs.
- **OPT flatness:** the 0.25 dB objective over 1–30 MHz is retained; a **provisional prototype acceptance limit of 0.40 dB** over 1–30 MHz
  applies to OPT, subject to measured performance (REF objective 0.25 dB). This answers open issue 1 for the prototype stage.
- **CPN-01:** when modular development resumes, **add the XT-REF coupling-reference structure to CPN-01 before its release.**
- The monolithic E.4 branch has moved on to prototype release candidate 2 (`amc21-revE4` commit `c206e2c`, then `b9bc888`): R112 = 220 Ω
  in both assemblies (issue 2 closed there) and R115 / R116 = 22 Ω in OPT (issue 3 decided there).
- No fabrication, purchasing or mains operation has been authorised.
- No mechanical dimension has been frozen.
- Nothing in this branch is released.

To resume:
1. Read this list and `amc21-revE4M-plan.md`.
2. Start from section 3 ("first actions on resumption").
3. Carry over everything learned from the E.4 build: measured bias, stability-matrix results, thermal and IM data.

## 1. State at the hold (summary)

| Area | State | Evidence class |
| --- | --- | --- |
| Architecture | TMC AX10055 / A10735 circuit retained; PA-01 on BP-01; type 2C connectors; four identical DA-02; external TIP127 sink | Owner approvals 10:35 / 10:59 / 12:40 |
| DA-02 | **8 HP accepted with 47 Ω push-pull stoppers**, subject to the conditions below | Simulation |
| Enclosure | Schroff europacPRO 3U 84 HP preferred, subject to dimensional verification | Published catalogue + estimates |
| Stability | Monte Carlo at the accepted configuration: OPT ≤ 0.988, REF ≤ 0.951; 2/4/8 outputs ≤ 0.981 | Simulation (not proof) |
| Flatness | OPT 0.25 dB objective **not supported** with data-sheet-limit 2N3866 (0.25–0.37 dB); met with typical parts; REF ≤ 0.22 dB | Simulation |
| Coupon CPN-01 | Designed, DRC clean (accepted warnings listed), review package marked NOT RELEASED | Design + arithmetic |
| DA-02 schematic | Stage 1 complete, ERC 0 / 0 | Design |
| Fixtures | MF-DA resistive + MF-DA-FD frequency-dependent designed | Simulation-derived |
| Mechanical | Two BOMs, 3D model, DXF / STEP, 1:1 drilling templates A4 + Letter | Concept, EST dimensions |

## 2. Open issues (none closed by assumption)

### Owner decisions
1. **OPT flatness at 8 HP + 47 Ω** with limit transistors, 0.25–0.37 dB. **Owner, 2026-12-16: provisional prototype acceptance 0.40 dB;
   objective 0.25 dB retained; measure each build.** Original options (stability doc section 4.1):
   - accept and measure each build;
   - relax the objective;
   - return to 6 HP.
2. **E.4 R112 discrepancy:** the as-built document says 220 Ω, but the E.4 schematic value and the E.4 REF / OPT BOMs say a 0 Ω link.
   Correct before the E.4 build (`amc21-revE4M-e4-pp-stoppers.md`). **Closed on `amc21-revE4` in rc2 (2026-12-16).**
3. **E.4 push-pull stoppers:** **decided on `amc21-revE4` rc2: OPT 22 Ω, REF 0 Ω links**, 0 / 22 / 47 Ω kept in the stability matrix.
4. **Coupon CPN-01 release.** Separate approval, after the release checks in `amc21-revE4M-coupon.md` section 7. **Before release, add
   the XT-REF coupling-reference structure (owner, 2026-12-16).**
5. **The pending Git tag issue**, as before; not revisited.

### Engineering — electrical
6. **FE-open + shorted-output transient.** It now completes, but a residual at about 10 nV remains, with a +2 %/µs trend that cannot
   be told apart from the numerical floor. Needs a lossy-cable model and a bench relay-transfer test.
7. **Connector and ground parasitics are estimates** until CPN-01 is measured. Then re-run the screen, the tolerance Monte Carlo and
   the 2/4/8-output runs.
8. The IM figures with stoppers are indicative only (relaxed solver).
9. The 47 Ω stopper IIP3 / IIP2 cost at 28 MHz (about 1 dB IIP3, about 2 dB IIP2) is to be confirmed on hardware.
10. PA-01 on BP-01: the BP-01 schematic and layout are not started.
11. FE-01, CTRL-01, PSU-01 and BP-01 schematics are not started. DA-02 is done (stage 1).
12. **Transformer magnetic coupling** is arithmetic only. The TinySA check of 10–200 kHz is listed (cost-down section 4) and not
    performed.

### Engineering — thermal and mechanical
13. **2N3866 θJC differs by source** (35 versus 60 °C/W). OPT with the Boyd 578305B is 93–112 °C (arithmetic): thermal validation is
    required. **REF needs a clamp design**: about 115 °C even with the clamp at 60 °C/W parts.
14. **nVent confirmations**, needed before any outline is frozen:
    - backplane offset at D1 = 175;
    - PCB plane in the HP grid and the maximum component height;
    - card-edge height;
    - plug-in fixing-hole positions;
    - cover-plate fit;
    - 19-inch bracket part number.
15. Harting coding parts and positions; the female tail length for a 1.6 mm backplane; footprints against the Harting drawings.
16. Part numbers still to confirm:
    - insulated tip jacks;
    - handles;
    - the Q601 heatsink extrusion;
    - the REF clamp material.
17. **Finished-instrument cost** is about $770–1,000 against the $500–600 aim. The engraved front panel is retained as the preference;
    the prototype BOM meets the aim.

### Safety (no change; not authorised)
18. Mains operation is not authorised. The fuse-coordination, fault-energy, SOA and PE documentation in `amc21-revE4M-safety.md`
    stands; the tests listed there need a qualified reviewer.

### Not started (milestones)
19. Layouts and DRC for all modular boards; REF / OPT BOMs for every module; full instrument and spare-card cost; E.4-M
    commissioning; final comparison with E.4.

## 3. First actions on resumption

1. Feed the E.4 measurements into the models:
   - measured bias;
   - the R112 / stopper stepping results;
   - flatness and part-to-part spread, which settles open issue 1;
   - the case temperature, which settles 13.
2. Add the XT-REF coupling-reference structure to CPN-01; then, if approved, release and measure CPN-01; update `mod2_e4m.OPTIONS` with the measured values; re-run the stability and tolerance
   scripts.
3. Obtain the nVent STEP models; replace the envelope parts in `hardware/amc21m/mech`; then freeze outlines.
4. Continue with the BP-01 (+ PA-01) schematic, then FE-01, CTRL-01 and PSU-01.
