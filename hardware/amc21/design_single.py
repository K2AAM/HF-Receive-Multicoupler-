"""Single 8-port board, revision E.2. Source of truth for the schematic, netlist, board and BOM.
Input chain: ANT A / ANT B (gas tube each) -> K1 select -> K5 power-off bypass -> K7 antenna disconnect -> K2 10 dB pad -> diode clamp -> K3 AM band-stop -> K4 2 MHz high-pass
-> fixed low-pass -> T1. The clamp now follows the pad, so the pad lowers the level at the diodes as well as at the amplifier.
Net names follow sim/amc21/mc2.py where a simulation node exists; `gen` is the simulation element.
Relay contacts (KEMET EC2, non-latching): 4 and 9 common, 3 and 10 normally closed, 5 and 8 normally open; coil 1 (+) and 12.
That pin sense is the one drawn in KiCad's Relay:EC2-xNU library symbol, which cites the KEMET datasheet."""
from common import *
D = Design("amc21_single", "HF receive multicoupler - single 8-port board", "AMC-21 architecture, 12 V, eight outputs, rev E.2")
a = D.add
PR01 = lambda code, what: f"Vishay PR0100010{code}JR500 (PR01 metal film, 1 W, 5 %, 2.5 x 6.5 mm body, 10.16 mm lead pitch; {what})"
def relay(ref, com1, nc1, no1, com2, nc2, no2, ctl, note, plus="URLY"):
    a(ref, RLY, "EC2-12NU", FP["RLY"], {"1": plus, "12": ctl, "4": com1, "3": nc1, "5": no1, "9": com2, "10": nc2, "8": no2}, RLY_MPN, note)
D.section("ANTENNA INPUTS AND A/B SELECT (K1)", 9)
a("J1", COAX, "ANT A", FP["BNC"], {"1": "ANTA", "2": "GND"}, BNC_MPN, "Left edge")
a("J8", COAX, "ANT B", FP["BNC"], {"1": "ANTB", "2": "GND"}, BNC_MPN, "Left edge")
a("GDT1", ("Device", "GDT_2Pin"), "90V", FP["GDT"], {"1": "ANTA", "3": "GND"}, "Bourns 2027-09-BLF")
a("GDT2", ("Device", "GDT_2Pin"), "90V", FP["GDT"], {"1": "ANTB", "3": "GND"}, "Bourns 2027-09-BLF")
relay("K1", "INA", "ANTA", "ANTB", "TERM", "ANTB", "ANTA", "KC1", "Antenna select: released = A. Second pole terminates the unused antenna in R14")
a("R14", RES, "100", FP["R10"], {"1": "TERM", "2": "GND"}, PR01("1000", "100 ohm"), "Load for the unselected antenna, half (100 || 100 = 50 ohm, 2 W)")
a("R38", RES, "100", FP["R10"], {"1": "TERM", "2": "GND"}, PR01("1000", "100 ohm"), "Load for the unselected antenna, half")
D.section("POWER-OFF BYPASS (K5, K6, JP2) AND ANTENNA DISCONNECT (K7)", 9)
relay("K5", "INA", "BYPA", "INB", "BYPA", "BYPA", "BYPA", "GND", "Energized whenever the unit is powered. Released (power off): antenna goes to JP2. Second pole unused, all three contacts tied to the first pole's normally-closed contact. Nothing at this relay grounds the antenna in any position")
a("JP2", ("Connector_Generic", "Conn_01x03"), "BYPASS 1-2 ON / 2-3 OFF", FP["HDR3"], {"1": "BYPA", "2": "BYPL", "3": "GND"}, "3-pin 2.54 mm header with shunt",
  "Power-off bypass. Shunt 2-3 (OFF, the recommended default): with no power the antenna is open and the bypass line and OUT 1 jack are grounded. Shunt 1-2 (ON): with no power ANT A is connected to OUT 1, with NO protection")
relay("K6", "BYPL", "BYPL", "BT6", "PJ1", "BYPL", "P1", "GND",
      "OUT 1 changeover, coil straight from the 12 V rail. Energized: jack on the port 1 amplifier, bypass line terminated in R55. Released: jack on the bypass line, amplifier output disconnected", plus="VCC")
