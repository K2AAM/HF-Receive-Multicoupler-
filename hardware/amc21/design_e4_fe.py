"""Rev E.4 stage 2: the E.3 front end, protection logic, mute, power-off bypass and indicators, re-referenced to the TMC negative rail.
Called from design_e4.py. RF parts and values are E.3's (hardware/amc21/design_single.py) unless noted; designators are 7xx (RF front end)
and 8xx (logic), so nothing collides with the TMC-numbered core.

Rail convention (the whole board): GND = most positive (chassis). VLOG = -12 V (U602). Logic is the E.3 logic MIRRORED between rails:
every E.3 'top' connection (+12 V) goes to GND and every E.3 'bottom' connection (0 V) goes to the logic rail VLGF (-12 V via R801).
Comparator V+ = GND, V- = VLGF; open-collector 'low' = -12 V; pull-ups go to GND. Relay coils: '+' (pin 1) to GND, pin 12 pulled to the relay
rail URLY (-12 V via R802) to energize. Signals that are referenced to RF ground (clamp current, mute contact) are interfaced explicitly:
  overload sense: the clamp string that conducts on NEGATIVE peaks returns through R727, so the sense voltage is below GND; comparators are
                  TI TLV1702 (input range includes both rails), threshold from a TL431 reference 2.50 V BELOW GND (cathode at GND);
  mute input:     an NPN inverter (Q801) turns a closure to GND, or a positive voltage, into a pull of the permission node to -12 V;
                  optocoupler U803 is a DNP alternative for ground-loop isolation;
  undervoltage:   divider from GND to the RF rail VM against the -2.50 V reference."""
