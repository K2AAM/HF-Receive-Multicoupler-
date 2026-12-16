"""AMC-21M DA-02 distribution-amplifier card - SCHEMATIC (preliminary, mechanics-independent). Source of truth for amc21m_da02.kicad_sch.

PRELIMINARY - NOT RELEASED. No PCB outline, placement or layout is implied: the 3U card outline, connector position and component-height
limits wait for the verified Schroff / nVent dimensions (docs/amc21-revE4M-mech-costdown.md section 1).

Content = ONE output pair of the monolithic E.4 (TMC output module AX10055, faithful) plus what the modular card needs:
  - backplane connector J1, DIN 41612 type 2C (Harting 09 23 148 6921 class), pin allocation per docs/amc21-revE4M-interface.md section 2;
  - bypass relay K201 (KEMET EC2-12NU): energised whenever the instrument is powered -> amplifier outputs on the jacks; released
    (power off / card supply absent) -> OUT 1 / OUT 2 jacks connected to BYP1 / BYP2 from the backplane (power-off bypass path);
  - bias-sense isolation resistors (keep RF off the sense wiring to the rear-plate tip jacks and the backplane sense pins);
  - rear-plate parts (BNC jacks, insulated tip jacks) and the rear-plate bond.
Reference designators follow E.4 output pair 1 (2xx), so parts trace one-to-one to the E.4 schematic and to the TMC module (note field).
Values: REF (TMC, -27 V) in the Value field; the optimized (OPT, -24 V, 45 mA) values are in the note 'OPT' text and in the BOM column.
TO-39 lead code 1 emitter, 2 base, 3 collector = CASE (data sheets: Microsemi T4-LDS-0175, Central): every 2N3866 case is at GND here,
so the push-on heatsinks are at card ground.
"""
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "amc21"))
import libsym
SL = "/tmp/amc21m_symlib"; os.makedirs(SL, exist_ok=True)
for f in glob.glob("/usr/share/kicad/symbols/*.kicad_sym") + [os.path.join(HERE, "symlib", "amc21m.kicad_sym")]:
    d = os.path.join(SL, os.path.basename(f))
    if not os.path.exists(d): os.symlink(f, d)
libsym.SYMDIR = SL
from common import *
FP.update(LCH="Inductor_THT:L_Axial_L9.5mm_D4.0mm_P12.70mm_Horizontal_Fastron_SMCC", R10="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", TO39="Package_TO_SOT_THT:TO-39-3", DIN="Connector_DIN:DIN41612_C2_3x16_Male_Horizontal_THT",
          TIP="TestPoint:TestPoint_Keystone_5000-5004_Miniature", CF7="Capacitor_THT:C_Rect_L7.2mm_W7.2mm_P5.00mm_FKS2_FKP2_MKS2_MKP2")
NPN = ("Device", "Q_NPN_EBC"); HDR2 = ("Connector_Generic", "Conn_01x02"); DIN = ("amc21m", "DIN41612_03x16_ABC")
N3866 = "2N3866A (Microchip / Semicoa / Central; genuine)"; ZOR = "Yageo ZOR-25-B-52-0R (0 ohm link)"
X7R10 = "KEMET C320C103K5R5TA (10 nF X7R; candidate, confirm stock)"; X7R100 = "KEMET C320C104K5R5TA"
F01 = "WIMA MKS2C041001A00 (0.1 uF 63 V PET, 5 mm; candidate, confirm stock)"; F047 = "WIMA MKS2C024701A00 (0.047 uF 63 V PET, 5 mm; candidate, confirm stock)"
CH220 = "Fastron SMCC-221J-02 (220 uH axial; candidate - confirm stock, >= 100 mA and SRF in its data sheet)"
def PR02(v): return f"Vishay PR02000202{v}JR500 (PR02 2 W metal film, 5 %; candidate, confirm stock)"
def note(tmc, txt="", opt=None): return f"TMC {tmc}. " + txt + (f" OPT (24 V assembly): {opt}" if opt else "")
D = Design("amc21m_da02", "AMC-21M DA-02 distribution-amplifier card (one output pair, bypass relay)", "E.4 output pair 1 = TMC AX10055; modular interface rev 2")
D.rev, D.date = "E.4-M DA-02 S1", "2026-12-16"
a = D.add
# ---------------- backplane connector ----------------
D.section("J1 - BACKPLANE CONNECTOR, DIN 41612 type 2C (rows a / b / c = units A / B / C). Pin allocation: interface rev 2 section 2", 3)
pins = {}
for r in "abc":
    for k in range(1, 17): pins[f"{r}{k}"] = "GND"
