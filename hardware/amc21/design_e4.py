"""Revision E.4 (TMC baseline) - eight-output board, STAGE 1 schematic: power, TMC preamplifier, distribution line, four output pairs,
isolation links, test points and configurable footprints. Source of truth for this schematic (amc21_e4).

Strategy (2026-12-16): the original TMC AMC-21C RF circuitry is the authoritative baseline. Reference designators keep the TMC designator in the
'TMC' field of each note: preamplifier A10735-6 parts are 1xx (R101 = TMC preamp R1), main-chassis distribution parts 19x, output module n (pair n,
TMC AX10055) parts n+1 hundreds (pair 1 = 2xx: R204 = module R4). Values are the TMC values (reference assembly, -27 V). The documented optimized
assembly (-24 V, 45 mA per follower) changes only the values listed in the 'OPT' column of the BOM; footprints are common to both.

Stage 2 (not in this file yet): the E.3 input section (A/B select, 10 dB pad, clamp and overload sense, AM reject, high-pass, FM reject),
the protection logic, mute, power-off bypass and LEDs, re-referenced to the negative rail (docs/amc21-revE4-tmc-baseline.md section 6).
Until then RF IN (J1) feeds the preamplifier through isolation link LK1, which is where the stage-2 front end will connect.

Supply: 28 VAC (reference) or 24 VAC (optimized) from a linear transformer, or a floating DC supply of either polarity, into bridge D601-D604.
The bridge's positive output IS board ground (= chassis = coax shields = 2N3866 cases); LM337 makes the negative RF rail, as the TMC's -27 V.
TO-39 lead code for 2N3866 and 2N5160: 1 emitter, 2 base, 3 collector = case (Central data sheets; NSN data for 2N5160). KiCad TO-39-3 pad 1 is by the tab."""
from common import *
import design_e4_fe
FP.update(TO39="Package_TO_SOT_THT:TO-39-3", R2W="Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal",
          TRIM="Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical", LCH="Inductor_THT:L_Axial_L9.5mm_D4.0mm_P12.70mm_Horizontal_Fastron_SMCC",
          E16="Capacitor_THT:CP_Radial_D16.0mm_P7.50mm", TO220="Package_TO_SOT_THT:TO-220-3_Vertical")
NPN = ("Device", "Q_NPN_EBC"); PNP = ("Device", "Q_PNP_EBC"); TRIM = ("Device", "R_Potentiometer_Trim"); HDR2 = ("Connector_Generic", "Conn_01x02")
D = Design("amc21_e4", "AMC-21 rev E.4 (TMC baseline) - 8 outputs", "TMC AMC-21C RF circuitry: 2N5160 / 2N3866, negative rail")
D.rev, D.date = "E.4-S2", "2026-12-16"
a = D.add
N3866 = "2N3866A (Microchip / Semicoa / Central; genuine)"; N5160 = "2N5160 (Microchip/Microsemi, or Central CM5160; genuine)"
ZOR = "Yageo ZOR-25-B-52-0R (0 ohm link)"; X7R100 = "KEMET C320C104K5R5TA"; X7R10 = "KEMET C320C103K5R5TA (10 nF X7R; candidate, confirm stock)"
C0G10 = "KEMET C320C103J1G5TA (10 nF C0G; candidate, confirm stock)"
F01 = "WIMA MKS2C031001A00 (0.1 uF 63 V PET, 2.5 x 6.5 x 7.2 mm, PCM 5; candidate, confirm stock; rc2a: corrected from MKS2C041001, which is 1.0 uF)"; F047 = "WIMA MKS2C024701A00 (0.047 uF 63 V PET, 5 mm; candidate, confirm stock)"
CH220 = "Fastron SMCC-221J-02 (220 uH axial; candidate - confirm stock, >= 100 mA and SRF in its data sheet)"
def PR01(code, what): return f"Vishay PR0100010{code}JR500 (PR01 metal film, 1 W, 5 %; {what})"
def PR02(v): return f"Vishay PR02000202{v}JR500 (PR02 2 W metal film, 5 %; candidate, confirm stock)"
def note(tmc, txt="", opt=None): return f"TMC {tmc}. " + txt + (f" OPT (24 V assembly): {opt}" if opt else "")
# ---------------- power ----------------
D.section("SUPPLY: 28 VAC (ref) / 24 VAC (opt) or floating DC, bridge (+ = board ground), LM337 negative RF rail, L7912 logic rail", 9)
a("J601", CONN2, "AC / DC IN", FP["PWR"], {"1": "AC1", "2": "AC2"}, "wire pads to the panel input connector",
  "Transformer secondary or floating DC supply, either polarity. Must be floating: the bridge's + output is board ground")
a("F601", ("Device", "Polyfuse"), "2.5A hold", "amc21:Fuse_Littelfuse_RXEF250_D20.8mm_W3.0mm_P10.16mm", {"1": "AC1", "2": "ACF"}, "Littelfuse RXEF250 (2.5 A hold, 5.0 A trip, 72 V; disc 20.8 x 3.0 mm, 25.4 mm seated height max, 10.15 mm lead spacing; candidate, confirm stock)", "Secondary RMS is 1.3-1.5 A with the capacitor-input filter (sim/tmc/psu_e4.py): the earlier RXEF110 (1.1 A hold) would trip. TMC F1/F2 primary fuses are off-board: fuse the transformer primary too")
for k, (an, ca) in enumerate((("RNEG", "ACF"), ("RNEG", "AC2"), ("ACF", "GND"), ("AC2", "GND"))):
    a(f"D60{k+1}", DIO, "1N5404", "Diode_THT:D_DO-201AD_P15.24mm_Horizontal", {"1": ca, "2": an}, "onsemi 1N5404 (3 A, 400 V)",
      "Bridge (TMC 1Z1). Positive output = GND, negative output = RNEG")
