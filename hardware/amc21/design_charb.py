"""Revision E.4 characterization board CB1 (amc21_charb). Source of truth for its schematic, netlist, board and BOM.

Purpose: measure real 2N5160 / 2N3866 behaviour in the TMC AMC-21C RF architecture before the eight-port E.4 board is designed.
  T1 (1:3, TMC ratio) -> Q1 2N5160 PNP input follower with interchangeable Q1 damping
  -> driver: TMC complementary push-pull Q2 2N5160 / Q3 2N3866 (default) or class-A 2N3866 follower (SE variant, same footprints)
  -> bus -> two real 2N3866 output followers (OUT A, OUT B: isolation measurable) + switchable R-C load standing in for six more followers.
Supply: a floating bench supply, -24 V. Board GND (= the coax shields = the 2N3866 cases) is the supply's POSITIVE terminal, as in the TMC.
Net names follow sim/tmc/tmc2.py where a simulation node exists (gen = simulation element). Values from tmc2.refine() at 24 V, Io 45 mA, Vce 12 V.
TO-39 lead code for both types: 1 emitter, 2 base, 3 collector; case = collector (Central CM5160 / 2N3866 data sheets, NSN data). KiCad TO-39-3: pad 1 by the tab."""
from common import *
FP.update(TO39="Package_TO_SOT_THT:TO-39-3", R3W="Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal",
          TRIM="Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical", SOT89="Package_TO_SOT_SMD:SOT-89-3_Handsoldering")
NPN = ("Device", "Q_NPN_EBC"); PNP = ("Device", "Q_PNP_EBC"); TRIM = ("Device", "R_Potentiometer_Trim")
D = Design("amc21_charb", "AMC-21 rev E.4 characterization board CB1", "TMC-architecture driver + two 2N3866 followers, -24 V")
D.rev, D.date = "E.4-CB1", "2026-12-16"
a = D.add
N3866 = "2N3866A (Microchip / Semicoa / Central; genuine, from a franchised or known source)"; N5160 = "2N5160 (Microsemi/Microchip or Central CM5160; genuine)"
ZOR = "Yageo ZOR-25-B-52-0R (0 ohm link)"
C0G10 = "KEMET C320C103J1G5TA (10 nF C0G 100 V; candidate, confirm stock)"; X7R100 = "KEMET C320C104K5R5TA"
F047 = "WIMA MKS2C034701A00 (0.47 uF 63 V PET, 5 mm; candidate, confirm stock)"; F22 = "WIMA MKS2C042201A00 (2.2 uF 63 V PET, 5 mm; candidate, confirm stock)"
L220 = "Bourns RLB0914-221KL (220 uH, radial; candidate, confirm stock)"
def PR03(v): return f"Vishay PR03000202{v}JAC00 (PR03 3 W metal film, 5 %; candidate, confirm stock)"
D.section("SUPPLY ENTRY: -24 V floating bench supply, GND = positive terminal", 9)
a("J4", ("Connector_Generic", "Conn_01x02"), "0V(+) / -24V", FP["PWR"], {"1": "GND", "2": "VIN"}, "wire pads, 0.5 mm2 wire to the bench supply",
  "Pad 1 = 0 V (supply +, board ground), pad 2 = -24 V. The supply output must be floating (neither terminal earthed)")