for r in "abc":
    for k in (1, 2): pins[f"{r}{k}"] = "VMO"
pins.update(b4="BUS", b6="BYP1", b8="BYP2", b9="KBY", a10="SEO1", b10="SK1", a11="SEO2", b11="SK2")
a("J1", DIN, "DIN41612 2C male angled", FP["DIN"], pins, "Harting 09 23 148 6921 (48-way a-b-c, angled male; candidate) - footprint to verify against the Harting drawing",
  "VMO on a1-c2 (6 contacts); GND a3-c3, a5-c5, a7-c7 and the a/c contacts beside every row-b RF pin; BUS b4 (RF in), BYP1 b6, BYP2 b8 (bypass RF); "
  "KBY b9 (relay coil, from URLY); bias sense SEO1 a10, SK1 b10, SEO2 a11, SK2 b11 (through isolation resistors); positions 14-16: coding (Harting coding contacts, part to confirm), else GND")
# ---------------- supply ----------------
D.section("MODULE SUPPLY (TMC AX10055 L1 / C1) - VMO from the backplane", 9)
a("L201", IND, "220u", FP["LCH"], {"1": "VMO", "2": "VM1"}, CH220, note("module L1 220 uH"), gen="M1L1")
a("C201", CAP, "100n film", FP["CF"], {"1": "VM1", "2": "GND"}, F01, note("module C1 0.1 uF foil"), gen="CM11")
a("C219", CAP, "10n X7R", FP["CK"], {"1": "VM1", "2": "GND"}, X7R10, "Added: local HF bypass at the module rail (not in the TMC module); DNP to stay faithful", dnp=True)
a("C230", CAP, "100n X7R", FP["CK"], {"1": "VMO", "2": "GND"}, X7R100, "Added (modular only): decoupling at J1 VMO pins, ahead of L201 - the backplane supply path has about 4 nH per contact (interface rev 2)")
a("L209", IND, "0R link", FP["R"], {"1": "BUS", "2": "BUS1"}, ZOR, "Card input series position (E.4 LBU1): OPTION series element; 0 ohm link", gen="LBU1")
# ---------------- two followers ----------------
for j, (q, out) in enumerate(((3, 1), (4, 2))):
    cb, rs, rba, rbb, re_, le, ro, co = (3, 4, 6, 7, 10, 3, 12, 5) if j == 0 else (4, 5, 8, 9, 11, 4, 13, 6)
    h = 200; e, b, k, oc, p = f"EO{out}", f"BO{out}", f"K{out}", f"OC{out}", f"P{out}"
    D.section(f"OUT {out} EMITTER FOLLOWER (TMC AX10055 Q{q}) - faithful", 9)
    a(f"C{h+cb}", CAP, "0.047u film", FP["CF"], {"1": "BUS1", "2": f"RI{out}"}, F047, note(f"C{cb} 0.047 uF foil"), gen=f"CI{out}")
    a(f"C{h+20+j}", CAP, "0.47u film", FP["CF"], {"1": "BUS1", "2": f"RI{out}"}, "WIMA MKS2C034701A00 (candidate)", "OPTION LF extension: parallel with the 0.047 uF input coupling (OPT: fitted)", dnp=True)
    a(f"R{h+rs}", RES, "100", FP["R"], {"1": f"RI{out}", "2": f"FBI{out}"}, mfr25("100R"), note(f"R{rs} 100 comp", "Base stopper"), gen=f"RI{out}")
    a(f"L{h+10+rs}", IND, "0R link", FP["R"], {"1": f"FBI{out}", "2": b}, ZOR, "OPTION ferrite bead position, fitted as a link", gen=f"FBO{out}")
    a(f"R{h+rba}", RES, "4.7k", FP["R"], {"1": b, "2": "VM1"}, mfr25("4K7"), note(f"R{rba} 4.7k", "", "3.74k"), gen=f"RBA{out}")
    a(f"R{h+rbb}", RES, "3.3k", FP["R"], {"1": b, "2": "GND"}, mfr25("3K3"), note(f"R{rbb} 3.3k", "", "2.74k"), gen=f"RBB{out}")
    a(f"D{h+1+j}", DIO, "1N4148W", "Diode_SMD:D_SOD-123", {"1": b, "2": e}, "Diodes Incorporated 1N4148W-7-F (SOD-123)",
      f"OPTION reverse base-emitter clamp for OUT {out} (anode emitter, cathode base). NOT in the TMC. OPT: fitted (E.4 section 33): bottom side across the base and emitter pins", dnp=True)
    a(f"Q{h+q}", NPN, "2N3866", FP["TO39"], {"1": e, "2": b, "3": "GND"}, N3866,
      note(f"Q{q}", "Case = collector = GND. Heatsink: OPT Boyd 578305B00000G snap-on (19.05 mm tall; needs the 8 HP slot); REF: clamp to the rear plate (thermal: docs/amc21-revE4M-mech-costdown.md)"), gen=f"XQO{out}")
    a(f"R{h+re_}", RES, "220 2W", "Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P5.08mm_Vertical", {"1": e, "2": k}, PR02("2200"), note(f"R{re_} 220 1 W metal oxide", "Uprated to 2 W (0.84 W in REF)", "270 ohm"), gen=f"RE{out}")
    a(f"L{h+le}", IND, "220u", "Inductor_THT:L_Axial_L9.5mm_D4.0mm_P5.08mm_Vertical_Fastron_SMCC", {"1": k, "2": "VM1"}, CH220, note(f"L{le} 220 uH"), gen=f"LE{out}")
    a(f"R{h+ro}", RES, "47", FP["R"], {"1": e, "2": oc}, mfr25("47R"), note(f"R{ro} 47 comp", "Output matching"), gen=f"RO{out}")
    a(f"C{h+co}", CAP, "0.1u film", FP["CF"], {"1": oc, "2": p}, F01, note(f"C{co} 0.1 uF foil", "", "2.2 uF film at the C{0} position too".format(h + co + 2)), gen=f"CO{out}")
    a(f"C{h+co+2}", CAP, "2.2u film", FP["CF7"], {"1": oc, "2": p}, "WIMA MKS2C042201A00 (candidate)", "OPTION LF extension to 10 kHz (OPT: fitted)", dnp=True)
    a(f"C{h+co+4}", CAP, "open", FP["CK"], {"1": oc, "2": "GND"}, "-", "OPTION output compensation (shunt C at the jack side): not fitted", dnp=True)
    # bias sense isolation: emitter is an RF node; K is RF-cold (bypassed through LE / the rail)
    a(f"R{h+40+2*j}", RES, "10k", FP["R"], {"1": e, "2": f"SEO{out}"}, mfr25("10K"),
      f"Bias-sense isolation (modular, not TMC): keeps the rear-plate tip-jack wiring and the backplane sense pin off the RF emitter node. A 10 Mohm DMM reads EO{out} 0.1 % low")
    a(f"R{h+41+2*j}", RES, "1k", FP["R"], {"1": k, "2": f"SK{out}"}, mfr25("1K"), f"Bias-sense isolation for K{out} (RF-cold node)")
    a(f"J{h+30+2*j}", TPS, f"EO{out} jack", FP["TIP"], {"1": f"SEO{out}"}, "insulated 2 mm tip jack on the rear plate (Cinch 105 series class; part to confirm), wired to this pad", f"Rear-plate bias jack EO{out}")
    a(f"J{h+31+2*j}", TPS, f"K{out} jack", FP["TIP"], {"1": f"SK{out}"}, "insulated 2 mm tip jack on the rear plate (Cinch 105 series class; part to confirm), wired to this pad", f"Rear-plate bias jack K{out}: 13.6 V EO-K = 62 mA (REF); 12.2 V across 270 ohm = 45 mA (OPT)")
