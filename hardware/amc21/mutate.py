"""Does check.py catch wiring mistakes? Two kinds of mutation, each expected to FAIL: (1) pins moved between nets in the exported netlist, so that it no longer
agrees with the design table; (2) the mistake made in the design table and everything regenerated, so that only the independent rules can catch it.
The design table and netlist on disk are restored afterwards. Usage: python3 mutate.py   (writes mutation_report_revE3.txt)"""
import re, subprocess, shutil, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); NET = os.path.join(HERE, "amc21_single.net"); KEEP = "/tmp/amc21_single.net.keep"
def move(txt, moves):
    """moves: [(ref, pin, new_net)]"""
    nets = list(re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)(?=\(net \(code|\Z)', txt, re.S)); out = txt
    for ref, pin, new in moves:
        m = re.search(r'\s*\(node \(ref "%s"\) \(pin "%s"\)[^\n]*\)\n?' % (ref, pin), out); assert m, (ref, pin)
        node = m.group(0); out = out.replace(node, "\n", 1)
        t = re.search(r'\(net \(code "\d+"\) \(name "/?%s"\)' % re.escape(new), out); assert t, new
        out = out[:t.end()] + "\n" + node.strip("\n") + out[t.end():]
    return out
def pins(txt, ref):
    d = {}
    for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)(?=\(net \(code|\Z)', txt, re.S):
        for p in re.findall(r'\(node \(ref "%s"\) \(pin "([^"]+)"\)' % ref, m.group(2)): d[p] = m.group(1).lstrip("/")
    return d
MUT = [("K7 spare contact (pin 10) tied to ground, as rev E.1 had it", lambda t: [("K7", "10", "GND")]),
       ("K5 second-pole contact (pin 8) tied to ground, as rev E.1 had it", lambda t: [("K5", "8", "GND")]),
       ("K6 pin 5 straight to ground instead of to R55", lambda t: [("K6", "5", "GND")]),
       ("JP2 pins 1 and 2 exchanged", lambda t: [("JP2", "1", pins(t, "JP2")["2"]), ("JP2", "2", pins(t, "JP2")["1"])]),
       ("JP2 pin 3 not grounded (joined to the antenna side)", lambda t: [("JP2", "3", pins(t, "JP2")["1"])]),
       ("K6 jack pole contacts exchanged (pins 10 and 8)", lambda t: [("K6", "10", pins(t, "K6")["8"]), ("K6", "8", pins(t, "K6")["10"])]),
       ("K7 second pole bypassed: amplifier input wired to the first pole's contact", lambda t: [("K7", "8", pins(t, "K7")["9"])]),
       ("D26 reversed", lambda t: [("D26", "1", pins(t, "D26")["2"]), ("D26", "2", pins(t, "D26")["1"])]),
       ("D27 reversed", lambda t: [("D27", "1", pins(t, "D27")["2"]), ("D27", "2", pins(t, "D27")["1"])]),
       ("JP1 AUTO and LATCH positions exchanged", lambda t: [("JP1", "1", pins(t, "JP1")["3"]), ("JP1", "3", pins(t, "JP1")["1"])]),
       ("mute diode D19 reversed", lambda t: [("D19", "1", pins(t, "D19")["2"]), ("D19", "2", pins(t, "D19")["1"])]),
       ("R55 shorted out (pin 1 to ground)", lambda t: [("R55", "1", "GND")])]
# Second kind: the mistake is made in the design table itself and the schematic and netlist are regenerated from it, so table and netlist agree.
# Only the independent rules can catch these: relay truth tables, the pole-by-pole transitional sweep, the comparison with the simulation netlist, the logic wiring rules.
DES = os.path.join(HERE, "design_single.py")
DMUT = [("K5 second pole grounds the bypass line when energized", 'relay("K5", "INA", "BYPA", "INB", "BYPA", "BYPA", "BYPA", "GND",', 'relay("K5", "INA", "BYPA", "INB", "BYPA", "BYPA", "GND", "GND",'),
        ("K7 second pole grounds the amplifier input when released (the rev E.1 arrangement)", 'relay("K7", "INB", "INB", "INM", "INM", "INM", "IN", "KC7",', 'relay("K7", "INB", "INB", "INM", "INM", "GND", "IN", "KC7",'),
        ("K7 first pole grounds the antenna when released", 'relay("K7", "INB", "INB", "INM", "INM", "INM", "IN", "KC7",', 'relay("K7", "INB", "GND", "INM", "INM", "INM", "IN", "KC7",'),
        ("K6 jack pole contacts exchanged", 'relay("K6", "BYPL", "BYPL", "BT6", "PJ1", "BYPL", "P1", "GND",', 'relay("K6", "BYPL", "BYPL", "BT6", "PJ1", "P1", "BYPL", "GND",'),
        ("K6 line pole puts the amplifier output on the bypass line", 'relay("K6", "BYPL", "BYPL", "BT6", "PJ1", "BYPL", "P1", "GND",', 'relay("K6", "BYPL", "BYPL", "P1", "PJ1", "BYPL", "P1", "GND",'),
        ("K7 coil returned to ground (always energized, protection defeated)", '"INM", "INM", "INM", "IN", "KC7",', '"INM", "INM", "INM", "IN", "GND",'),
        ("JP2 OFF position joined to the antenna side instead of ground", '{"1": "BYPA", "2": "BYPL", "3": "GND"}', '{"1": "BYPA", "2": "BYPL", "3": "BYPA"}'),
        ("JP1 AUTO and LATCH positions exchanged", '{"1": "VLOG", "2": "RTC", "3": "BH"}', '{"1": "BH", "2": "RTC", "3": "VLOG"}'),
        ("mute diode D19 reversed", 'a("D19", DIO, "1N4148", FP["D35"], {"2": "GATE", "1": "MUTEF"}', 'a("D19", DIO, "1N4148", FP["D35"], {"1": "GATE", "2": "MUTEF"}'),
        ("D26 reversed", 'a("D26", DIO, "1N4148", FP["D35"], {"2": "E1Q", "1": "B1C"}', 'a("D26", DIO, "1N4148", FP["D35"], {"1": "E1Q", "2": "B1C"}'),
        ("D27 across Q1 instead of Q2", 'a("D27", DIO, "1N4148", FP["D35"], {"2": "E2Q", "1": "E1Q"}', 'a("D27", DIO, "1N4148", FP["D35"], {"2": "E1Q", "1": "B1C"}'),
        ("R55 is 5.1 k instead of 51 ohm", 'a("R55", RES, "51", FP["RV"]', 'a("R55", RES, "5.1k", FP["RV"]'),
        # rev E.3
        ("Q1 drawn with the BFQ19S pin order (base on pin 1, emitter on pin 3)", 'a("Q1", QPX, "PXT2222A", FP["QRF"], {"2": "VCD", "3": "B1Q", "1": "E1Q"}', 'a("Q1", QPX, "PXT2222A", FP["QRF"], {"2": "VCD", "1": "B1Q", "3": "E1Q"}'),
        ("every port transistor drawn with the BFQ19S pin order", '{"2": f"VC{i}", "3": f"B{i}", "1": f"E{i}"}', '{"2": f"VC{i}", "1": f"B{i}", "3": f"E{i}"}'),
        ("damper R56 bypassed: C7 returned straight to ground", 'a("C7", CAP, "27p C0G 5%", FP["CK"], {"1": "TP", "2": "CFD"}', 'a("C7", CAP, "27p C0G 5%", FP["CK"], {"1": "TP", "2": "GND"}'),
        ("damper R56 is 220 ohm instead of 22", 'a("R56", RES, "22", FP["RV"]', 'a("R56", RES, "220", FP["RV"]'),
        ("Q1 stopper R4 is 6.8 ohm instead of 68", 'a("R4", RES, "68", FP["RV"]', 'a("R4", RES, "6.8", FP["RV"]')]
def regen():
    subprocess.run([sys.executable, "make_sch.py", "design_single"], cwd=HERE, capture_output=True, text=True, check=True)
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "-o", "amc21_single.net", "amc21_single.kicad_sch"], cwd=HERE, capture_output=True, text=True, check=True)
shutil.copy(NET, KEEP); base = open(NET).read(); rep = []; ok = True
try:
    r = subprocess.run([sys.executable, "check.py"], cwd=HERE, capture_output=True, text=True); rep.append(f"unmodified netlist: {r.stdout.strip().splitlines()[-1]}"); ok &= "RESULT: PASS" in r.stdout
    for name, f in MUT:
        open(NET, "w").write(move(base, f(base))); r = subprocess.run([sys.executable, "check.py"], cwd=HERE, capture_output=True, text=True)
        nf = len([l for l in r.stdout.splitlines() if l.startswith("FAIL") or "amc21_single:" in l and "==" not in l]); caught = "RESULT: PASS" not in r.stdout; ok &= caught
        first = next((l.strip() for l in r.stdout.splitlines() if "amc21_single:" in l and "==" not in l), "")
        rep.append(f"{'CAUGHT' if caught else 'MISSED'}  {name}: {nf} failure lines; first: {first[:170]}")
    rep.append("-- mistakes made in the design table, schematic and netlist regenerated --")
    dbase = open(DES).read(); shutil.copy(DES, "/tmp/design_single.py.keep")
    try:
        for name, old, new in DMUT:
            assert dbase.count(old) == 1, old; open(DES, "w").write(dbase.replace(old, new)); regen(); r = subprocess.run([sys.executable, "check.py"], cwd=HERE, capture_output=True, text=True)
            fl = [l.strip() for l in r.stdout.splitlines() if l.startswith("FAIL")]; caught = "RESULT: PASS" not in r.stdout; ok &= caught
            rep.append(f"{'CAUGHT' if caught else 'MISSED'}  {name}: {len(fl)} failure lines; first: {(fl[0] if fl else r.stderr.strip()[-150:])[:230]}")
    finally:
        open(DES, "w").write(dbase); regen()
finally:
    shutil.copy(KEEP, NET); subprocess.run([sys.executable, "check.py"], cwd=HERE, capture_output=True, text=True)     # restores relay_report_revE3.md from the real netlist
rep.append("ALL MUTATIONS CAUGHT" if ok else "SOME MUTATIONS MISSED"); open(os.path.join(HERE, "mutation_report_revE3.txt"), "w").write("\n".join(rep) + "\n"); print("\n".join(rep))