a("C601", CPOL, "2200u 63V", "Capacitor_THT:CP_Radial_D18.0mm_P7.50mm", {"1": "GND", "2": "RNEG"}, "Panasonic ECA-1JHG222 (NHG, 2200 uF 63 V, 18 x 35.5 mm, 7.5 mm pitch, 1.61 A ripple at 120 Hz / 105 C; candidate, confirm stock). rc2c: EEU-FC1J222 not found in Panasonic FC listings", "TMC C5 2800 uF 50 V. 63 V here: a light-load, high-mains 28 VAC secondary can approach 49 V. POLARITY: + to GND")
a("C602", CPOL, "2200u 63V", "Capacitor_THT:CP_Radial_D18.0mm_P7.50mm", {"1": "GND", "2": "RNEG"}, "Panasonic ECA-1JHG222 (NHG, 2200 uF 63 V, 18 x 35.5 mm, 7.5 mm pitch; candidate, confirm stock)", "Second bulk capacitor. POLARITY: + to GND")
a("F602", ("Device", "Fuse"), "T1A", "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open", {"1": "RNEG", "2": "RNF"}, "Schurter 0031.8201 holder + 5x20 mm T1.0 A slow-blow",
  "DC fuse after the bulk capacitors. Clears hard faults where the current is limited only by the transformer (PRE shorted, Q601 or U601 failed short with D609 conducting). It does NOT clear a regulated-rail short: U601 limits that to roughly 0.3-1.5 A, below 1.5 x In (no-blow for 60 min)")
a("C603", CAP, "100n X7R", FP["CK"], {"1": "RNEG", "2": "GND"}, X7R100)
a("Q601", ("Transistor_BJT", "TIP127"), "TIP127", FP["TO220"], {"1": "PREB", "2": "RNF", "3": "QE"}, "onsemi TIP127G (PNP Darlington, 100 V, 5 A)",
  "Pre-regulator (emitter follower): holds U601's input at -30.5 to -34.4 V (zener and VBE tolerance) so U601 stays below its 37 V recommended input-output limit even with its output shorted at high mains. Tab = collector = RNF: insulate on the chassis. Fitted in BOTH assemblies (sim/tmc/psu_e4.py)")
a("D608", ("Device", "D_Zener"), "33V 1W", FP["D41"], {"1": "GND", "2": "PZ"}, "onsemi 1N4752A (33 V, 1 W)", "Pre-regulator reference (with D610 in series): base held about 33.7 V below GND")
a("R609", RES, "0R", FP["R2W"], {"1": "QE", "2": "PRE"}, "0 ohm link (Vishay PR01 0 ohm or wire link)", "Q601 current-limit OPTION, DECIDED NOT FITTED (docs section 35, from the onsemi SOA graph): the U601-limited output short is inside the TIP127 DC SOA, and a 1 A limit would stop F602 clearing a U601 short, holding Q601 at 33-47 V outside its second-breakdown limit. Keep the 0 ohm link")
a("Q603", ("Transistor_BJT", "2N3906"), "2N3906", FP["Q92"], {"1": "PRE", "2": "QE", "3": "PREB"}, "onsemi 2N3906BU", "OPTION current-limit sense for Q601: DECIDED NOT FITTED (docs section 35)", dnp=True)
a("D610", DIO, "1N4148", FP["D35"], {"1": "PREB", "2": "PZ"}, "onsemi 1N4148", "In series with D608: adds about 0.65 V so U601 keeps at least 2.5 V headroom with a low-tolerance zener and high Q601 VBE (sim/tmc/psu_e4.py)")
a("R606", RES, "6.8k 1W", FP["R2W"], {"1": "RNEG", "2": "GND"}, "Vishay PR01000106801JR500 (6.8k 1 W; candidate)", "Bleeder: discharges C601/C602 (time constant 30 s); 0.33 W at the highest raw voltage")
a("R604", RES, "1k", FP["R"], {"1": "PREB", "2": "RNF"}, "Yageo MFR-50FBF52-1K0 (0.5 W; candidate)", "Zener / base feed: about 9 mA (0.3 W in D608) at high mains; 0.7 V drop at full load, low mains")
a("C610", CAP, "100n X7R", FP["CK"], {"1": "PREB", "2": "GND"}, X7R100, "Quiets the zener")
a("LK8", HDR2, "LK8 PREREG BYPASS", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", {"1": "RNF", "2": "PRE"}, "wire link (AWG 20) - DO NOT FIT (see note)",
  "NOT RECOMMENDED (leave open, keep Q601 in both assemblies). Bypassing Q601 with 24 VAC lets U601 see the full no-load raw voltage when its output is shorted: 38.3 V at +10 % mains and 8 % transformer regulation, 39.5-41 V with 10-15 % regulation, against 37 V recommended and 40 V absolute. NEVER fit with 28 VAC", dnp=True)