# ---------------- bypass relay and jacks ----------------
D.section("BYPASS RELAY K201 AND REAR-PLATE JACKS - energised = amplifier, released = BYP1 / BYP2 (power-off bypass)", 9)
a("K201", RLY, "EC2-12NU", "amc21:Relay_DPDT_Kemet_EC2", {"1": "GND", "12": "KBY", "4": "OUTJ1", "3": "BYP1", "5": "P1", "9": "OUTJ2", "10": "BYP2", "8": "P2"}, RLY_MPN,
  "Pole 1: COM = OUT 1 jack, NO = amplifier OUT 1, NC = BYP1. Pole 2 likewise for OUT 2. Coil: pin 1 (+) to GND, pin 12 to KBY (-12 V URLY from the backplane) to energise. "
  "Energised whenever the instrument is powered; LEDs elsewhere show COMMANDED state, not verified contact state")
a("D210", DIO, "1N4148", FP["D35"], {"1": "GND", "2": "KBY"}, "onsemi 1N4148", "K201 flyback (cathode GND)")
a("C231", CAP, "100n X7R", FP["CK"], {"1": "KBY", "2": "GND"}, X7R100, "KBY decoupling at the coil (keeps relay-line noise off the card)")
a("J211", COAX, "OUT 1", FP["BNC"], {"1": "OUTJ1", "2": "GND"}, BNC_MPN, "Rear plate BNC (isolated-ground types are NOT used: shell = card ground = rear plate)")
a("J212", COAX, "OUT 2", FP["BNC"], {"1": "OUTJ2", "2": "GND"}, BNC_MPN, "Rear plate BNC")
# ---------------- test points and mechanical ----------------
D.section("TEST POINTS AND MECHANICAL (rear-plate bond, heatsinks off-board)", 9)
for k_, (nn, v, nt) in enumerate((("VM1", "-26.8V", "Module rail (OPT about -23.8 V)"), ("EO1", "-11.8V", "OUT 1 emitter (direct; for bench use with the card in the fixture)"),
                                   ("K1", "-26.8V", "OUT 1 choke end"), ("EO2", "-11.8V", "OUT 2 emitter"), ("K2", "-26.8V", "OUT 2 choke end"), ("GND", "0V", "Ground"))):
    a(f"TP{201 + k_}", TPS, v, FP["TP"], {"1": nn}, "Keystone 5001 (black) for GND, 5000 (red) otherwise", nt)