a("R55", RES, "51", FP["RV"], {"1": "BT6", "2": "GND"}, mfr25("51R"), "Terminates the bypass line while the unit is powered. A resistor, not a short, so that no order of K5 and K6 operation can short the antenna. Mounted on end")
relay("K7", "INB", "INB", "INM", "INM", "INM", "IN", "KC7", "Antenna disconnect, both poles in series (double break). Energized = connected (normal). Released on overload, mute and undervoltage: two open contacts between the antenna and the amplifier. No contact goes to ground")
a("D16", DIO, "1N4148", FP["D35"], {"1": "URLY", "2": "GND"}, "onsemi 1N4148", "Coil flyback diode for K5")
a("D18", DIO, "1N4148", FP["D35"], {"1": "VCC", "2": "GND"}, "onsemi 1N4148", "Coil flyback diode for K6")
a("D17", DIO, "1N4148", FP["D35"], {"1": "KZ7", "2": "KC7"}, "onsemi 1N4148", "K7 flyback, in series with zener D21 so the coil current collapses quickly")
a("D21", ("Device", "D_Zener"), "15V zener", FP["D35"], {"1": "KZ7", "2": "URLY"}, "onsemi 1N5245B (15 V, 0.5 W, DO-35)", "K7 flyback clamp: Q5 sees about 28 V at turn-off (rated 60 V)")
a("Q5", ("Transistor_FET", "2N7000"), "2N7000", FP["Q92"], {"1": "GND", "2": "GQ5", "3": "KC7"}, "onsemi 2N7000", "K7 driver, beside the relay")
a("R52", RES, "100k", FP["R"], {"1": "G7", "2": "GQ5"}, mfr25("100K"), "Gate divider with R53: 0.69 of the drive line, so a comparator low of up to 0.7 V cannot hold Q5 on")
a("R53", RES, "220k", FP["R"], {"1": "GQ5", "2": "GND"}, mfr25("220K"), "Gate divider; also holds Q5 off if the drive line is open")
a("C35", CAP, "1n C0G", FP["CK"], {"1": "GQ5", "2": "GND"}, "KEMET C315C102J1G5TA (candidate; confirm stock)", "RF filter at the gate, 70 us with the divider")
D.section("OVERLOAD SENSE: average clamp current (at the clamp)", 9)
a("R27", RES, "27", FP["R"], {"1": "CLS", "2": "GND"}, mfr25("27R"), "Clamp current sense, in the ground leg of the string that conducts on positive peaks. Carries nothing until the clamp conducts", gen="RCS")
a("D20", DIO, "1N4148", FP["D35"], {"2": "CLS", "1": "GND"}, "onsemi 1N4148", "Limits the sense voltage to one diode drop and carries the clamp current beyond that", gen="DCS")
a("R28", RES, "10k", FP["R"], {"1": "CLS", "2": "OVS"}, mfr25("10K"), "With C30 averages the clamp-current pulses (0.47 ms)", gen="ROV")
a("C30", CAP, "47n X7R", FP["CK"], {"1": "OVS", "2": "GND"}, "KEMET C320C473K5R5TA (candidate; confirm stock)", "Sense filter; makes the long line to the comparator a filtered DC line", gen="COV")
D.section("PROTECTION LOGIC: LM339 (detector, hold timer / latch, combiner, undervoltage), 2.5 V reference", 9)
a("R40", RES, "47", FP["R"], {"1": "VCC", "2": "VLOG"}, mfr25("47R"), "Logic supply from the 12 V rail, decoupled by C36")
a("C36", CPOL, "10u 25V", FP["E5"], {"1": "VLOG", "2": "GND"}, "Panasonic ECA-1EM100")
a("C37", CAP, "100n X7R", FP["CK"], {"1": "VLOG", "2": "GND"}, "KEMET C320C104K5R5TA", "At U2 pin 3")
a("U2", ("Comparator", "LM339"), "LM339", FP["DIP14"],
  {"2": "TRIPN", "4": "OVSF", "5": "VTHA", "1": "BH", "6": "THR", "7": "BP", "14": "G7", "8": "THR", "9": "GATE", "13": "GATE", "10": "VR25", "11": "UVS", "3": "VLOG", "12": "GND"},
  "TI LM339N (DIP-14)", "1: overload detector. 2: hold timer / latch. 3: combiner, drives K7 and the LED. 4: undervoltage lockout. Open-collector outputs")
a("U3", ("Reference_Voltage", "TL431LP"), "TL431 (2.5 V shunt)", FP["Q92"], {"1": "VR25", "2": "GND", "3": "VR25"}, "TI TL431ACLP or onsemi TL431ACLPG (TO-92)",
  "Reference and cathode are tied together on the board, so the two TO-92 pinouts in circulation (pins 1 and 3 swapped) both work; the middle pin is the anode in both")
a("R42", RES, "2.2k", FP["R"], {"1": "VLOG", "2": "VR25"}, mfr25("2K2"), "Reference bias, 4 mA. No capacitor on VR25 (the TL431 is unstable with 10 nF to a few uF)")
a("R29", RES, "1k", FP["R"], {"1": "OVS", "2": "OVSF"}, mfr25("1K"), "With C32 filters the sense line at the comparator")
a("C32", CAP, "1n C0G", FP["CK"], {"1": "OVSF", "2": "GND"}, "KEMET C315C102J1G5TA (candidate; confirm stock)")
a("R30", RES, "47k", FP["R"], {"1": "VR25", "2": "VTHA"}, mfr25("47K"), "Detector threshold divider: 43 mV, 47 mV with the hysteresis from R34")
a("R33", RES, "820", FP["R"], {"1": "VTHA", "2": "GND"}, mfr25("820R"), "Detector threshold divider. Raise to raise the trip level (1.2k gives about 1 dB more)")
a("R34", RES, "2.2M", FP["R"], {"1": "TRIPN", "2": "VTHA"}, mfr25("2M2"), "Detector hysteresis, about 4 mV")
a("R35", RES, "22k", FP["R"], {"1": "VLOG", "2": "TRIPN"}, mfr25("22K"), "Detector output pull-up")
a("C31", CAP, "0.47u film", FP["CF"], {"1": "VLOG", "2": "CT"}, "WIMA MKS2 0.47 uF 63 V, 5 mm pitch (candidate; confirm stock)",
  "Hold capacitor, from the logic supply so that the timer starts in the connected state at switch-on")
a("D22", DIO, "1N4148", FP["D35"], {"2": "CT", "1": "TRIPN"}, "onsemi 1N4148", "Detector output discharges the hold capacitor")
a("R31", RES, "3.3M", FP["R"], {"1": "CT", "2": "RTC"}, mfr25("3M3"), "Hold timing: about 1.4 s with C31 (AUTO)")
a("JP1", ("Connector_Generic", "Conn_01x03"), "TRIP 1-2 AUTO / 2-3 LATCH", FP["HDR3"], {"1": "VLOG", "2": "RTC", "3": "BH"}, "3-pin 2.54 mm header with shunt",
  "Shunt 2-3 (LATCH, the recommended default): stays disconnected until RESET or power is cycled. Shunt 1-2 (AUTO): reconnects about 1.4 s after a trip")
