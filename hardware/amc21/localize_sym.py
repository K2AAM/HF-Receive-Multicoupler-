"""Make a generated schematic self-contained for KiCad 8/9 ERC: every embedded symbol is moved into a project symbol library
(<name>.kicad_sym, nickname = <lib>) and the schematic's lib_ids point at it, so the embedded copies and the library are identical
(no lib_symbol_mismatch / lib_symbol_issues notices from symbols that KiCad 9's stock libraries renamed or changed).
Usage: python3 localize_sym.py amc21_charb cb1"""
import sys, re
name, nick = sys.argv[1], sys.argv[2]
s = open(name + ".kicad_sch").read()
i = s.index("(lib_symbols"); depth = 0; j = i
while True:
    if s[j] == "(": depth += 1
    elif s[j] == ")":
        depth -= 1
        if depth == 0: break
    j += 1
block = s[i:j + 1]
# top-level symbols inside lib_symbols
syms = []; k = block.index("(", 1)
while k < len(block) - 1:
    if block[k] == "(":
        d = 0; m = k
        while True:
            if block[m] == "(": d += 1
            elif block[m] == ")":
                d -= 1
                if d == 0: break
            m += 1
        syms.append(block[k:m + 1]); k = m + 1
    else: k += 1
names = {}
lib_out = []
for sy in syms:
    full = re.match(r'\(symbol "([^"]+)"', sy).group(1); short = full.split(":")[-1]
    assert short not in names.values() or names.get(full) == short, ("name clash", full)
    names[full] = short
    lib_out.append(sy.replace(f'(symbol "{full}"', f'(symbol "{short}"', 1))
newblock = block
for full, short in names.items(): newblock = newblock.replace(f'(symbol "{full}"', f'(symbol "{nick}:{short}"', 1)
s = s[:i] + newblock + s[j + 1:]
for full, short in names.items(): s = s.replace(f'(lib_id "{full}")', f'(lib_id "{nick}:{short}")')
open(name + ".kicad_sch", "w").write(s)
open(name + ".kicad_sym", "w").write("(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n" + "\n".join("  " + x for x in lib_out) + "\n)\n")
open("sym-lib-table", "w").write(f'(sym_lib_table\n  (lib (name "{nick}")(type "KiCad")(uri "${{KIPRJMOD}}/{name}.kicad_sym")(options "")(descr "Project symbols for {name}"))\n)\n')
print(name, "symbols localized:", len(names))