a("C611", CAP, "100n X7R", FP["CK"], {"1": "PRE", "2": "GND"}, X7R100, "At U601's input")
a("C612", CPOL, "47u 50V", FP["E8"], {"1": "GND", "2": "PRE"}, "Panasonic EEU-FR1H470 (6.3 x 11.2 mm, 2.5 mm leads on the 8 mm / 3.5 mm footprint: form the leads; candidate)", "POLARITY: + to GND")
a("U601", ("Regulator_Linear", "LM337_TO220"), "LM337", FP["TO220"], {"1": "ADJ", "2": "PRE", "3": "VREG"}, "TI LM337KCS or ST LM337T (chassis-mounted, insulated; about 3.8 W at full load)",
  "Negative RF-rail regulator (replaces TMC A10746 + 2N3055). Tab = input (PRE): mount on the chassis with an insulating pad", gen="VSUP")
a("R601", RES, "120", FP["R"], {"1": "VREG", "2": "ADJ"}, mfr25("120R"))
a("R602", RES, "2.2k", FP["R"], {"1": "ADJ", "2": "ADJT"}, mfr25("2K2"), note("A10746 R7", "REF 2.2k: with RV601 about -24.3 to -29.5 V nominal; set -27.0 V at TP601. Before first power set RV601 to 0 ohm (ADJT to GND) and raise slowly", "2.0k: about -22.2 to -27.5 V nominal; set -24.0 V at TP601 (with 2.2k the -24.0 V set point is below the lowest reachable voltage at nominal values: sim/tmc/psu_rc2c.py)"))
a("RV601", TRIM, "500", FP["TRIM"], {"1": "ADJT", "2": "GND", "3": "GND"}, "Bourns 3296W-1-501LF", "Rail voltage trim")
a("C604", CPOL, "10u 50V", FP["E5"], {"1": "GND", "2": "ADJ"}, "Panasonic ECA-1HM100 (candidate; confirm stock)", "ADJ bypass. POLARITY: + to GND. 50 V part (failure-mode margin)")
a("D605", DIO, "1N4002", FP["D41"], {"1": "VREG", "2": "PRE"}, "onsemi 1N4002", "Protects U601 if RNEG collapses first")
a("D606", DIO, "1N4148", FP["D35"], {"1": "ADJ", "2": "VREG"}, "onsemi 1N4148", "Discharges C604 safely")
a("C605", CPOL, "100u 50V", FP["E8"], {"1": "GND", "2": "VREG"}, "Panasonic EEU-FR1H101 (candidate; confirm stock)", "POLARITY: + to GND. 50 V: a failed-short U601 puts up to 34.4 V on this node")
a("Q602", ("Device", "Q_SCR_KAG"), "2N6505", FP["TO220"], {"1": "VREG", "2": "GND", "3": "SCG"}, "onsemi 2N6505G (SCR, 100 V, 25 A RMS, 250 A surge; candidate)", "Crowbar (replaces the 1.5KE39A TVS of 2026-12-16): fires when VREG goes beyond about 29.3-33.8 V, shorting the RF rail so that F602 clears. Covers U601 failed short (usually) and Q601 + U601 both failed (always). Anode = GND. Does not need a heatsink (conducts only in a fault)")
a("D609", ("Device", "D_Zener"), "30V 1W", FP["D41"], {"1": "GND", "2": "SCZ"}, "onsemi 1N4751A (30 V 5 %)", "Crowbar trigger reference. Keep RV601 at or below -28.0 V: at the -29.4 V end of the trim range the crowbar may fire")
a("R607", RES, "47", FP["R"], {"1": "SCZ", "2": "SCG"}, mfr25("47R"), "Crowbar gate current limit")
a("R608", RES, "330", FP["R"], {"1": "SCG", "2": "VREG"}, mfr25("330R"), "Crowbar gate-cathode bleed (no trigger on leakage)")
a("C614", CAP, "100n X7R", FP["CK"], {"1": "SCG", "2": "VREG"}, X7R100, "Crowbar gate-cathode noise filter: no trigger on transients")
a("L601", IND, "33u 1A", "amc21:L_Axial_L17.8mm_D7.0mm_P7.62mm_Vertical_Bourns_5800", {"1": "VREG", "2": "VM"}, "Bourns 5800-330-RC (current data sheet after the March 2016 PCN: 33 uH +/-10 %, 0.090 ohm max, 1.3 A Irms, 2.0 A Isat max, 0.65 mm leads, -40 to +125 C; 7.0 x 17.8 mm axial, mounted vertical; SRF not published; candidate, confirm stock)", note("chassis L1/C1 filter", "RF rail filter after the regulator. rc2c: replaces the 0.5 A Fastron SMCC (REF draws about 0.59 A through it)"))
a("C606", CPOL, "100u 50V", FP["E8"], {"1": "GND", "2": "VM"}, "Panasonic EEU-FR1H101 (candidate; confirm stock)", "POLARITY: + to GND. 50 V: a failed-short U601 puts up to 34.4 V on this node")
a("C607", CAP, "100n X7R", FP["CK"], {"1": "VM", "2": "GND"}, X7R100)
a("R605", RES, "56 5W", "Resistor_THT:R_Axial_Power_L20.0mm_W6.4mm_P25.40mm", {"1": "VREG", "2": "VLIN"}, "Vishay AC05000005609JAC00 (56 ohm 5 W; candidate)", "Shares U602's dissipation: drops about 6 V at 110 mA")
a("D611", ("Device", "D_Zener"), "14V 5W", "Diode_THT:D_DO-201AD_P15.24mm_Horizontal", {"1": "GND", "2": "VLOG"}, "onsemi 1N5351BG (14 V 5 W; candidate)", "Clamps the -12 V logic / relay rail at <= 15.0 V if U602 fails short (otherwise about 17.5 V): EC2-12NU coils <= 125 % of nominal, inside the KEMET maximum-coil-voltage curve up to 62 C relay ambient (docs section 35; was 1N5352B 15 V = 133 %, inside only to 55 C). Conducts nothing in normal use (L7912 12.6 V max, zener 13.3 V min). R605 is 5 W for this case")
a("C613", CAP, "100n X7R", FP["CK"], {"1": "VLIN", "2": "GND"}, X7R100, "At U602's input")
a("U602", ("Regulator_Linear", "L7912"), "L7912", FP["TO220"], {"1": "GND", "2": "VLIN", "3": "VLOG"}, "ST L7912CV",
  "Logic / relay rail -12 V for stage 2 (relays, comparators). Tab = input")