a("R32", RES, "1M", FP["R"], {"1": "CT", "2": "BP"}, mfr25("1M"), "Timer comparator input; with R36 gives about 1 V of hysteresis")
a("R36", RES, "10M", FP["R"], {"1": "BH", "2": "BP"}, mfr25("10M"), "Timer comparator hysteresis")
a("R43", RES, "22k", FP["R"], {"1": "VLOG", "2": "BH"}, mfr25("22K"), "Timer output pull-up: low while holding")
a("R44", RES, "100k", FP["R"], {"1": "VLOG", "2": "THR"}, mfr25("100K"), "Half-supply threshold for the timer and the combiner")
a("R45", RES, "100k", FP["R"], {"1": "THR", "2": "GND"}, mfr25("100K"))
a("C39", CAP, "100n X7R", FP["CK"], {"1": "THR", "2": "GND"}, "KEMET C320C104K5R5TA")
a("R46", RES, "100k", FP["R"], {"1": "VLOG", "2": "GATE"}, mfr25("100K"), "Permission node: high = antenna may be connected. Pulled low by the detector, the timer, the mute input or the undervoltage comparator")
a("D23", DIO, "1N4148", FP["D35"], {"2": "GATE", "1": "TRIPN"}, "onsemi 1N4148", "Detector disconnects at once, without waiting for the hold capacitor")
a("D24", DIO, "1N4148", FP["D35"], {"2": "GATE", "1": "BH"}, "onsemi 1N4148", "Timer / latch holds the antenna off")
a("R47", RES, "22k", FP["R"], {"1": "VLOG", "2": "G7"}, mfr25("22K"), "K7 drive line pull-up")
a("R37", RES, "3.3k", FP["R"], {"1": "VLOG", "2": "LA7"}, mfr25("3K3"), "OVERLOAD LED feed, 2.9 mA; lit whenever K7 is released")
a("J9", ("Connector_Generic", "Conn_01x02"), "OVERLOAD LED", FP["HDR2"], {"1": "LA7", "2": "G7"}, "2-pin 2.54 mm header", "1 = LED anode, 2 = LED cathode")
a("R48", RES, "75k", FP["R"], {"1": "VLOG", "2": "UVS"}, mfr25("75K"), "Undervoltage divider: K7 is released below about 9.1 V and allowed again above about 9.5 V")
a("R49", RES, "27k", FP["R"], {"1": "UVS", "2": "GND"}, mfr25("27K"))
a("R50", RES, "2.2M", FP["R"], {"1": "GATE", "2": "UVS"}, mfr25("2M2"), "Undervoltage hysteresis")
a("J11", ("Connector_Generic", "Conn_01x02"), "RESET", FP["HDR2"], {"1": "CT", "2": "RSTR"}, "2-pin 2.54 mm header", "Panel push-button, normally open: closes to clear a latched trip. It cannot reconnect the antenna while MUTE is asserted")
a("R51", RES, "10k", FP["R"], {"1": "RSTR", "2": "VLOG"}, mfr25("10K"), "Reset recharges C31 in about 5 ms")
D.section("MUTE INPUT (rear-panel jack to J10)", 9)
a("J10", ("Connector_Generic", "Conn_01x02"), "MUTE (ground to disconnect)", FP["HDR2"], {"1": "MUTE", "2": "GND"}, "2-pin 2.54 mm header",
  "Ground pin 1 (dry contact, open collector or open drain) to release K7. Assert at least 10 ms before RF")
a("C34", CAP, "10n X7R", FP["CK"], {"1": "MUTE", "2": "GND"}, "KEMET C320C103K5R5TA (candidate; confirm stock)", "RF bypass where the mute lead enters the board")
a("R41", RES, "2.2k", FP["R"], {"1": "MUTE", "2": "MUTEF"}, mfr25("2K2"), "Limits current if a voltage is applied to the mute lead")
a("C33", CAP, "100n X7R", FP["CK"], {"1": "MUTEF", "2": "GND"}, "KEMET C320C104K5R5TA", "Mute filter: asserts in 0.1 ms, releases in about 8 ms (contact-bounce cover)")
a("D25", DIO, "1N4148", FP["D35"], {"2": "GND", "1": "MUTEF"}, "onsemi 1N4148", "Clamps a negative voltage on the mute lead")
a("D19", DIO, "1N4148", FP["D35"], {"2": "GATE", "1": "MUTEF"}, "onsemi 1N4148", "Mute pulls the permission node low; a positive voltage on the mute lead is blocked")
D.section("10 dB INPUT ATTENUATOR (K2)", 9)
relay("K2", "IN", "BYP0", "AT_IN", "FA", "BYP0", "AT_OUT", "KC2", "Released = bypassed. Pad sits ahead of the clamp")
a("R15", RES, "200", FP["R10"], {"1": "AT_IN", "2": "GND"}, PR01("2000", "200 ohm"), "Pad input shunt, half (200 || 180 = 94.7 ohm, 2 W)", gen="RPI1")
a("R18", RES, "180", FP["R10"], {"1": "AT_IN", "2": "GND"}, PR01("1800", "180 ohm"), "Pad input shunt, half", gen="RPI2")
a("R16", RES, "160", FP["R10"], {"1": "AT_IN", "2": "AT_OUT"}, PR01("1600", "160 ohm"), "Pad series arm, half (160 || 130 = 71.7 ohm, 2 W)", gen="RPS1")
a("R23", RES, "130", FP["R10"], {"1": "AT_IN", "2": "AT_OUT"}, PR01("1300", "130 ohm"), "Pad series arm, half", gen="RPS2")
a("R17", RES, "200", FP["R10"], {"1": "AT_OUT", "2": "GND"}, PR01("2000", "200 ohm"), "Pad output shunt, half (200 || 180 = 94.7 ohm, 2 W)", gen="RPO1")
a("R39", RES, "180", FP["R10"], {"1": "AT_OUT", "2": "GND"}, PR01("1800", "180 ohm"), "Pad output shunt, half", gen="RPO2")
D.section("DIODE CLAMP (after the pad)", 9)
for k in range(4):
    a(f"D{k+1}", DIO, "1N4148", FP["D35"], {"2": "FA" if k == 0 else f"PA{k}", "1": f"PA{k+1}" if k < 3 else "CLS"}, "onsemi 1N4148", "This string returns to ground through the sense resistor R27" if k == 3 else "", gen=f"DPA{k}")