a("F1", ("Device", "Polyfuse"), "0.75A hold", FP["PTC"], {"1": "VIN", "2": "VF"}, "Littelfuse RXEF075", "Resettable fuse in the -24 V lead")
a("D1", SCH, "1N5819", FP["D41"], {"1": "VF", "2": "VM"}, "onsemi 1N5819", "Reverse-polarity block: conducts board VM -> supply negative only (cathode, pin 1, at VF)")
a("C1", CPOL, "100u 35V", FP["E8"], {"1": "GND", "2": "VM"}, "Panasonic EEU-FR1V101 (candidate; confirm stock)", "POLARITY: + to GND, - to VM (the negative rail)")
a("C2", CAP, "100n X7R", FP["CK"], {"1": "VM", "2": "GND"}, X7R100)
a("D2", LED, "PWR", FP["LED"], {"2": "GND", "1": "LEDK"}, "Kingbright WP710A10SGD (green; candidate, confirm stock)", "Lit when the -24 V rail is present with the right polarity")
a("R1", RES, "4.7k", FP["R"], {"1": "LEDK", "2": "VM"}, mfr25("4K7"))
D.section("PREAMP SUPPLY FILTER (TMC L1 / C1 / C6 / C8)", 9)
a("L1", IND, "33u", FP["LRAD"], {"1": "VM", "2": "VP"}, "Bourns RLB0914-330KL (candidate; confirm stock)", gen="PL1")
a("C3", CAP, "100n X7R", FP["CK"], {"1": "VP", "2": "GND"}, X7R100, gen="CP1")
a("C4", CAP, "10n C0G", FP["CK"], {"1": "VP", "2": "GND"}, C0G10, gen="CP8")
a("C5", CPOL, "22u 35V", FP["E63"], {"1": "GND", "2": "VP"}, "Panasonic EEU-FR1V220 (candidate; confirm stock)", "POLARITY: + to GND")
D.section("INPUT, OPTIONAL ABSORPTIVE VHF DIPLEXER, T1 (1:3) AND TERMINATION", 9)
a("J1", COAX, "RF IN", FP["BNC"], {"1": "RFIN", "2": "GND"}, BNC_MPN, "Left edge")
a("L10", IND, "0R link (opt 113n)", FP["LAX"], {"1": "RFIN", "2": "TIN"}, ZOR, "Fitted: 0 ohm link. Diplexer option: 113 nH (low-pass arm)", gen="LDX1")
a("C40", CAP, "22p C0G", FP["CK"], {"1": "TIN", "2": "GND"}, "KEMET C315C220J1G5TA", "Diplexer option, low-pass shunt: not fitted", gen="CDX1", dnp=True)
a("C41", CAP, "22p C0G", FP["CK"], {"1": "RFIN", "2": "DX2"}, "KEMET C315C220J1G5TA", "Diplexer option, high-pass series: not fitted", gen="CDX2", dnp=True)
a("L11", IND, "113n", FP["LAX"], {"1": "DX2", "2": "GND"}, "air-wound, see notes", "Diplexer option, high-pass shunt: not fitted", gen="LDX2", dnp=True)
a("R40", RES, "51", FP["R"], {"1": "DX2", "2": "GND"}, mfr25("51R"), "Diplexer option, absorber: not fitted", gen="RDX2", dnp=True)
a("T1", ("Device", "Transformer_1P_1S"), "1:3, Lp >= 1 mH", FP["T1L"], {"1": "TIN", "2": "GND", "3": "SEC", "4": "GND"},
  "Fair-Rite 2873000202 (BN-73-202) or 2843000302, wound per the commissioning notes", "Primary 1-2, secondary 3-4. Target primary inductance >= 1 mH (10 kHz)", gen="LP1/LS1")