a("C608", CPOL, "10u 35V", FP["E5"], {"1": "GND", "2": "VLOG"}, "Panasonic ECA-1VM100 (candidate; confirm stock)", "POLARITY: + to GND")
a("C609", CAP, "100n X7R", FP["CK"], {"1": "VLOG", "2": "GND"}, X7R100)
a("D607", LED, "POWER", FP["LED"], {"2": "GND", "1": "LEDP"}, "Kingbright WP710A10SGD (green; candidate, confirm stock)", "Rail present")
a("R603", RES, "3.3k", FP["R"], {"1": "LEDP", "2": "VM"}, mfr25("3K3"))
# ---------------- RF input and isolation link ----------------
D.section("ANT A AND ISOLATION LINK LK1: front end (FEOUT) <-> preamplifier (PIN)", 9)
a("J1", COAX, "ANT A", FP["BNC"], {"1": "ANTA", "2": "GND"}, BNC_MPN, "Left edge. Through the stage-2 front end to FEOUT")
a("LK1", HDR2, "LK1 FE-PRE", FP["HDR2"], {"1": "FEOUT", "2": "PIN"}, "2-pin header + shunt (or a 0 ohm link)", "Remove to drive the preamplifier alone from J2")
a("J2", COAX, "PRE IN (test)", FP["COAX"], {"1": "PIN", "2": "GND"}, "RG316 pigtail to a BNC, or leave empty", "Test injection straight into T1, front end excluded (remove LK1)")
# ---------------- preamplifier ----------------
D.section("PREAMPLIFIER - TMC A10735-6 (50 ohm), faithful; configurable positions marked OPTION", 9)
a("C102", CAP, "47p C0G", FP["CK"], {"1": "PIN", "2": "GND"}, "KEMET C315C470J1G5TA (candidate)", note("C2", "75 ohm version only in the TMC; OPTION: input compensation, not fitted"), gen="C2", dnp=True)
a("L102", IND, "0R link", FP["LAX"], {"1": "PIN", "2": "TP1"}, ZOR, note("L2", "0.33 uH in the 75 ohm TMC; 50 ohm: link. OPTION: series compensation"), gen="L2")
a("T101", ("Device", "Transformer_1P_1S"), "TR10005 equiv 1:3", "amc21:T_Binocular_BN202_BN302_6pad", {"1": "TP1", "2": "GND", "3": "SEC", "4": "GND"},
  "Custom: see doc section 3 (TR10005 construction not in the manual)", note("T1 (TR10005)", "TMC pins 1 (in) / 4 (gnd), 13 (out) / 16 (gnd). Turns ratio 1:3 inferred"), gen="LP1/LS1")