from common import *
LM393 = ("Comparator", "LM393"); TLV = "TI TLV1702AIDGKR (dual, rail-to-rail inputs, 36 V, open collector; VSSOP-8 = MSOP-8)"
FP_MSOP = "Package_SO:MSOP-8_3x3mm_P0.65mm"
def PR01(code, what): return f"Vishay PR0100010{code}JR500 (PR01 metal film, 1 W, 5 %; {what})"
def add_frontend(D):
    a = D.add
    def relay(ref, com1, nc1, no1, com2, nc2, no2, ctl, note):
        a(ref, RLY, "EC2-12NU", "amc21:Relay_DPDT_Kemet_EC2", {"1": "GND", "12": ctl, "4": com1, "3": nc1, "5": no1, "9": com2, "10": nc2, "8": no2}, RLY_MPN,
          note + ". Coil: pin 1 (+) to GND, pin 12 to the -12 V relay rail to energize")
    D.section("STAGE 2 - ANTENNA INPUTS, A/B SELECT (K701), POWER-OFF BYPASS (K705/K706), ANTENNA DISCONNECT (K707)", 9)
    a("J8", COAX, "ANT B", FP["BNC"], {"1": "ANTB", "2": "GND"}, BNC_MPN, "Left edge")
    a("GDT701", ("Device", "GDT_2Pin"), "90V", FP["GDT"], {"1": "ANTA", "3": "GND"}, "Bourns 2027-09-BLF")
    a("GDT702", ("Device", "GDT_2Pin"), "90V", FP["GDT"], {"1": "ANTB", "3": "GND"}, "Bourns 2027-09-BLF")
    relay("K701", "INA", "ANTA", "ANTB", "TERM", "ANTB", "ANTA", "KC1", "Antenna select: released = A; second pole terminates the unused antenna")
    a("R714", RES, "100", FP["R10"], {"1": "TERM", "2": "GND"}, PR01("1000", "100 ohm"), "Unselected-antenna load, half")
    a("R738", RES, "100", FP["R10"], {"1": "TERM", "2": "GND"}, PR01("1000", "100 ohm"), "Unselected-antenna load, half")
    relay("K705", "INA", "BYPA", "INB", "BYPA", "BYPA", "BYPA", "URLY", "Energized whenever powered. Released: antenna to JP702 (power-off bypass)")
    a("JP702", ("Connector_Generic", "Conn_01x03"), "BYPASS 1-2 ON / 2-3 OFF", FP["HDR3"], {"1": "BYPA", "2": "BYPL", "3": "GND"}, "3-pin header + shunt", "As E.3 JP2. Default 2-3 (OFF)")
    relay("K706", "BYPL", "BYPL", "BT6", "PJ1", "BYPL", "P1", "URLY", "OUT 1 changeover: energized = amplifier, released = bypass line")
    a("R755", RES, "51", FP["RV"], {"1": "BT6", "2": "GND"}, mfr25("51R"), "Terminates the bypass line while powered")
    relay("K707", "INB", "INB", "INM", "INM", "INM", "IN", "KC7", "Antenna disconnect, double break. Energized = connected; released on overload, mute, undervoltage and power-off")
    a("D716", DIO, "1N4148", FP["D35"], {"1": "GND", "2": "URLY"}, "onsemi 1N4148", "K705 flyback (cathode GND)")
    a("D718", DIO, "1N4148", FP["D35"], {"1": "GND", "2": "URLY"}, "onsemi 1N4148", "K706 flyback (cathode GND)")
    a("D717", DIO, "1N4148", FP["D35"], {"1": "KZ7", "2": "KC7"}, "onsemi 1N4148", "K707 flyback, in series with zener D721")
    a("D721", ("Device", "D_Zener"), "15V zener", FP["D35"], {"1": "GND", "2": "KZ7"}, "onsemi 1N5245B", "K707 fast release clamp: Q805 sees about 27 V at turn-off (rated 60 V)")
    a("Q805", ("Transistor_FET", "2N7000"), "2N7000", FP["Q92"], {"1": "URLY", "2": "GQ5", "3": "KC7"}, "onsemi 2N7000", "K707 driver: source on the -12 V relay rail")
    a("R852", RES, "100k", FP["R"], {"1": "G7", "2": "GQ5"}, mfr25("100K"), "Gate divider (as E.3 R52)")
    a("R853", RES, "220k", FP["R"], {"1": "GQ5", "2": "URLY"}, mfr25("220K"), "Holds Q805 off if the drive line is open")
    a("C835", CAP, "1n C0G", FP["CK"], {"1": "GQ5", "2": "URLY"}, "KEMET C315C102J1G5TA (candidate; confirm stock)", "RF filter at the gate")
    D.section("STAGE 2 - 10 dB ATTENUATOR (K702) AND DIODE CLAMP WITH OVERLOAD SENSE", 9)
    relay("K702", "IN", "BYP0", "AT_IN", "FA", "BYP0", "AT_OUT", "KC2", "Released = bypassed")
    for ref, n1, n2, val, code, nt in (("R715", "AT_IN", "GND", "200", "2000", "input shunt half"), ("R718", "AT_IN", "GND", "180", "1800", "input shunt half"),
                                       ("R716", "AT_IN", "AT_OUT", "160", "1600", "series half"), ("R723", "AT_IN", "AT_OUT", "130", "1300", "series half"),
                                       ("R717", "AT_OUT", "GND", "200", "2000", "output shunt half"), ("R739", "AT_OUT", "GND", "180", "1800", "output shunt half")):
        a(ref, RES, val, FP["R10"], {"1": n1, "2": n2}, PR01(code, f"{val} ohm"), f"10 dB pad, {nt} (E.3 values)")
    # String A now conducts on NEGATIVE peaks and returns through the sense resistor (sense voltage below GND); string B conducts on positive peaks
    for k in range(4):
        an = f"PA{k+1}" if k < 3 else "CLS"; ca = "FA" if k == 0 else f"PA{k}"
        a(f"D70{k+1}", DIO, "1N4148", FP["D35"], {"1": ca, "2": an}, "onsemi 1N4148", "Clamp string A (negative peaks) -> R727" if k == 3 else "Clamp string A")
    for k in range(4):
        an = "FA" if k == 0 else f"PB{k}"; ca = f"PB{k+1}" if k < 3 else "GND"
        a(f"D70{k+5}", DIO, "1N4148", FP["D35"], {"1": ca, "2": an}, "onsemi 1N4148", "Clamp string B (positive peaks) to GND")
    a("R727", RES, "27", FP["R"], {"1": "CLS", "2": "GND"}, mfr25("27R"), "Clamp-current sense: CLS goes NEGATIVE while string A conducts")
    a("D720", DIO, "1N4148", FP["D35"], {"1": "GND", "2": "CLS"}, "onsemi 1N4148", "Limits the sense voltage to one diode drop below GND")
    a("R728", RES, "10k", FP["R"], {"1": "CLS", "2": "OVS"}, mfr25("10K"), "Averaging with C730 (0.47 ms)")
    a("C730", CAP, "47n X7R", FP["CK"], {"1": "OVS", "2": "GND"}, "KEMET C320C473K5R5TA (candidate; confirm stock)")
    D.section("STAGE 2 - AM BROADCAST BAND-STOP (K703) AND 2 MHz HIGH-PASS (K704): E.3 values", 9)
    relay("K703", "FA", "BYP1", "BS_IN", "FC", "BYP1", "BS_OUT", "KC3", "Released = bypassed")
    T50 = "Micrometals T50-1, {} turns AWG {} (trim on the VNA)"
    a("L704", IND, "15u", FP["LT"], {"1": "BS_IN", "2": "S1"}, T50.format(39, 28)); a("C708", CAP, "3.3n C0G", FP["CK"], {"1": "BS_IN", "2": "S1"}, "KEMET Goldmax C0G 5 % (candidate)")
    a("L705", IND, "4.7u", FP["LT"], {"1": "S1", "2": "SX3"}, T50.format(22, 26)); a("C709", CAP, "5.6n C0G", FP["CK"], {"1": "SX3", "2": "GND"}, "KEMET Goldmax C0G 5 % (candidate)")
    a("L706", IND, "10u", FP["LT"], {"1": "S1", "2": "BS_OUT"}, T50.format(32, 26)); a("C710", CAP, "1.5n C0G", FP["CK"], {"1": "S1", "2": "BS_OUT"}, "KEMET Goldmax C0G 5 % (candidate)")
    relay("K704", "FC", "BYP2", "HP_IN", "FB", "BYP2", "HP_OUT", "KC4", "Released = bypassed")
    a("C711", CAP, "1.5n C0G", FP["CK"], {"1": "HP_IN", "2": "H1"}, "KEMET Goldmax C0G 5 % (candidate)"); a("L707", IND, "3.3u", FP["LT"], {"1": "H1", "2": "GND"}, T50.format(18, 26))
    a("C712", CAP, "910p C0G", FP["CK"], {"1": "H1", "2": "H2"}, "KEMET Goldmax C0G 5 % (candidate)"); a("L708", IND, "3.3u", FP["LT"], {"1": "H2", "2": "GND"}, T50.format(18, 26))
    a("C713", CAP, "1.5n C0G", FP["CK"], {"1": "H2", "2": "HP_OUT"}, "KEMET Goldmax C0G 5 % (candidate)")
    D.section("STAGE 2 - FIXED LOW-PASS / FM REJECT (E.3 Build A, last shunt restored to 43 pF with its series damper)", 9)
    a("C704", CAP, "43p C0G 5%", FP["CK"], {"1": "FB", "2": "GND"}, "KEMET C325C430JAG5TA")
    a("L701", IND, "220n", FP["LAX"], {"1": "FB", "2": "F2"}, "Bourns 78FR22K-RC (VNA-selected)")
    a("C705", CAP, "100p C0G 2%", FP["CK"], {"1": "F2", "2": "GND"}, "KEMET C315C101G1G5TA")
    a("L702", IND, "270n", FP["LAX"], {"1": "F2", "2": "F3"}, "Bourns 78FR27K-RC (VNA-selected)")
    a("C706", CAP, "100p C0G 2%", FP["CK"], {"1": "F3", "2": "GND"}, "KEMET C315C101G1G5TA")
    a("L703", IND, "220n", FP["LAX"], {"1": "F3", "2": "FEOUT"}, "Bourns 78FR22K-RC (VNA-selected)")
    a("C707", CAP, "43p C0G 5%", FP["CK"], {"1": "FEOUT", "2": "CFD"}, "KEMET C325C430JAG5TA", "Last shunt: 43 pF (E.3 had cut it to 27 pF for the PXT2222A input; the TMC T1 is fed through LK1)")
    a("R756", RES, "22", FP["RV"], {"1": "CFD", "2": "GND"}, mfr25("22R"), "Series damper (E.3 R56): damps the T1-leakage / C707 mode. CONFIGURABLE 0-47 ohm; to be revalidated with T1 wound")
    a("C120", CAP, "22p mica", FP["CK"], {"1": "PIN", "2": "GND"}, "Cornell Dubilier CD15ED220JO3F (candidate)", "TMC chassis C1A (shunt at J1): OPTION at the preamplifier input, not fitted (it would detune the stage-2 filters if placed at the antenna)", dnp=True)
    a("C121", CAP, "22p mica", FP["CK"], {"1": "PIN", "2": "GND"}, "Cornell Dubilier CD15ED220JO3F (candidate)", "TMC chassis C1B (50 ohm units): OPTION, not fitted", dnp=True)
    D.section("STAGE 2 - PROTECTION LOGIC (E.3 logic mirrored between GND and -12 V; TLV1702 x2, TL431 reference at -2.50 V)", 9)
    a("R801", RES, "47", FP["R"], {"1": "VLOG", "2": "VLGF"}, mfr25("47R"), "Logic rail from the -12 V regulator, decoupled by C836/C837")
    a("C836", CPOL, "10u 25V", FP["E5"], {"1": "GND", "2": "VLGF"}, "Panasonic ECA-1EM100", "POLARITY: + to GND")
    a("C837", CAP, "100n X7R", FP["CK"], {"1": "VLGF", "2": "GND"}, "KEMET C320C104K5R5TA")
    a("R802", RES, "4.7", FP["R"], {"1": "VLOG", "2": "URLY"}, mfr25("4R7"), "Relay / LED rail from the -12 V regulator (as E.3 R25)")
    a("C825", CPOL, "100u 25V", FP["E63"], {"1": "GND", "2": "URLY"}, "Panasonic ECA-1EM101", "Relay rail reservoir. POLARITY: + to GND")
    a("C828", CAP, "100n X7R", FP["CK"], {"1": "URLY", "2": "GND"}, "KEMET C320C104K5R5TA", "RF bypass on the relay rail, K704 end")
    a("C829", CAP, "100n X7R", FP["CK"], {"1": "URLY", "2": "GND"}, "KEMET C320C104K5R5TA", "RF bypass on the relay rail, K701 end")
    a("U801", LM393, "TLV1702", FP_MSOP, {"1": "TRIPN", "2": "VTHA", "3": "OVSF", "7": "BH", "6": "THR", "5": "BP", "8": "GND", "4": "VLGF"}, TLV,
      "A: overload detector (output low when OVSF < VTHA). B: hold timer / latch. V+ = GND, V- = -12 V")
    a("U802", LM393, "TLV1702", FP_MSOP, {"1": "G7", "2": "THR", "3": "GATE", "7": "GATE", "6": "UVS", "5": "VUVR", "8": "GND", "4": "VLGF"}, TLV,
      "A: combiner, drives K707. B: undervoltage (output low when UVS is above VUVR, i.e. the rail is too small)")
    a("C838", CAP, "100n X7R", FP["CK"], {"1": "VLGF", "2": "GND"}, "KEMET C320C104K5R5TA", "At U802")
    a("U803R", ("Reference_Voltage", "TL431LP"), "TL431 (-2.50 V)", FP["Q92"], {"1": "GND", "2": "VR25N", "3": "GND"}, "TI TL431ACLP",
      "Cathode and reference tied to GND: anode = -2.50 V (VR25N). Both TO-92 pinouts in circulation work (pins 1 and 3 tied)")
    a("R842", RES, "2.2k", FP["R"], {"1": "VR25N", "2": "VLGF"}, mfr25("2K2"), "Reference bias, 4.3 mA. No capacitor on VR25N (TL431 stability)")
    a("R829", RES, "1k", FP["R"], {"1": "OVS", "2": "OVSF"}, mfr25("1K"), "With C832 filters the sense at the comparator")
    a("C832", CAP, "1n C0G", FP["CK"], {"1": "OVSF", "2": "GND"}, "KEMET C315C102J1G5TA (candidate)")
    a("R830", RES, "47k", FP["R"], {"1": "VR25N", "2": "VTHA"}, mfr25("47K"), "Threshold divider: VTHA = -42.9 mV (same 1.6 mA mean clamp current as E.3)")
    a("R833", RES, "820", FP["R"], {"1": "VTHA", "2": "GND"}, mfr25("820R"), "Raise to raise the trip level")
    a("R834", RES, "2.2M", FP["R"], {"1": "TRIPN", "2": "OVSF"}, mfr25("2M2"), "Detector hysteresis about 5 mV (positive feedback into the + input through R829's 1k)")
    a("R835", RES, "22k", FP["R"], {"1": "GND", "2": "TRIPN"}, mfr25("22K"), "Detector output pull-up (to GND = logic high)")
    a("C831", CAP, "0.47u film", FP["CF"], {"1": "GND", "2": "CT"}, "WIMA MKS2 0.47 uF 63 V (candidate)", "Hold capacitor from GND, so the timer starts in the connected state")
    a("D822", DIO, "1N4148", FP["D35"], {"2": "CT", "1": "TRIPN"}, "onsemi 1N4148", "Detector discharges the hold capacitor")
    a("R831", RES, "3.3M", FP["R"], {"1": "CT", "2": "RTC"}, mfr25("3M3"), "Hold timing about 1.4 s (AUTO)")
    a("JP801", ("Connector_Generic", "Conn_01x03"), "TRIP 1-2 AUTO / 2-3 LATCH", FP["HDR3"], {"1": "GND", "2": "RTC", "3": "BH"}, "3-pin header + shunt", "Default 2-3 (LATCH)")
    a("R832", RES, "1M", FP["R"], {"1": "CT", "2": "BP"}, mfr25("1M"))
    a("R836", RES, "10M", FP["R"], {"1": "BH", "2": "BP"}, mfr25("10M"), "Timer hysteresis")
    a("R843", RES, "22k", FP["R"], {"1": "GND", "2": "BH"}, mfr25("22K"))
    a("R844", RES, "100k", FP["R"], {"1": "GND", "2": "THR"}, mfr25("100K"), "Half-logic-supply threshold (-6 V)")
    a("R845", RES, "100k", FP["R"], {"1": "THR", "2": "VLGF"}, mfr25("100K"))
    a("C839", CAP, "100n X7R", FP["CK"], {"1": "THR", "2": "VLGF"}, "KEMET C320C104K5R5TA")
    a("R846", RES, "100k", FP["R"], {"1": "GND", "2": "GATE"}, mfr25("100K"), "Permission node: high (GND) = antenna may be connected")
    a("D823", DIO, "1N4148", FP["D35"], {"2": "GATE", "1": "TRIPN"}, "onsemi 1N4148", "Detector disconnects at once")
    a("D824", DIO, "1N4148", FP["D35"], {"2": "GATE", "1": "BH"}, "onsemi 1N4148", "Timer / latch holds the antenna off")
    a("R847", RES, "22k", FP["R"], {"1": "GND", "2": "G7"}, mfr25("22K"), "K707 drive line pull-up")
    a("R837", RES, "3.3k", FP["R"], {"1": "GND", "2": "LA7"}, mfr25("3K3"), "OVERLOAD LED feed: lit whenever K707 is released")
    a("J9", ("Connector_Generic", "Conn_01x02"), "OVERLOAD LED", FP["HDR2"], {"1": "LA7", "2": "G7"}, "2-pin header", "1 = LED anode, 2 = cathode")
    a("R848", RES, "10k", FP["R"], {"1": "GND", "2": "UVS"}, mfr25("10K"), "Undervoltage divider: UVS = VM x 0.125")
    a("R849", RES, "69.8k", FP["R"], {"1": "UVS", "2": "VM"}, mfr25("69K8"), "Trip below about |VM| = 19.8 V, release above about 20.7 V (both assemblies)")
    a("R850", RES, "10k", FP["R"], {"1": "VR25N", "2": "VUVR"}, mfr25("10K"), "Undervoltage reference node (10k/1M: the earlier 1k/100k loaded the permission node to -1.25 V; found in sim/tmc/logic_e4.py)")
    a("R851", RES, "1M", FP["R"], {"1": "GATE", "2": "VUVR"}, mfr25("1M"), "Undervoltage hysteresis (about 0.8 V on the rail)")
    a("J811", ("Connector_Generic", "Conn_01x02"), "RESET", FP["HDR2"], {"1": "CT", "2": "RSTR"}, "2-pin header", "Panel push-button: clears a latched trip; cannot override MUTE")
    a("R841R", RES, "10k", FP["R"], {"1": "RSTR", "2": "GND"}, mfr25("10K"), "Reset recharges C831 in about 5 ms")
    D.section("STAGE 2 - TRANSMITTER MUTE INTERFACE (closure to GND or a positive voltage asserts mute)", 9)
    a("J10", ("Connector_Generic", "Conn_01x02"), "MUTE", FP["HDR2"], {"1": "MUTE", "2": "MRET"}, "2-pin header to the rear MUTE jack",
      "Assert: contact or open collector to GND, or +3 to +30 V from the transceiver. Open = normal. Assert >= 10 ms before RF")
    a("C834", CAP, "10n X7R", FP["CK"], {"1": "MUTE", "2": "GND"}, "KEMET C320C103K5R5TA (candidate)", "RF bypass at entry")
    a("R861", RES, "22k", FP["R"], {"1": "MUTE", "2": "VLGF"}, mfr25("22K"), "Holds the input at -12 V (not muted) when open")
    a("R862", RES, "22k", FP["R"], {"1": "MUTE", "2": "MB"}, mfr25("22K"), "Base current limit: a closure to GND gives 0.5 mA; +30 V in gives 1.9 mA")
    a("R863", RES, "10k", FP["R"], {"1": "MB", "2": "VLGF"}, mfr25("10K"), "Base pull-down")
    a("C833", CAP, "100n X7R", FP["CK"], {"1": "MB", "2": "VLGF"}, "KEMET C320C104K5R5TA", "Filter: asserts in about 0.5 ms; contact-bounce cover")
    a("D825", DIO, "1N4148", FP["D35"], {"1": "MB", "2": "VLGF"}, "onsemi 1N4148", "Limits reverse base-emitter voltage")
    a("Q801", ("Transistor_BJT", "2N3904"), "2N3904", FP["Q92"], {"1": "VLGF", "2": "MB", "3": "GATE"}, "onsemi 2N3904", "Mute inverter: pulls the permission node to -12 V")
    a("U803", ("Isolator", "PC817"), "PC817", "Package_DIP:DIP-4_W7.62mm", {"1": "MUTE", "2": "MK", "3": "VLGF", "4": "GATE"}, "Sharp/Everlight PC817",
      "OPTION isolated mute (fit instead of Q801 and R862/R863; fit R864): breaks ground loops to the transceiver", dnp=True)
    a("R864", RES, "1.5k", FP["R"], {"1": "MK", "2": "MRET"}, mfr25("1K5"), "OPTION with U803: LED current limit (+5 to +15 V PTT voltage)", dnp=True)
    a("R865", RES, "0R link", FP["R"], {"1": "MRET", "2": "GND"}, "Yageo ZOR-25-B-52-0R (0 ohm link)", "MUTE return to GND. Remove only for the isolated (U803) option; then also omit R861, R862, R863, Q801")
    D.section("STAGE 2 - FRONT-PANEL HEADER, RELAY CONTROL LINES, INDICATORS", 9)
    a("J7", ("Connector_Generic", "Conn_02x05_Odd_Even"), "PANEL 2x5", FP["HDR10"],
      {"1": "URLY", "2": "LEDA", "3": "KC1", "4": "LA1", "5": "KC2", "6": "LA2", "7": "KC3", "8": "LA3", "9": "KC4", "10": "LA4"},
      "Wurth 61201021621 or equivalent keyed 2x5 header (candidate)",
      "E.4 polarity: pin 1 = -12 V relay rail (NOT ground). Toggles connect KCn to pin 1 to energize; panel LEDs anode on LAn / LEDA, cathode to KCn / pin 1")
    for i in range(4):
        a(f"D8{12+i}", DIO, "1N4148", FP["D35"], {"1": "GND", "2": f"KC{i+1}"}, "onsemi 1N4148", f"K70{i+1} flyback (cathode GND)")
        a(f"R8{19+i}", RES, "3.3k", FP["R"], {"1": "GND", "2": f"LA{i+1}"}, mfr25("3K3"), f"Panel LED feed for K70{i+1}: lit while the toggle energizes the relay")
    a("R813", RES, "3.3k", FP["R"], {"1": "GND", "2": "LEDA"}, mfr25("3K3"), "POWER LED feed (panel): cathode to pin 1")
    D.section("STAGE 2 - TEST POINTS", 9)
    for k, (nn, v, nt) in enumerate((("VR25N", "-2.50V", "Reference"), ("OVS", "0V", "Overload sense (negative under overload)"), ("CT", "HOLD", "Hold capacitor"),
                                     ("G7", "K707 DRV", "Combiner output: GND = connected, -12 V = released"), ("GATE", "PERMIT", "Permission node"), ("URLY", "-11.5V", "Relay rail"),
                                     ("VLGF", "-11.9V", "Logic rail"), ("UVS", "-3.4V", "Undervoltage sense (ref assembly)"))):
        a(f"TP8{k+1:02d}", TPS, v, FP["TP"], {"1": nn}, "Keystone 5000 (red)", nt)