for k in range(4):
    a(f"D{k+5}", DIO, "1N4148", FP["D35"], {"2": "GND" if k == 0 else f"PB{k}", "1": f"PB{k+1}" if k < 3 else "FA"}, "onsemi 1N4148", gen=f"DPB{k}")
D.section("AM BROADCAST BAND-STOP (K3)", 9)
relay("K3", "FA", "BYP1", "BS_IN", "FC", "BYP1", "BS_OUT", "KC3", "Released = bypassed")
a("L4", IND, "15u", FP["LT"], {"1": "BS_IN", "2": "S1"}, "Micrometals T50-1, 39 turns AWG 28 (trim on the VNA)", gen="LS1")
a("C8", CAP, "3.3n C0G", FP["CK"], {"1": "BS_IN", "2": "S1"}, "KEMET Goldmax C0G 5%, 2.5 mm pitch (candidate; confirm stock)", gen="CS1")
a("L5", IND, "4.7u", FP["LT"], {"1": "S1", "2": "SX3"}, "Micrometals T50-1, 22 turns AWG 26 (trim on the VNA)", gen="LS2")
a("C9", CAP, "5.6n C0G", FP["CK"], {"1": "SX3", "2": "GND"}, "KEMET Goldmax C0G 5%, 2.5 mm pitch (candidate; confirm stock)", gen="CS2")
a("L6", IND, "10u", FP["LT"], {"1": "S1", "2": "BS_OUT"}, "Micrometals T50-1, 32 turns AWG 26 (trim on the VNA)", gen="LS3")
a("C10", CAP, "1.5n C0G", FP["CK"], {"1": "S1", "2": "BS_OUT"}, "KEMET Goldmax C0G 5%, 2.5 mm pitch (candidate; confirm stock)", gen="CS3")
D.section("2 MHz HIGH-PASS (K4)", 9)
relay("K4", "FC", "BYP2", "HP_IN", "FB", "BYP2", "HP_OUT", "KC4", "Released = bypassed")
a("C11", CAP, "1.5n C0G", FP["CK"], {"1": "HP_IN", "2": "H1"}, "KEMET Goldmax C0G 5%, 2.5 mm pitch (candidate; confirm stock)", gen="CH1")
a("L7", IND, "3.3u", FP["LT"], {"1": "H1", "2": "GND"}, "Micrometals T50-1, 18 turns AWG 26 (trim on the VNA)", gen="LH1")
a("C12", CAP, "910p C0G", FP["CK"], {"1": "H1", "2": "H2"}, "KEMET Goldmax C0G 5%, 2.5 mm pitch (candidate; confirm stock)", gen="CH2")
a("L8", IND, "3.3u", FP["LT"], {"1": "H2", "2": "GND"}, "Micrometals T50-1, 18 turns AWG 26 (trim on the VNA)", gen="LH2")
a("C13", CAP, "1.5n C0G", FP["CK"], {"1": "H2", "2": "HP_OUT"}, "KEMET Goldmax C0G 5%, 2.5 mm pitch (candidate; confirm stock)", gen="CH3")
D.section("FIXED LOW-PASS (Build A values; L1-L3 VNA-selected)", 9)
a("C4", CAP, "43p C0G 5%", FP["CK"], {"1": "FB", "2": "GND"}, "KEMET C325C430JAG5TA", gen="CF1")
a("L1", IND, "220n", FP["LAX"], {"1": "FB", "2": "F2"}, "Bourns 78FR22K-RC (VNA-selected)", gen="LF1")
a("C5", CAP, "100p C0G 2%", FP["CK"], {"1": "F2", "2": "GND"}, "KEMET C315C101G1G5TA", gen="CF2")
a("L2", IND, "270n", FP["LAX"], {"1": "F2", "2": "F3"}, "Bourns 78FR27K-RC (VNA-selected)", gen="LF2")
a("C6", CAP, "100p C0G 2%", FP["CK"], {"1": "F3", "2": "GND"}, "KEMET C315C101G1G5TA", gen="CF3")
a("L3", IND, "220n", FP["LAX"], {"1": "F3", "2": "TP"}, "Bourns 78FR22K-RC (VNA-selected)", gen="LF3")
a("C7", CAP, "27p C0G 5%", FP["CK"], {"1": "TP", "2": "CFD"}, "KEMET Goldmax C0G 27 pF 5%, 2.5 mm pitch (candidate; confirm stock)", "Rev E.3: 27 pF (was 43 pF) to absorb the larger input capacitance of the PXT2222A", gen="CF4")
a("R56", RES, "22", FP["RV"], {"1": "CFD", "2": "GND"}, mfr25("22R"), "Rev E.3 damper, in series with C7. T1's leakage inductance resonates with C7 between about 90 and 220 MHz, where Q1's input lowers the damping; this resistor damps that mode for any leakage from 15 to 200 nH in simulation. Tuning range 10 to 47 ohm. Mounted on end", gen="RCF4")
D.section("STEP-UP TRANSFORMER AND FOLLOWERS", 9)
a("T1", ("Device", "Transformer_1P_1S"), "1:2 autotransformer, 8T bifilar", FP["T1L"], {"1": "TP", "2": "GND", "3": "S", "4": "TP"},
  "Fair-Rite 2873000202 (BN-73-202), 8 bifilar turns of AWG 30; footprint takes a larger core",
  "Ruthroff 1:4: winding A (1-2) from input to ground, winding B (4-3) from input up to S, wound as a twisted pair, series-aiding", gen="LP+LSEC")