a("R101", RES, "510", FP["R"], {"1": "SEC", "2": "GND"}, mfr25("510R"), note("R1 510 2 %", "Transformer termination"), gen="RP1")
a("R111", RES, "open", FP["R"], {"1": "SEC", "2": "GND"}, "-", "OPTION: second termination position (parallel with R101): not fitted", dnp=True)
a("C103", CAP, "10n X7R", FP["CK"], {"1": "SEC", "2": "B1"}, X7R10, note("C3 0.01 uF ceramic"), gen="CP3")
a("C123", CAP, "0.47u film", FP["CF"], {"1": "SEC", "2": "B1"}, "WIMA MKS2C034701C00 (0.47 uF 63 V, 3.5 x 8.5 x 7.2 mm; candidate)", "OPTION LF extension (optimized assembly): parallel with C103", dnp=True)
a("R102", RES, "8.2k", FP["R"], {"1": "B1", "2": "VP"}, mfr25("8K2"), note("R2 8.2k 2 %"), gen="RP2")
a("R103", RES, "3k", FP["R"], {"1": "B1", "2": "GND"}, mfr25("3K"), note("R3 3k 2 %"), gen="RP3")
a("R112", RES, "220", FP["R"], {"1": "B1", "2": "BS1"}, mfr25("220R"), "Q1 base stopper, FITTED 220 ohm in REF and OPT for construction and commissioning (owner decision 2026-12-16; TMC has none). Change only inside the commissioning stability matrix", gen="RSQ1")
a("L112", IND, "0R link", FP["R"], {"1": "BS1", "2": "BQ1"}, ZOR, "OPTION ferrite bead position (Fair-Rite bead on lead), fitted as a link", gen="FB1")
a("R113", RES, "47", FP["R"], {"1": "B1", "2": "DQ"}, mfr25("47R"), "OPTION Q1 base absorber R (with C113): not fitted. Simulated 47R + 22p + 47 ohm stopper: stable in all model cases", gen="RDQ", dnp=True)
a("L113", IND, "0R link", FP["LAX"], {"1": "DQ", "2": "DQ2"}, ZOR, "OPTION absorber inductor (series-resonant R-L-C); 0 ohm link for the plain R-C", gen="LDQ", dnp=True)
a("C113", CAP, "22p C0G", FP["CK"], {"1": "DQ2", "2": "GND"}, "KEMET C315C220J1G5TA", "OPTION Q1 base absorber C: not fitted", gen="CDQ", dnp=True)
a("Q101", PNP, "2N5160", FP["TO39"], {"1": "E1", "2": "BQ1", "3": "VP"}, N5160, note("Q1", "Star push-on heatsink as TMC Fig 7.3. Case = collector = VP (rail): fin must not touch ground"), gen="XQ1")
a("C109", CAP, "10n X7R", FP["CK"], {"1": "VP", "2": "GND"}, X7R10, note("C9 0.01 uF (Fig 7.2/7.3 table; the parts list's 0.1 uF is taken as an error)", "At the Q1 collector lead"), gen="C9")
a("D103", DIO, "1N4148", FP["D35"], {"1": "E2", "2": "BQ2"}, "onsemi 1N4148", "OPTION reverse base-emitter clamp for Q102 (anode base, cathode emitter). NOT in the TMC. Overload study 2026-12-16 (docs section 30)", dnp=True)
a("D104", DIO, "1N4148", FP["D35"], {"1": "BQ3", "2": "E3"}, "onsemi 1N4148", "OPTION reverse base-emitter clamp for Q103 (anode emitter, cathode base). NOT in the TMC. Overload study 2026-12-16 (docs section 30)", dnp=True)
a("D102", DIO, "1N4148", FP["D35"], {"1": "E1", "2": "BQ1"}, "onsemi 1N4148", "OPTION reverse base-emitter clamp for Q101 (anode base, cathode emitter). NOT in the TMC. Fitted in the optimized assembly, not in the reference: overload simulation shows Q101 reverse VBE above its 4 V rating from +27 dBm (sim/tmc/charb_study.py stress, stressd)", dnp=True)
a("R104", RES, "330", FP["R10"], {"1": "E1", "2": "E1L"}, PR01("3300", "330 ohm"), note("R4 330 1/2 W comp", "", "270 ohm"), gen="RP4")
a("L103", IND, "220u", FP["LCH"], {"1": "E1L", "2": "GND"}, CH220, note("L3 220 uH"), gen="PL3")
a("R114", RES, "47", FP["R"], {"1": "E1", "2": "SN"}, mfr25("47R"), "OPTION local compensation at Q1 emitter (R-C): not fitted", gen="RSN1", dnp=True)
a("C114", CAP, "47p C0G", FP["CK"], {"1": "SN", "2": "GND"}, "KEMET C315C470J1G5TA", "OPTION: not fitted", gen="CSN1", dnp=True)
a("C104", CAP, "10n X7R", FP["CK"], {"1": "E1", "2": "B2"}, X7R10, note("C4 0.01 uF"), gen="CP4")
a("C124", CAP, "0.47u film", FP["CF"], {"1": "E1", "2": "B2"}, "WIMA MKS2C034701C00 (0.47 uF 63 V, 3.5 x 8.5 x 7.2 mm; candidate)", "OPTION LF extension: parallel with C104", dnp=True)
a("C125", CAP, "0.47u film", FP["CF"], {"1": "E1", "2": "B3"}, "WIMA MKS2C034701C00 (0.47 uF 63 V, 3.5 x 8.5 x 7.2 mm; candidate)", "OPTION LF extension: parallel with C105", dnp=True)
a("C105", CAP, "10n X7R", FP["CK"], {"1": "E1", "2": "B3"}, X7R10, note("C5 0.01 uF"), gen="CP5")
a("R105", RES, "2k", FP["R"], {"1": "W5", "2": "VP"}, mfr25("2K"), note("R5 2k 2 %"), gen="RP5")
a("L104", IND, "220u", FP["LCH"], {"1": "B2", "2": "W5"}, CH220, note("L4 220 uH"), gen="PL4")
a("RV106", TRIM, "500", FP["TRIM"], {"1": "B3", "2": "Z6", "3": "Z6"}, "Bourns 3296W-1-501LF", note("R6 500 pot", "Push-pull standing current; the TMC sets no value: set 1.17 V across R108+R109 (39 mA) unless measurement says otherwise"), gen="RP6")
a("D101", DIO, "1N456A", FP["D35"], {"2": "Z6", "1": "B2"}, "1N456A (Microchip/NTE; else 1N4148 - document the substitution)", note("CR1 1N456A", "Temperature compensation: bend against Q102/Q103"), gen="DCR1")
a("L105", IND, "220u", FP["LCH"], {"1": "Y7", "2": "B3"}, CH220, note("L5 220 uH"), gen="PL5")
a("R107", RES, "2k", FP["R"], {"1": "GND", "2": "Y7"}, mfr25("2K"), note("R7 2k 2 %"), gen="RP7")
a("R115", RES, "0R link", FP["R"], {"1": "B2", "2": "BQ2"}, ZOR, "Q2 push-pull base stopper. REF: 0 ohm link. OPT: 22 ohm (initial prototype). Stability-matrix options 0 / 22 / 47 ohm", gen="RSB2")
a("R116", RES, "0R link", FP["R"], {"1": "B3", "2": "BQ3"}, ZOR, "Q3 push-pull base stopper. REF: 0 ohm link. OPT: 22 ohm (initial prototype). Stability-matrix options 0 / 22 / 47 ohm", gen="RSB3")
a("Q102", PNP, "2N5160", FP["TO39"], {"1": "E2", "2": "BQ2", "3": "VP"}, N5160, note("Q2", "Disc heatsink as TMC Fig 7.3. Case = VP"), gen="XQ2")
a("Q103", NPN, "2N3866", FP["TO39"], {"1": "E3", "2": "BQ3", "3": "GND"}, N3866, note("Q3 (printed 2N3865 in Fig 7.2)", "Case = GND"), gen="XQ3")
a("R108", RES, "7.5", FP["R"], {"1": "E2", "2": "O"}, mfr25("7R5"), note("R8 7.5 comp"), gen="RP8")
a("R109", RES, "7.5", FP["R"], {"1": "E3", "2": "O"}, mfr25("7R5"), note("R9 7.5 comp"), gen="RP9")
a("C107", CAP, "100n X7R", FP["CK"], {"1": "O", "2": "O7"}, X7R100, note("C7 0.1 uF ceramic", "", "0.1 uF + 2.2 uF film at C117 for 10 kHz"), gen="CP7")
a("C117", CAP, "2.2u film", FP["CF7"], {"1": "O", "2": "O7"}, "WIMA MKS2C042201K00 (2.2 uF 63 V, 7.2 x 13 x 7.2 mm; candidate)", "OPTION LF extension (opt assembly): not fitted in the reference", dnp=True)
a("L106", IND, "0R link (1.5u)", FP["LAX"], {"1": "O7", "2": "POUT"}, ZOR,
  note("L6 1.5 uH 'may not be required'", "Reference fit: 0 ohm link. Simulated: a fitted 1.5 uH with an 8-output PCB line costs ~6 dB at 30 MHz; position kept to try it"), gen="L6")
