#!/usr/bin/env python3
"""Builds docs/amc21-revE3.md from the result files (results_e3_*.json, results_e2_* for the baseline) and the hardware reports.
The text is in doc_e3/gen*.py; every number in it is read from a result, and the statements that depend on results are asserted.
Usage: python3 make_doc_e3.py        DRY=1 writes /tmp/amc21-revE3.draft.md instead."""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.join(HERE, "..", "..", "hardware", "amc21"); sys.path.insert(0, HERE)
import mc2, reve3
from reve3 import microstrip, r_ac
def J(name, rev="e3"): return json.load(open(os.path.join(HERE, f"results_{rev}_{name}.json")))
def md(head, rows): return "| " + " | ".join(str(h) for h in head) + " |\n|" + " --- |"*len(head) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)
G = globals()
def load(n): exec(compile(open(os.path.join(HERE, "doc_e3", n)).read(), n, "exec"), G)
for n in ("gen2.py", "gen3.py", "gen4.py"): load(n)          # tables and figures first: section 0 quotes them
DECISION = "CONDITIONAL GO: experimental fabrication only"
assert N_RHP == 0 and N_GROW == 0 and not any(r['growing'] for r in TRAN), "the selected design shows a growing mode: the readiness text does not apply"
assert Z_AMP[0] >= 0.05, Z_AMP
assert N_NOTRUN == 0 and JN_MAX < 1, (N_NOTRUN, JN_MAX)
load("gen6.py"); load("gen1.py"); load("gen5.py")
txt = S1 + S2 + S3
out = "/tmp/amc21-revE3.draft.md" if os.environ.get("DRY") else os.path.join(HERE, "..", "..", "docs", "amc21-revE3.md")
open(out, "w").write(txt); print(out, "written:", len(txt.splitlines()), "lines")
print("decision:", DECISION, "| rows", N_ROWS, "| least-damped 100 MHz to 1.5 GHz", Z_AMP, "| within ratings to", L_OK, "dBm | loop min", LOOP_SUM_MIN, "| K", K_MIN, "mu", MU_MIN)