a("R1", RES, "220", FP["R"], {"1": "S", "2": "GND"}, mfr25("220R"), "Sets the input match", gen="RT")
a("C14", CAP, "1u film", FP["CF"], {"1": "S", "2": "B1C"}, "WIMA MKS2 1.0 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen="CC1")
a("R2", RES, "4.7k", FP["R"], {"1": "B1C", "2": "VCD"}, mfr25("4K7"), "Bias from the decoupled collector rail", gen="RQ1A")
a("R3", RES, "5.6k", FP["R"], {"1": "B1C", "2": "GND"}, mfr25("5K6"), gen="RQ1B")
a("R4", RES, "68", FP["RV"], {"1": "B1C", "2": "B1Q"}, mfr25("68R"), "Base stopper, mounted on end beside Q1's base pad. Tuning range 47 to 100 ohm; a ferrite bead can be slipped over the bare lead", gen="RS1")
a("Q1", QPX, "PXT2222A", FP["QRF"], {"2": "VCD", "3": "B1Q", "1": "E1Q"}, PXT, "14 mA. Rev E.3: PXT2222A in place of the discontinued BFQ19S. PIN 1 IS THE EMITTER", gen="XQ1")
a("R5", RES, "390", FP["RV"], {"1": "E1Q", "2": "GND"}, mfr25("390R"), "14 mA. Mounted on end", gen="RE1Q")
a("R6", RES, "22", FP["RV"], {"1": "E1Q", "2": "B2Q"}, mfr25("22R"), "Base stopper, mounted on end beside Q2's base pad. Tuning range 15 to 47 ohm; a ferrite bead can be slipped over the bare lead", gen="RS2")
a("Q2", QPX, "PXT2222A", FP["QRF"], {"2": "VCD", "3": "B2Q", "1": "E2Q"}, PXT, "39 mA. PIN 1 IS THE EMITTER", gen="XQ2")
a("D26", DIO, "1N4148", FP["D35"], {"2": "E1Q", "1": "B1C"}, "onsemi 1N4148", "Limits Q1's reverse base-emitter voltage during an overload. Anode 3 mm from Q1's emitter pad, cathode on the far side of the stopper R4. Fitted by default from rev E.3 (with the PXT2222A the model is stable with it in place)", gen="DBE1")
a("D27", DIO, "1N4148", FP["D35"], {"2": "E2Q", "1": "E1Q"}, "onsemi 1N4148", "Limits Q2's reverse base-emitter voltage during an overload. Anode 3 mm from Q2's emitter pad, cathode on the far side of the stopper R6. Fitted by default from rev E.3", gen="DBE2")
a("R7", RES, "4.7", FP["R"], {"1": "VCC", "2": "VCD"}, mfr25("4R7"), "Sits across the bus rail with one pad on the VCC rail", gen="RVD")
a("C15", CAP, "100n X7R", FP["CK"], {"1": "VCD", "2": "GND"}, "KEMET C320C104K5R5TA", "At Q1", gen="CVD")
a("C24", CAP, "100n X7R", FP["CK"], {"1": "VCD", "2": "GND"}, "KEMET C320C104K5R5TA", "At Q2")
a("Q3", Q92, "2N4401", FP["Q92"], {"3": "E2Q", "2": "SBD", "1": "SED"}, N4401, "Current sink, 39 mA", gen="QSD")
a("D28", SCH, "1N5711", FP["D35"], {"1": "E2Q", "2": "SBD"}, "STMicroelectronics 1N5711 (DO-35 Schottky; BAT42 or BAT43 also fit)",
  "Rev E.2: keeps the current sink Q3 out of saturation (anode on its base, cathode on its collector). Without it the overload simulation shows Q3 leaving saturation with a 200 to 360 mA pulse through Q2 on every cycle above about +16 dBm", gen="DBK")
a("R8", RES, "27", FP["R"], {"1": "SED", "2": "GND"}, mfr25("27R"), gen="RSED")
a("R9", RES, "100", FP["R"], {"1": "SBD", "2": "VREF"}, mfr25("100R"), "Bridges the bus and VCC rails down to the VREF feed", gen="RSBD")
D.section("BUS FEED (2.2 ohm to each half of the bus)", 9)
a("C16", CAP, "2.2u film", FP["CF7"], {"1": "E2Q", "2": "BUS"}, "KEMET R82CC4220DQ70J", gen="C7")
a("R10", RES, "2.2", FP["R"], {"1": "BUS", "2": "BUSA"}, mfr25("2R2"), "Ports 1-4", gen="RB1")
a("R11", RES, "2.2", FP["R"], {"1": "BUS", "2": "BUSB"}, mfr25("2R2"), "Ports 5-8", gen="RB2")
D.section("SINK REFERENCE", 9)
a("R12", RES, "1.5k", FP["R"], {"1": "VCC", "2": "VREF"}, mfr25("1K5"), "6.8 mA: about 5 mA in the LED after the nine sink bases take theirs", gen="RREF")
a("D9", LED, "red LED (1.8 V)", FP["LED"], {"2": "VREF", "1": "GND"}, "standard red 3 mm LED, e.g. Kingbright WP710A10ID", "Sink reference, not an indicator; its tempco tracks Vbe", gen="DREF")
a("C17", CPOL, "10u 25V", FP["E5"], {"1": "VREF", "2": "GND"}, "Panasonic ECA-1EM100", gen="CVR")
D.section("15 V DC INPUT, FILTER AND 12 V REGULATOR", 9)
a("J6", ("Connector", "Barrel_Jack_Switch"), "15 V DC IN (14.5-18 V, 2.0 mm pin, centre +)", FP["DCJ"], {"1": "J6A", "2": "J6B", "3": "J6B"}, "Same Sky (CUI) PJ-102AH", "Left edge. 1 = centre pin, 2 = sleeve, 3 = sleeve switch. Jack is rated 24 V")
a("F1", ("Device", "Polyfuse"), "0.9A PTC 30V", FP["PTC"], {"1": "J6A", "2": "UINA"}, "Littelfuse RUEF090", "0.07 to 0.12 ohm (0.22 after a trip); body 7.4 x 3.0, 5.1 mm leads")
a("D11", ("Device", "D_Zener"), "P6KE27A", FP["D15"], {"1": "UINA", "2": "J6B"}, "Littelfuse P6KE27A (unidirectional)",
  "Surge clamp (stand-off 23.1 V, 37.5 V max at 16 A) and reverse-polarity shunt: a reversed supply forward-biases it and trips F1")
a("C27", CAP, "100n X7R", FP["CK"], {"1": "UINA", "2": "J6B"}, "KEMET C320C104K5R5TA", "RF bypass across the supply leads at the jack, ahead of the chokes")
a("L9", IND, "100u 1A", FP["LRAD"], {"1": "UINA", "2": "UINB"}, "Bourns RLB0914-101KL", "Differential-mode choke, positive leg. 8.7 mm dia, 5.0 mm leads, 0.28 ohm max")
a("L10", ("Device", "L_Coupled_1243"), "2.5mH CM 2.4A", FP["CMC"], {"1": "UINB", "4": "UIN", "2": "J6B", "3": "GND"}, "Bourns 8102-RC",
  "Common-mode choke, both supply legs: 0.09 ohm per winding. Windings assumed 1-4 and 2-3: CHECK WITH A METER before fitting; if they are 1-2 and 3-4 it would short the supply")
a("C26", CPOL, "470u 50V", FP["E10"], {"1": "UIN", "2": "GND"}, "Panasonic ECA-1HM471 (10 x 20 mm, 5.0 mm leads)", "Reservoir after the chokes; 50 V: above the 37.5 V the TVS can let through")
a("C19", CAP, "100n X7R", FP["CK"], {"1": "UIN", "2": "GND"}, "KEMET C320C104K5R5TA", "At the regulator input pin")
a("U1", ("Regulator_Linear", "L7812"), "LM2940CT-12", FP["U1"], {"1": "UIN", "2": "GND", "3": "VCC"}, "TI LM2940CT-12/NOPB", "Low-dropout. Sits in the channel of HS1. About 1.7 W at 15 V in, 3.2 W at 18 V")
a("HS1", ("Mechanical", "Heatsink_Pad"), "SK104 25.4", FP["HS"], {"1": "GND"}, "Fischer Elektronik SK 104 25,4 STC (14 K/W, 34.9 x 12.7 x 25.4 mm, solder pins)", "U1 heatsink, grounded. Screw or clip U1 to the web with thermal compound")
a("R24", RES, "0.33", FP["R"], {"1": "VCC", "2": "C20P"}, "0.33 ohm 5% 0.5 W metal film, axial, body up to 6.5 x 2.5 mm (candidate: Yageo FMP-50 or Vishay PR01 series; confirm stock)",
  "Sets a known minimum ESR for the LM2940 output network; the capacitor maker gives only a maximum. Not wirewound", gen="RD20")
a("C20", CPOL, "47u 25V", FP["E5"], {"1": "C20P", "2": "GND"}, "Panasonic EEU-FR1E470 (impedance 0.30 ohm MAXIMUM at 100 kHz, 20 C; 5 x 11, 2.0 mm leads)", "LM2940 output capacitor, in series with R24. Needs 22 uF minimum and 0.1 to 1 ohm ESR for the whole network")
a("C21", CAP, "100n X7R", FP["CK"], {"1": "VCC", "2": "GND"}, "KEMET C320C104K5R5TA")
a("R26", RES, "0.33", FP["R"], {"1": "VCC", "2": "C22P"}, "0.33 ohm 5% 0.5 W metal film, axial, body up to 6.5 x 2.5 mm (candidate: Yageo FMP-50 or Vishay PR01 series; confirm stock)", "Damps C22: in 2 oz copper the rail trace is too low in resistance to do it", gen="RD22")
a("C22", CPOL, "47u 25V", FP["E5"], {"1": "C22P", "2": "GND"}, "Panasonic EEU-FR1E470 (impedance 0.30 ohm MAXIMUM at 100 kHz, 20 C; 5 x 11, 2.0 mm leads)", "Far end of the port VCC rail, in series with R26")
a("C23", CAP, "100n X7R", FP["CK"], {"1": "VCC", "2": "GND"}, "KEMET C320C104K5R5TA", "Far end of the port VCC rail")
a("R25", RES, "4.7", FP["R"], {"1": "VCC", "2": "URLY"}, mfr25("4R7"), "Feeds the relay coils and panel LEDs from the regulated rail; with C25 keeps relay switching off the amplifier rail")
a("C28", CAP, "100n X7R", FP["CK"], {"1": "URLY", "2": "GND"}, "KEMET C320C104K5R5TA", "RF bypass on the relay rail at the K4 end: the rail runs past both switched filters and must not carry RF round them")
a("C29", CAP, "100n X7R", FP["CK"], {"1": "URLY", "2": "GND"}, "KEMET C320C104K5R5TA", "RF bypass on the relay rail at the K1 end")
a("C25", CPOL, "100u 25V", FP["E63"], {"1": "URLY", "2": "GND"}, "Panasonic ECA-1EM101 (6.3 x 11.2 mm, 2.5 mm leads)", "Relay and indicator rail, about 11.6 V with everything on")
D.section("RELAY COILS, FRONT-PANEL HEADER AND INDICATOR FEEDS", 9)
a("J7", ("Connector_Generic", "Conn_02x05_Odd_Even"), "PANEL 2x5", FP["HDR10"],
  {"1": "GND", "2": "LEDA", "3": "KC1", "4": "LA1", "5": "KC2", "6": "LA2", "7": "KC3", "8": "LA3", "9": "KC4", "10": "LA4"},
  "Wurth 61201021621 or any shrouded, keyed 2x5 2.54 mm box header (candidate; confirm stock)",
  "1 GND, 2 POWER LED +, then pairs: 3/4 ANT (KC1 / LED +), 5/6 ATT, 7/8 AM REJECT, 9/10 HPF. NOT compatible with the rev B six-pin harness")
for i in range(4):
    a(f"D{12+i}", DIO, "1N4148", FP["D35"], {"1": "URLY", "2": f"KC{i+1}"}, "onsemi 1N4148", f"Coil flyback diode for K{i+1}; also limits the reverse voltage on that LED to one diode drop")
a("R13", RES, "3.3k", FP["R"], {"1": "URLY", "2": "LEDA"}, mfr25("3K3"), "POWER LED feed, 2.9 mA; lit means the 12 V rail is up")
for i, n in enumerate(["ANT B", "ATT", "AM REJECT", "HPF"]):
    a(f"R{19+i}", RES, "3.3k", FP["R"], {"1": "URLY", "2": f"LA{i+1}"}, mfr25("3K3"), f"{n} LED feed, 2.9 mA: the panel LED goes from LA{i+1} (anode) to KC{i+1} (cathode), across the coil of K{i+1}")
D.section("TEST POINTS, SHIELD FENCES AND MOUNTING", 9)
# (net, silkscreen label). The label is the expected reading, so the bring-up sheet is on the board.
TESTPOINTS = [("VCC", "12V"), ("VREF", "1.8V"), ("E2Q", "4.4V"), ("E1Q", "5.2V"), ("GND", "GND"), ("UINA", "RAW IN"), ("UIN", "REG IN"),
              ("VCC", "12V FAR"), ("URLY", "RLY 11.5V"), ("GND", "GND"), ("GND", "GND"), ("GND", "GND"),
              ("VR25", "2.50V"), ("G7", "K7 DRV"), ("OVS", "OVS 0V"), ("CT", "HOLD")]
for i, (n, lab) in enumerate(TESTPOINTS):
    a(f"TP{i+1}", TPS, lab, FP["TP"], {"1": n}, "Keystone 5000 (red) or 5001 (black, for GND)", f"Loop test point on {n}")
a("FN1", MHS, "shield fence", FP["FN8"], {"1": "GND"}, "brass or tinplate strip, about 12 mm high", "Between the band-stop and high-pass filters; optional")
a("FN2", MHS, "shield fence", FP["FN4"], {"1": "GND"}, "brass or tinplate strip, about 12 mm high", "Between the attenuator and the band-stop filter; optional")
for i in range(6):
    a(f"MH{i+1}", MHS, "M3", FP["MH"], {"1": "GND"}, "-")
for i in range(1, 9):
    b = 100 + i * 10; bus = "BUSA" if i <= 4 else "BUSB"
    D.section(f"PORT {i}", 9)
    a(f"C{b}", CAP, "220n film", FP["CF"], {"1": bus, "2": f"PI{i}"}, "WIMA MKS2 0.22 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen=f"CI{i}")
    a(f"R{b}", RES, "220", FP["R"], {"1": f"PI{i}", "2": f"B{i}"}, mfr25("220R"), "Base stopper: mount at the transistor. 220 ohm in rev E.3 (100 before): damps the band-edge peak near 60 MHz. Do not fit less than 180 ohm", gen=f"RI{i}")
    a(f"R{b+1}", RES, "3.3k", FP["R"], {"1": f"B{i}", "2": "VCC"}, mfr25("3K3"), gen=f"RBA{i}")
    a(f"R{b+2}", RES, "4.7k", FP["R"], {"1": f"B{i}", "2": "GND"}, mfr25("4K7"), gen=f"RBB{i}")
    a(f"R{b+3}", RES, "4.7", FP["R"], {"1": "VCC", "2": f"VR{i}"}, mfr25("4R7"), gen=f"RV{i}")
    a(f"C{b+1}", CAP, "100n X7R", FP["CK"], {"1": f"VR{i}", "2": "GND"}, "KEMET C320C104K5R5TA", gen=f"CV{i}")
    a(f"R{b+4}", RES, "0R link", FP["R"], {"1": f"VR{i}", "2": f"VC{i}"}, "wire link / " + mfr25("33R"), "Fit a wire link for the plain stage; 33 ohm for push-pull", gen=f"RCW{i}")
    a(f"Q{b}", QPX, "PXT2222A", FP["QRF"], {"2": f"VC{i}", "3": f"B{i}", "1": f"E{i}"}, PXT, "32 mA. PIN 1 IS THE EMITTER", gen=f"XQP{i}")
    a(f"Q{b+1}", Q92, "2N4401", FP["Q92"], {"3": f"E{i}", "2": f"SBP{i}", "1": f"SEP{i}"}, N4401, "Current sink", gen=f"QSP{i}")
    a(f"R{b+5}", RES, "33", FP["R"], {"1": f"SEP{i}", "2": "GND"}, mfr25("33R"), gen=f"RSEP{i}")
    a(f"TP{b}", TPS, "1.07V", FP["TP"], {"1": f"SEP{i}"}, "Keystone 5000 (red) or 5001 (black, for GND)", f"Port {i} bias: volts across R{b+5} (33 ohm); 1.07 V = 32 mA, 0.92 to 1.28 V is inside the predicted spread")
    a(f"R{b+6}", RES, "100", FP["R"], {"1": f"SBP{i}", "2": "VREF"}, mfr25("100R"), "1k for push-pull", gen=f"RSBP{i}")
    a(f"C{b+2}", CAP, "10n", FP["CK"], {"1": f"VC{i}", "2": f"SWP{i}"}, "KEMET Goldmax 10 nF X7R (candidate)", "Push-pull option only: do not fit for the plain stage", gen=f"CWP{i}", dnp=True)
    a(f"R{b+7}", RES, "68", FP["R"], {"1": f"SWP{i}", "2": f"SBP{i}"}, mfr25("68R"), "Push-pull option only: do not fit for the plain stage", gen=f"RWSP{i}", dnp=True)
    a(f"R{b+8}", RES, "47", FP["R"], {"1": f"E{i}", "2": f"OC{i}"}, mfr25("47R"), "Sets the 50 ohm output match", gen=f"RO{i}")
    a(f"C{b+3}", CAP, "1u film", FP["CF"], {"1": f"OC{i}", "2": f"P{i}"}, "WIMA MKS2 1.0 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen=f"CO{i}")
    a(f"R{b+9}", RES, "10k", FP["R"], {"1": f"P{i}", "2": "GND"}, mfr25("10K"), "Bleeds static off an unconnected output")
    a(f"J{b}", COAX, f"OUT {i}", FP["BNC"], {"1": "PJ1" if i == 1 else f"P{i}", "2": "GND"}, BNC_MPN, "Rear edge" + ("; reaches the amplifier or the bypass line through K6" if i == 1 else ""))
D.flags = ["GND", "UIN", "VLOG"]      # VLOG is fed through R40 and powers U2: the flag states that the net is driven      # VCC is driven by U1's power-output pin and must not carry a PWR_FLAG as well
D.paper = ("A1", 841.0, 594.0)
D.notes = ("Single 8-port board, rev E.3. Net names = sim/amc21/mc2.py node names; SimName field = simulation element.\\n"
           "Relays released: antenna A, attenuator out, both switched filters out. Panel toggles ground the KC lines (J7 pins 3, 5, 7, 9).\\n"
           "Supply: 15 V DC linear wall supply (14.5 to 18 V under load). Relays and LEDs run from the regulated rail through R25. 2 oz copper.\\n"
           "Panel LEDs: anode to LAn, cathode to KCn (commanded state, not contact closure). POWER LED: anode J7-2, cathode J7-1.\\n"
           "Plain port stage: wire link at Rx4, 100 ohm at Rx6, leave Cx2 and Rx7 out. Push-pull option: Rx4 = 33, Rx6 = 1k, Cx2 = 10n, Rx7 = 68.\\n"
           "Defaults: JP1 on 2-3 (LATCH), JP2 on 2-3 (power-off bypass OFF).\\n"
           "Rev E.3: all ten followers are PXT2222A (SOT-89, pin 1 = EMITTER, 3 = base: the mirror image of the BFQ19S). D26, D27 fitted. R56 damps the T1 leakage resonance.\\n"
           "Simulated design, hardware unbuilt.")
# Parts that are not on the board: front panel, harness, enclosure. (qty, item, part, note)
import mech as _M
D.offboard = [
 (4, "Toggle switch, SPDT on-on, maintained, solder lug, 1/4-40 bushing (6.35 mm hole)", "E-Switch 100SP1T1B1M1QEH", "ANT, ATT, AM REJECT, HPF. Centre lug to GND, one end lug to KCn. The C&K 7101SYZQE of earlier revisions also fits"),
 (1, "LED 3 mm green, diffused", "Kingbright WP710A10SGD (candidate; confirm stock)", "POWER"),
 (2, "LED 3 mm red, diffused", "Kingbright WP710A10ID", "ANT B, OVERLOAD"),
 (3, "LED 3 mm yellow, diffused", "Kingbright WP710A10YD (candidate; confirm stock)", "ATT, AM REJECT, HPF"),
 (6, "LED panel clip for 3 mm LED, 4.4 mm hole, panel up to 3 mm", "Kingbright RTC-31", "Sized for Kingbright LEDs"),
 (1, "IDC socket 2x5, 2.54 mm, with strain relief", "Wurth 61201023021 (candidate; confirm stock)", "Mates with J7"),
 (1, "2-way 2.54 mm socket housing with two wires, about 250 mm", "any", "J9 to the OVERLOAD LED"),
 (1, "Phono (RCA) jack, panel mount, 1/4 in (6.35 mm) hole, with ground lug", "Switchcraft 3501FP or equivalent (candidate; confirm stock)", "MUTE, rear panel. Twisted pair to J10"),
 (1, "2-way 2.54 mm socket housing with two wires, about 300 mm", "any", "J10 to the MUTE jack"),
 (1, "Push-button, momentary, normally open, panel mount, 1/4 in (6.35 mm) hole", "any", "RESET, front panel, to J11"),
 (1, "2-way 2.54 mm socket housing with two wires, about 300 mm", "any", "J11 to the RESET button"),
 (2, "Jumper shunt, 2.54 mm", "any", "JP1 (set to 2-3, LATCH) and JP2 (set to 2-3, bypass OFF)"),
 (1, "Flat ribbon cable, 10-way, 1.27 mm pitch, about 200 mm", "3M 3365/10 or equivalent", "J7 to the panel"),
 (1, f"Aluminium chassis 12 x 8 x 2.5 in ({_M.CH_W} x {_M.CH_D} x {_M.CH_H} mm), 0.05 in wall", "Hammond 1444-12825", "Enclosure, used open side up"),
 (1, "Aluminium plate for the above", "Hammond 1434-22", "Lid"),
 (1, f"Aluminium sheet {_M.PLATE_T} mm, {_M.PLATE_L:.1f} x {_M.PLATE_H:.1f} mm", "cut and drilled to panel/chassis_drilling.pdf", "Connector plate, inside the side wall over the window"),
 (len(_M.PLATE_SCREWS), "M3 x 8 pan-head screw, nut and star washer", "any", "Connector plate to the side wall"),
 (6, f"M3 x {_M.STANDOFF:.0f} mm threaded standoff, brass or aluminium, with M3 screws", "any", "Board mounting, bonds board ground to the chassis"),
 (1, "Resistor 2.2 k, 0.25 W", "any", "Bring-up only: temporary load across the 12 V rail"),
]