a("R2", RES, "510", FP["R"], {"1": "SEC", "2": "GND"}, mfr25("510R"), "TMC R1: input termination across the secondary", gen="RP1")
D.section("Q1 2N5160 INPUT FOLLOWER WITH INTERCHANGEABLE DAMPING", 9)
a("C6", CAP, "0.47u film", FP["CF"], {"1": "SEC", "2": "B1"}, F047, gen="CP3")
a("C7", CAP, "10n C0G", FP["CK"], {"1": "SEC", "2": "B1"}, C0G10, "Parallel with C6 for VHF")
a("R3", RES, "8.2k", FP["R"], {"1": "B1", "2": "VP"}, mfr25("8K2"), gen="RP2")
a("R4", RES, "3k", FP["R"], {"1": "B1", "2": "GND"}, mfr25("3K"), gen="RP3")
a("R41", RES, "220", FP["R"], {"1": "B1", "2": "BS1"}, mfr25("220R"), "Q1 base stopper. 220 = conservative test configuration; try 47 / 100 / 150 / 0 with the VNA input-reflection test", gen="RSQ1")
a("L12", IND, "0R link (opt bead)", FP["R"], {"1": "BS1", "2": "BQ1"}, ZOR, "Ferrite-bead position in series with the stopper; fitted as a 0 ohm link", gen="FB1")
a("R42", RES, "47", FP["R"], {"1": "B1", "2": "DQ"}, mfr25("47R"), "Base absorber option (R-C to ground): not fitted", gen="RDQ", dnp=True)
a("C42", CAP, "22p C0G", FP["CK"], {"1": "DQ", "2": "GND"}, "KEMET C315C220J1G5TA", "Base absorber option: not fitted", gen="CDQ", dnp=True)
a("Q1", PNP, "2N5160", FP["TO39"], {"1": "E1", "2": "BQ1", "3": "CQ1"}, N5160, "Case = collector = VP: push-on fin must not touch anything else", gen="XQ1")
a("R43", RES, "0R link", FP["R"], {"1": "CQ1", "2": "VP"}, ZOR, "Collector damping option (try 10-47 ohm); fitted as a 0 ohm link", gen="RCQ")
a("C8", CAP, "10n C0G", FP["CK"], {"1": "CQ1", "2": "GND"}, C0G10, "At the Q1 collector lead", gen="CCQ")
a("C9", CAP, "100n X7R", FP["CK"], {"1": "CQ1", "2": "GND"}, X7R100, "At the Q1 collector lead")
a("R5", RES, "270", FP["R"], {"1": "E1", "2": "E1L"}, mfr25("270R"), "TMC R4 (330 at 27 V); 19 mA", gen="RP4")
a("L2", IND, "220u", FP["LRAD"], {"1": "E1L", "2": "GND"}, L220, gen="PL3")
a("R44", RES, "47", FP["R"], {"1": "E1", "2": "SN"}, mfr25("47R"), "Emitter snubber option: not fitted (simulated: harmful in band)", gen="RSN1", dnp=True)
a("C43", CAP, "47p C0G", FP["CK"], {"1": "SN", "2": "GND"}, "KEMET C315C470J1G5TA", "Emitter snubber option: not fitted", gen="CSN1", dnp=True)
D.section("DRIVER: TMC COMPLEMENTARY PUSH-PULL (default) / CLASS-A 2N3866 FOLLOWER (SE variant)", 9)
a("C10", CAP, "0.47u film", FP["CF"], {"1": "E1", "2": "B2"}, F047, "PP only (SE: not fitted)", gen="CP4")
a("C11", CAP, "0.47u film", FP["CF"], {"1": "E1", "2": "B3"}, F047, gen="CP5")
a("C12", CAP, "10n C0G", FP["CK"], {"1": "E1", "2": "B3"}, C0G10, "Parallel with C11")
a("R6", RES, "2k", FP["R"], {"1": "GND", "2": "Y7"}, mfr25("2K"), "PP: 2k (TMC R7). SE: change to 4.02k (Yageo MFR-25FBF52-4K02)", gen="RP7")
a("L3", IND, "220u", FP["LRAD"], {"1": "Y7", "2": "B3"}, L220, gen="PL5")
a("R7", RES, "150", FP["R"], {"1": "B3", "2": "Z6A"}, mfr25("150R"), "PP only. With RV1: TMC R6 (set 289 ohm total for Iq 39 mA)", gen="RP6")
a("RV1", TRIM, "500", FP["TRIM"], {"1": "Z6A", "2": "Z6", "3": "Z6"}, "Bourns 3296W-1-501LF", "PP only. Push-pull bias: set 1.2 V across R9 + R10 (39 mA). Start at minimum (Z6A-Z6 shorted end)", gen="RP6")
a("D3", DIO, "1N4148", FP["D35"], {"2": "Z6", "1": "B2"}, "onsemi 1N4148", "PP only. TMC CR1 (1N456A); bend it against the Q2/Q3 cans for thermal tracking", gen="DCR1")
a("L4", IND, "220u", FP["LRAD"], {"1": "B2", "2": "W5"}, L220, "PP only", gen="PL4")
a("R8", RES, "2k", FP["R"], {"1": "W5", "2": "VP"}, mfr25("2K"), "PP only (TMC R5)", gen="RP5")
a("R45", RES, "0R link", FP["R"], {"1": "B2", "2": "BQ2"}, ZOR, "Q2 base stopper position (PP only)", gen="RSB2")
a("R46", RES, "0R link", FP["R"], {"1": "B3", "2": "BQ3"}, ZOR, "Q3 base stopper position", gen="RSB3")
a("Q2", PNP, "2N5160", FP["TO39"], {"1": "E2", "2": "BQ2", "3": "VP"}, N5160, "PP only. Case = collector = VP", gen="XQ2")
a("C13", CAP, "10n C0G", FP["CK"], {"1": "VP", "2": "GND"}, C0G10, "At the Q2 collector lead", gen="CP9")
a("Q3", NPN, "2N3866", FP["TO39"], {"1": "E3", "2": "BQ3", "3": "GND"}, N3866, "Case = collector = GND", gen="XQ3")
a("R9", RES, "7.5", FP["R"], {"1": "E2", "2": "O"}, mfr25("7R5"), "PP only (TMC R8)", gen="RP8")
a("R10", RES, "7.5", FP["R"], {"1": "E3", "2": "O"}, mfr25("7R5"), "TMC R9", gen="RP9")
a("R11", RES, "4.02k", FP["R"], {"1": "B3", "2": "VP"}, mfr25("4K02"), "SE variant only: Q3 base bias to the rail", gen="RSB", dnp=True)
a("R12", RES, "270 3W", FP["R3W"], {"1": "E3", "2": "X12"}, PR03("2700"), "SE variant only: class-A emitter load, 39 mA", gen="RSE", dnp=True)
a("L5", IND, "220u", FP["LRAD"], {"1": "X12", "2": "VP"}, L220, "SE variant only", gen="PL6", dnp=True)
D.section("BUS AND SWITCHABLE LOAD FOR THE SIX ABSENT FOLLOWERS", 9)
a("C14", CAP, "2.2u film", FP["CF7"], {"1": "O", "2": "BUS"}, F22, gen="CP7")
a("C15", CAP, "10n C0G", FP["CK"], {"1": "O", "2": "BUS"}, C0G10, "Parallel with C14")
a("R13", RES, "100k", FP["R"], {"1": "BUS", "2": "GND"}, mfr25("100K"), "Defines the DC level of the bus", gen="RBLD")
a("JP1", ("Connector_Generic", "Conn_01x02"), "6-PORT LOAD", FP["HDR2"], {"1": "BUS", "2": "BUSL"}, "2-pin header + shunt", "Shunt ON = load of six more followers present (normal)")
a("C16", CAP, "2.2u film", FP["CF7"], {"1": "BUSL", "2": "BLR"}, F22)
a("R14", RES, "220", FP["R"], {"1": "BLR", "2": "GND"}, mfr25("220R"), "Six followers: about 220 ohm || 26 pF from 1 to 50 MHz (sim/tmc/charb_study.py busz)")
a("C17", CAP, "27p C0G", FP["CK"], {"1": "BUSL", "2": "GND"}, "KEMET C315C270J1G5TA (candidate; confirm stock)", "Six followers' input capacitance")
D.section("OUTPUT STAGE SUPPLY FILTER (TMC module L1 / C1)", 9)
a("L6", IND, "220u", FP["LRAD"], {"1": "VM", "2": "VMO"}, L220, gen="M1L1")
a("C18", CAP, "100n X7R", FP["CK"], {"1": "VMO", "2": "GND"}, X7R100, gen="CM11")
a("C19", CAP, "10n C0G", FP["CK"], {"1": "VMO", "2": "GND"}, C0G10)
a("C20", CPOL, "22u 35V", FP["E63"], {"1": "GND", "2": "VMO"}, "Panasonic EEU-FR1V220 (candidate; confirm stock)", "POLARITY: + to GND")
for i, X in ((1, "A"), (2, "B")):
    b = 10 + 10 * i
    D.section(f"OUTPUT FOLLOWER {X} (2N3866, TMC AX10055 style)", 9)
    a(f"C{b+1}", CAP, "0.47u film", FP["CF"], {"1": "BUS", "2": f"RI{i}"}, F047, gen=f"CI{i}")
    a(f"R{b+1}", RES, "100", FP["R"], {"1": f"RI{i}", "2": f"BO{i}"}, mfr25("100R"), "Base stopper (TMC R4)", gen=f"RI{i}")
    a(f"R{b+2}", RES, "3.74k", FP["R"], {"1": f"BO{i}", "2": "VMO"}, mfr25("3K74"), gen=f"RBA{i}")
    a(f"R{b+3}", RES, "2.74k", FP["R"], {"1": f"BO{i}", "2": "GND"}, mfr25("2K74"), gen=f"RBB{i}")
    a(f"Q{b}", NPN, "2N3866", FP["TO39"], {"1": f"EO{i}", "2": f"BO{i}", "3": "GND"}, N3866, "Case = collector = GND: push-on fin or clamp to ground", gen=f"XQO{i}")
    a(f"R{b+4}", RES, "270 3W", FP["R3W"], {"1": f"EO{i}", "2": f"K{i}"}, PR03("2700"), "Emitter DC load, 45 mA, 0.55 W", gen=f"RE{i}")
    a(f"L{b}", IND, "220u", FP["LRAD"], {"1": f"K{i}", "2": "VMO"}, L220, gen=f"LE{i}")
    a(f"C{b+2}", CAP, "10n C0G", FP["CK"], {"1": "VMO", "2": "GND"}, C0G10, "At the choke's rail end")
    a(f"R{b+5}", RES, "47", FP["R"], {"1": f"EO{i}", "2": f"OO{i}"}, mfr25("47R"), "Output resistor (TMC R12)", gen=f"RO{i}")
    a(f"C{b+3}", CAP, "2.2u film", FP["CF7"], {"1": f"OO{i}", "2": f"P{i}"}, F22, gen=f"CO{i}")
    a(f"C{b+4}", CAP, "10n C0G", FP["CK"], {"1": f"OO{i}", "2": f"P{i}"}, C0G10, "Parallel with the film output capacitor")
    a(f"R{b+6}", RES, "10k", FP["R"], {"1": f"P{i}", "2": "GND"}, mfr25("10K"), "Bleeds the output coupling capacitor")
    a(f"J{1+i}", COAX, f"OUT {X}", FP["BNC"], {"1": f"P{i}", "2": "GND"}, BNC_MPN, "Right edge")