a("MH201", MHS, "REAR BOND", FP["MH"], {"1": "GND"}, "-", "Rear-plate bond, M2.5/M3 (position set by the verified rear-plate drawing)")
a("MH202", MHS, "REAR BOND", FP["MH"], {"1": "GND"}, "-", "Second rear-plate bond")
D.flags = ["GND", "VMO", "KBY"]           # supplied from the backplane through J1
D.paper = ("A2", 594.0, 420.0)
D.notes = ("AMC-21M DA-02 (E.4-M) - one TMC AX10055 output pair + bypass relay + DIN 41612 type 2C. Reference values shown (-27 V); OPT values in the notes.\\n"
           "GND = chassis = 2N3866 cases. No hot swapping: switch off before inserting or removing cards. PRELIMINARY - NOT RELEASED - no layout implied.")
D.offboard = [(2, "TO-39 heatsink (OPT)", "Boyd 578305B00000G snap-on, 19.05 mm tall, 21.08 x 10.03 mm", "8 HP slot; thermal validation required"),
              (1, "REF heatsinking", "clamp to the rear plate (E.4 bar style) - design pending", "REF junction about 120-150 C with push-on sinks: not acceptable against the 100 C target"),
              (4, "Insulated 2 mm tip jacks + dust caps", "Cinch 105 series class (part to confirm)", "rear plate")]
D.sections.append(D.sections.pop(0))     # J1's 40 mm-tall units go last so they cannot overlap a following section title