a("C101", CAP, "100n X7R", FP["CK"], {"1": "VP", "2": "GND"}, X7R100, note("C1 0.1 uF"), gen="CP1")
a("L101", IND, "33u", FP["LCH"], {"1": "VPL", "2": "VP"}, "Fastron SMCC-330J-02 (candidate; confirm stock)", note("L1 33 uH"), gen="PL1")
a("C106", CAP, "100n X7R", FP["CK"], {"1": "VP", "2": "GND"}, X7R100, note("C6 0.1 uF", "At the Q2 collector"), gen="CP6")
a("C108", CAP, "10n X7R", FP["CK"], {"1": "VP", "2": "GND"}, X7R10, note("C8 0.01 uF"), gen="CP8")
a("LK2", HDR2, "LK2 PRE PWR", FP["HDR2"], {"1": "VM", "2": "VPL"}, "2-pin header + shunt", "Preamplifier supply link: remove to measure preamplifier current (expect ~60 mA) or to power it alone")
# ---------------- distribution line ----------------
D.section("DISTRIBUTION LINE - TMC main chassis R1 / R2 (12 ohm) into two halves; isolation link LK3; test port J3", 9)
a("LK3", HDR2, "LK3 PRE-BUS", FP["HDR2"], {"1": "POUT", "2": "DIST"}, "2-pin header + shunt", "Remove to measure the preamplifier alone at J3 (50 ohm) or to drive the output stages from J4")
a("J3", COAX, "PRE OUT (test)", FP["COAX"], {"1": "POUT", "2": "GND"}, "RG316 pigtail, or leave empty", "Preamplifier output test port (LK3 removed)")
a("J4", COAX, "BUS IN (test)", FP["COAX"], {"1": "DIST", "2": "GND"}, "RG316 pigtail, or leave empty", "Drive the distribution line directly (LK3 removed)")
a("R190", RES, "12", FP["R10"], {"1": "DIST", "2": "BUSA"}, "Vishay PR01000101209JR500 (12 ohm 1 W; candidate, confirm stock)", note("chassis R1 12 ohm 1/2 W", "Feeds outputs 1-4 (pairs 1-2)"), gen="RDdA")
a("R191", RES, "12", FP["R10"], {"1": "DIST", "2": "BUSB"}, "Vishay PR01000101209JR500 (12 ohm 1 W; candidate, confirm stock)", note("chassis R2 12 ohm 1/2 W", "Feeds outputs 5-8 (pairs 3-4)"), gen="RDdB")
a("R192", RES, "100k", FP["R"], {"1": "DIST", "2": "GND"}, mfr25("100K"), "Defines the line's DC level (not in the TMC: its line was DC-isolated by C7 and the module capacitors as well)")
# ---------------- output pairs ----------------
for n in range(1, 5):
    h = 100 * (n + 1); bus = "BUSA" if n <= 2 else "BUSB"; o1, o2 = 2 * n - 1, 2 * n; rail = f"VMO{n}"
    D.section(f"OUTPUT PAIR {n} (OUT {o1}, OUT {o2}) - TMC output module AX10055, faithful; supply link LK{3+n}", 9)
    a(f"LK{3+n}", HDR2, f"LK{3+n} PAIR {n} PWR", FP["HDR2"], {"1": "VM", "2": f"VML{n}"}, "2-pin header + shunt",
      f"Pair {n} supply: fit the shunt only when pair {n} is populated. Staged assembly keeps the line symmetric: 2 outputs = pair 1 (+ dummy load at pair 3), 4 outputs = pairs 1 and 3 (one per line half), 8 = all. Ammeter here reads the pair current")
    a(f"L{h+1}", IND, "220u", FP["LCH"], {"1": f"VML{n}", "2": rail}, CH220, note("module L1 220 uH"), gen=f"M{n}L1")
    a(f"C{h+1}", CAP, "100n film", FP["CF"], {"1": rail, "2": "GND"}, F01, note("module C1 0.1 uF foil"), gen=f"CM{n}1")
    a(f"C{h+19}", CAP, "10n X7R", FP["CK"], {"1": rail, "2": "GND"}, X7R10, "Added: local HF bypass at the module rail (not in the TMC module); DNP to stay faithful", dnp=True)
    for j, (q, out) in enumerate(((3, o1), (4, o2))):
        cb, rs, rba, rbb, re_, le, ro, co = (3, 4, 6, 7, 10, 3, 12, 5) if j == 0 else (4, 5, 8, 9, 11, 4, 13, 6)
        e, b, k, oc, p = f"EO{out}", f"BO{out}", f"K{out}", f"OC{out}", f"P{out}"
        a(f"C{h+cb}", CAP, "0.047u film", FP["CF"], {"1": f"BUS{n}", "2": f"RI{out}"}, F047, note(f"C{cb} 0.047 uF foil"), gen=f"CI{out}")
        a(f"C{h+20+j}", CAP, "0.47u film", FP["CF"], {"1": f"BUS{n}", "2": f"RI{out}"}, "WIMA MKS2C034701C00 (0.47 uF 63 V, 3.5 x 8.5 x 7.2 mm; candidate)", "OPTION LF extension: parallel with the 0.047 uF input coupling", dnp=True)
        a(f"R{h+rs}", RES, "100", FP["R"], {"1": f"RI{out}", "2": f"FBI{out}"}, mfr25("100R"), note(f"R{rs} 100 comp", "Base stopper"), gen=f"RI{out}")
        a(f"L{h+10+rs}", IND, "0R link", FP["R"], {"1": f"FBI{out}", "2": b}, ZOR, "OPTION ferrite bead position, fitted as a link", gen=f"FBO{out}")
        a(f"R{h+rba}", RES, "4.7k", FP["R"], {"1": b, "2": rail}, mfr25("4K7"), note(f"R{rba} 4.7k", "", "3.74k"), gen=f"RBA{out}")
        a(f"R{h+rbb}", RES, "3.3k", FP["R"], {"1": b, "2": "GND"}, mfr25("3K3"), note(f"R{rbb} 3.3k", "", "2.74k"), gen=f"RBB{out}")
        a(f"D{h+1+j}", DIO, "1N4148W", "Diode_SMD:D_SOD-123", {"1": b, "2": e}, "Diodes Incorporated 1N4148W-7-F (SOD-123)", f"OPTION reverse base-emitter clamp for OUT {out} (anode emitter, cathode base). NOT in the TMC. Fitted in the optimized assembly: without it the follower reverse VBE exceeds the 2N3866 3.5 V rating from +24 dBm at the antenna (sim/tmc/charb_study.py stress). Bottom side, directly across the base and emitter pins (about 2 mm leads); the earlier DO-35 position left 70 mm of copper on the base and emitter nodes (docs section 33)", dnp=True)
        a(f"Q{h+q}", NPN, "2N3866", FP["TO39"], {"1": e, "2": b, "3": "GND"}, N3866, note(f"Q{q}", "Case = collector = GND: clamp bar"), gen=f"XQO{out}")
        a(f"R{h+re_}", RES, "220 2W", "Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P5.08mm_Vertical", {"1": e, "2": k}, PR02("2200"), note(f"R{re_} 220 1 W metal oxide", "Uprated to 2 W (0.84 W in the reference)", "270 ohm"), gen=f"RE{out}")
        a(f"L{h+le}", IND, "220u", "Inductor_THT:L_Axial_L9.5mm_D4.0mm_P5.08mm_Vertical_Fastron_SMCC", {"1": k, "2": rail}, CH220, note(f"L{le} 220 uH"), gen=f"LE{out}")
        a(f"R{h+ro}", RES, "47", FP["R"], {"1": e, "2": oc}, mfr25("47R"), note(f"R{ro} 47 comp", "Output matching (try 43 / 51 for S22)"), gen=f"RO{out}")
        a(f"C{h+co}", CAP, "0.1u film", FP["CF"], {"1": oc, "2": p}, F01, note(f"C{co} 0.1 uF foil", "", "2.2 uF film (fit at the C1x7/C1x8 position too)"), gen=f"CO{out}")
        a(f"C{h+co+2}", CAP, "2.2u film", FP["CF7"], {"1": oc, "2": p}, "WIMA MKS2C042201K00 (2.2 uF 63 V, 7.2 x 13 x 7.2 mm; candidate)", "OPTION LF extension to 10 kHz: not fitted in the reference", dnp=True)
        a(f"C{h+co+4}", CAP, "open", FP["CK"], {"1": oc, "2": "GND"}, "-", "OPTION output compensation (shunt C at the jack side of R1x): not fitted", dnp=True)
        a(f"J{10*n + j + 1}", COAX, f"OUT {out}", FP["BNC"], {"1": "PJ1" if out == 1 else p, "2": "GND"}, BNC_MPN, "Rear edge" + ("; via K706 (power-off bypass)" if out == 1 else ""))
    a(f"L{h+9}", IND, "0R link", FP["R"], {"1": bus, "2": f"BUS{n}"}, ZOR, f"Pair {n} feed from the distribution line half; OPTION series element / remove to disconnect the pair's RF", gen=f"LBU{n}")
    a(f"C{h+15}", CAP, "2.2u film", FP["CF7"], {"1": f"BUS{n}", "2": f"DL{n}"}, "WIMA MKS2C042201K00 (2.2 uF 63 V, 7.2 x 13 x 7.2 mm; candidate)", f"OPTION dummy load for an unpopulated pair {n}: not fitted", dnp=True)
    a(f"R{h+15}", RES, "698", FP["R"], {"1": f"DL{n}", "2": "GND"}, mfr25("698R"), f"OPTION dummy load for an absent pair: one pair = about 700 ohm || 9 pF, 1-30 MHz (sim/tmc/charb_study.py busz2). Not fitted when pair {n} is built", dnp=True)
    a(f"C{h+16}", CAP, "8.2p C0G", FP["CK"], {"1": f"BUS{n}", "2": "GND"}, "KEMET C315C829D1G5TA (candidate)", f"OPTION dummy load capacitance for an absent pair {n}", dnp=True)