a("Q31", QPX, "PXT2222A", FP["SOT89"], {"1": "EO2", "2": "GND", "3": "BO2"}, PXT,
  "Comparison option for follower B: fit INSTEAD of Q30, never both. SOT-89: 1 = emitter, 2 = collector/tab, 3 = base", gen="XQO2 (alt)", dnp=True)
D.section("TEST POINTS (expected readings at -24.0 V on VM; meter on DC volts, COM on GND unless stated)", 9)
TPL = [("VM", "-24.0V", "Rail after D1"), ("VP", "-23.9V", "Preamp rail"), ("VMO", "-23.9V", "Output-stage rail"), ("E1", "-5.7V", "Q1 emitter: 19 mA = 5.1 V across R5 (E1 to E1L)"),
       ("O", "-12V", "Driver output (bus side of R9/R10)"), ("E3", "-11.7V", "Q3 emitter"), ("E2", "-12.3V", "Q2 emitter: 1.17 V between E3 and E2 = 39 mA push-pull Iq"),
       ("EO1", "-11.7V", "Follower A emitter"), ("K1", "-23.9V", "12.2 V between EO1 and K1 = 45 mA in follower A"),
       ("EO2", "-11.7V", "Follower B emitter"), ("K2", "-23.9V", "12.2 V between EO2 and K2 = 45 mA in follower B"), ("E1L", "-0.6V", "R5 low end"), ("GND", "0V", "Ground"), ("GND", "0V", "Ground")]
