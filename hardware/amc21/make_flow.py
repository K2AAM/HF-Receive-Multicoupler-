"""Signal-flow and protection block diagram for revision E.3 (amc21_signal_flow_revE3.png / .pdf). Block level only; the KiCad schematic is the electrical source."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(17, 8.6)); ax.set_xlim(0, 170); ax.set_ylim(0, 86); ax.axis("off")
def box(x, y, w, h, text, fc="#eef3f8", fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25", fc=fc, ec="#234", lw=1.0)); ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)
    return (x, y, w, h)
def arrow(p, q, col="#234", ls="-", lw=1.3, txt=None, dy=1.2):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="->", color=col, lw=lw, ls=ls))
    if txt: ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy, txt, ha="center", fontsize=6.8, color=col)
def R(b): return (b[0] + b[2], b[1] + b[3] / 2)
def L(b): return (b[0], b[1] + b[3] / 2)
def T(b): return (b[0] + b[2] / 2, b[1] + b[3])
def B(b): return (b[0] + b[2] / 2, b[1])
y = 62; h = 9
a = box(2, y + 6, 13, 6, "ANT A  J1\n90 V gas tube"); b_ = box(2, y - 4, 13, 6, "ANT B  J8\n90 V gas tube")
k1 = box(20, y, 12, h, "K1\nselect A / B\n(unused: 50 ohm)", fs=7.2); k5 = box(36, y, 12, h, "K5\npower-off\nbypass select"); k7 = box(52, y, 12, h, "K7\nantenna disconnect\n(two poles in series)", fc="#fde9d9")
k2 = box(68, y, 12, h, "K2\n10 dB pad\n(1 W parts)"); cl = box(84, y, 12, h, "diode clamp\n2 x 4 x 1N4148\n+ sense R27", fc="#fde9d9")
k3 = box(100, y, 11, h, "K3\nAM reject"); k4 = box(115, y, 11, h, "K4\n2 MHz HPF"); lp = box(130, y, 10, h, "low-pass\n(fixed)"); t1 = box(144, y, 9, h, "T1\n1 : 2"); 
for p, q in ((R(a), (20, y + 7)), (R(b_), (20, y + 2)), (R(k1), L(k5)), (R(k5), L(k7)), (R(k7), L(k2)), (R(k2), L(cl)), (R(cl), L(k3)), (R(k3), L(k4)), (R(k4), L(lp)), (R(lp), L(t1))): arrow(p, q)
q12 = box(144, 44, 20, 9, "Q1, Q2  PXT2222A followers\nQ3 sink, B-E protection\ndiodes D26, D27")
arrow(B(t1), (148.5, 53))
bus = box(40, 30, 124, 5, "low-impedance bus: ports 1 to 4 and 5 to 8, each half through 2.2 ohm", fc="#f4f4ee"); arrow(B(q12), (154, 35))
ports = []
for i in range(8):
    p = box(42 + i * 15.3, 14, 13, 10, f"port {i+1}\nPXT2222A follower\n32 mA, 2N4401 sink\n47 ohm, 1 uF", fs=6.8); arrow((48.5 + i * 15.3, 30), T(p)); ports.append(p)
    if i: o = box(43.5 + i * 15.3, 2, 10, 5, f"OUT {i+1}"); arrow(B(p), T(o))
k6 = box(18, 14, 14, 10, "K6\nOUT 1 changeover;\nline to R55 51 ohm\nwhen powered"); o1 = box(20, 2, 10, 5, "OUT 1"); arrow(L(ports[0]), R(k6)); arrow(B(k6), T(o1))
jp = box(22, 46, 11, 6, "JP2  1-2 ON\n2-3 OFF (default)", fs=7.2); arrow((40, y), (31, 52.3), col="#777"); ax.text(27, 57.5, "bypass line\n(no power)", fontsize=6.8, color="#777", ha="center"); arrow(B(jp), T(k6), col="#777")
# protection logic
u = box(70, 44, 60, 10, "U2 LM339 + TL431 2.5 V reference\n1 detector (hysteresis)   2 latch (JP1 default) / 1.4 s hold timer   3 combiner   4 undervoltage lockout", fc="#fde9d9", fs=7.5)
arrow(B(cl), (90, 54), col="#b5651d", txt="average clamp current (R28, C30)", dy=-3.4)
q5 = box(52, 44, 12, 7, "Q5 2N7000\n+ zener flyback", fc="#fde9d9"); arrow(L(u), R(q5), col="#b5651d", txt="K7 drive"); arrow(T(q5), B(k7), col="#b5651d")
mu = box(74, 37, 17, 4.6, "MUTE J10 (rear phono jack)", fs=6.8); arrow(T(mu), (82.5, 44), col="#b5651d", ls="--")
led = box(112, 37, 16, 4.6, "OVERLOAD LED J9", fs=6.8); arrow((120, 44), T(led), col="#b5651d", ls="--")
rs = box(94, 37, 15, 4.6, "RESET J11 (button)", fs=6.8); arrow(T(rs), (101.5, 44), col="#b5651d", ls="--")
ps = box(1, 44, 17, 10, "15 V DC in  J6\nfuse, TVS, chokes\nLM2940CT-12, heatsink\n12 V rail; relay rail\nthrough 4.7 ohm", fc="#f4f4ee", fs=6.8)
ax.text(2, 84, "HF receive multicoupler, revision E.3: signal flow and protection (block level)", fontsize=11, weight="bold")
ax.text(2, 79.5, "Orange: protection path. K7 is energized in normal use; overload, mute, low supply or loss of drive release it (two open contacts between the antenna and the amplifier; no contact goes to ground).\nDefaults: JP1 LATCH (a trip stays off until RESET, and RESET cannot reconnect while MUTE is held), JP2 OFF. Grey: power-off bypass, ANT A to OUT 1, only with JP2 on 1-2; it has NO overload protection.", fontsize=7.5, va="top")
fig.savefig("amc21_signal_flow_revE3.png", dpi=130, bbox_inches="tight"); fig.savefig("amc21_signal_flow_revE3.pdf", bbox_inches="tight"); print("signal-flow diagram written")