design_e4_fe.add_frontend(D)
D.section("TEST POINTS (reference -27.0 V assembly; meter COM on GND)", 9)
TPL = [("RNEG", "-35V", "Raw rail (28 VAC in, loaded)"), ("PRE", "-32.3V", "Pre-regulator output (U601 input); follows the raw valley minus about 2.2 V at low mains"), ("VREG", "-27.0V", "Regulator output: set with RV601"), ("VM", "-27.0V", "RF rail"), ("VLOG", "-12V", "Logic rail"),
       ("VP", "-26.8V", "Preamplifier rail"), ("E1", "-6.5V", "Q101 emitter: 6.3 V across R104 (330) = 19 mA. OPT about -5.7 V across 270 ohm = 21 mA"), ("O", "-13V", "Push-pull output"),
       ("E2", "-13.3V", "0.59 V between E3 and E2 = 39 mA push-pull standing current (R108 + R109 = 15 ohm). OPT about -12.3 V"), ("E3", "-12.7V", "Q103 emitter. OPT about -11.7 V")]
for n in range(1, 9): TPL += [(f"EO{n}", "-11.8V", f"OUT {n} follower emitter (OPT about -11.8 V)"), (f"K{n}", "-26.8V", f"13.6 V between EO{n} and K{n} = 62 mA in OUT {n} follower (OPT: about 12.2 V across 270 ohm = 45 mA)")]
TPL += [("GND", "0V", "Ground"), ("GND", "0V", "Ground")]
for k, (nn, v, nt) in enumerate(TPL): a(f"TP{k+1}", TPS, v, FP["TP"], {"1": nn}, "Keystone 5001 (black) for GND, 5000 (red) otherwise", nt)
D.section("MECHANICAL: heatsink clamp bar, shield partitions, mounting", 9)
a("HB1", MHS, "CLAMP BAR", FP["MH"], {"1": "GND"}, "drilled aluminium bar, see doc section 7", "Grounded TO-39 clamp bar for the eight 2N3866 (cases = GND): bonded here and at HB2")
a("HB2", MHS, "CLAMP BAR", FP["MH"], {"1": "GND"}, "-", "Second bar fixing")
for k in range(3): a(f"FN{k+1}", MHS, "shield fence", FP["FN8"], {"1": "GND"}, "brass or tinplate strip, about 15 mm high", f"OPTION partition between output pair {k+1} and {k+2}")
a("FN4", MHS, "shield fence", FP["FN8"], {"1": "GND"}, "brass or tinplate strip", "OPTION partition between preamplifier and output pairs")
for k in range(6): a(f"MH{k+1}", MHS, "M3", FP["MH"], {"1": "GND"}, "-", "Bonds board ground to the chassis")
D.flags = ["GND", "RNEG", "PRE", "VLIN", "VLGF"]      # PRE: driven by pre-regulator Q601 (or LK8); VLIN: via R605; VLGF: via R801
D.paper = ("A1", 841.0, 594.0)
D.notes = ("AMC-21 rev E.4 stage 1: TMC AMC-21C RF circuitry (A10735-6 preamplifier, chassis R1/R2 distribution, four AX10055 output pairs). Reference assembly: -27 V, TMC values.\\n"
           "GND = bridge + output = chassis = 2N3866 cases. Supply must be floating. Links: LK1 front end-preamp, LK2 preamp supply, LK3 preamp-distribution line, LK4-LK7 pair supplies.\\n"
           "OPTION parts (DNP) are configurable positions, not part of the reference build. Optimized assembly values: see BOM column OPT.\\n"
           "Stage 2 (front end, protection logic, mute, bypass, LEDs) included, re-referenced to the negative rail. NOT FOR FABRICATION: reviews outstanding.")
D.offboard = [
 (1, "Mains transformer, floating secondary, fused primary. REF: 28 VAC 2 A (56 VA); OPT: 24 VAC >= 2 A", "REF: Hammond 186E28 (28 V CT @ 2 A, 56 VA, 115/230 V primary; candidate). OPT: Hammond 186E24 or equivalent (confirm)", "TMC T1 TF443 is 28 VAC. Secondary RMS 1.3-1.5 A (psu_e4.py). Measure no-load and loaded secondary before use (commissioning step 1)"),
 (8, "TO-39 clamp-bar positions (eight 2N3866)", "6061 aluminium bar, drilled 9.2 mm, slit and clamped", "doc section 7"),
 (2, "Disc / push-on heatsink TO-39", "Aavid/Boyd (candidate)", "Q102, Q103 (as TMC Fig 7.3)"),
 (1, "Star push-on heatsink TO-39, insulated from chassis (case at rail)", "Aavid/Boyd (candidate)", "Q101"),
 (3, "TO-220 insulating pad and shoulder bush", "Bergquist SP400-0.007 or equivalent", "Q601 (tab = RNF), U601 (tab = PRE) and U602 (tab = VLIN) are all at different negative potentials: each needs its own insulator"),
]