for k, (n, v, note) in enumerate(TPL):
    a(f"TP{k+1}", TPS, v, FP["TP"], {"1": n}, "Keystone 5001 (black) for GND, 5000 (red) otherwise", note)
for i in range(4):
    a(f"MH{i+1}", MHS, "M3", FP["MH"], {"1": "GND"}, "-", "Bonds board ground to the chassis / bench ground plate")
D.flags = ["GND", "VIN"]
D.paper = ("A2", 594.0, 420.0)
D.notes = ("CB1: characterization board for rev E.4 (not the multicoupler). -24 V floating supply; GND = supply +. Values: 24 V, Io 45 mA, Vce 12 V (sim/tmc/tmc2.py).\\n"
           "Default build = TMC push-pull driver (PP). SE variant: omit C10 Q2 R7 RV1 D3 L4 R8 R45 R9; R6 -> 4.02k; fit R11 R12 L5.\\n"
           "Q1 damping positions: R41 stopper (220 default), L12 bead (0R), R42/C42 base absorber, R43 collector R (0R), R44/C43 snubber. Input diplexer: L10 (0R) C40 C41 L11 R40.\\n"
           "Q31 (SOT-89 PXT2222A) is an alternative to Q30: never fit both.\\n"
           "Simulated design, hardware unbuilt.")
D.offboard = [
 (5, "Push-on heatsink for TO-39/TO-5, about 45 K/W", "Aavid 5F (Boyd) or equivalent (candidate; confirm stock)", "Q1, Q2 (cases at VP: keep clear of GND), Q3, Q20, Q30"),
 (1, "Jumper shunt, 2.54 mm", "any", "JP1 (six-port load ON)"),
 (2, "Wire, 0.5 mm2, red and black, with 4 mm plugs", "any", "J4 to the bench supply"),
 (4, "M3 x 10 mm standoffs with screws", "any", "Feet / bond to a bench ground plate"),
 (2, "BN-73-202 binocular core (spare) and 0.25 mm enamelled wire", "Fair-Rite 2873000202", "Spare T1 for winding variants"),
]
