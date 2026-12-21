"""Cut plan for prototype P1 (C1 r1, method 1).

Reads designs/cad/exports/cutlist.csv, places every part on stock with
explicit guillotine layouts (sheet goods) and first-fit-decreasing (battens),
checks overlaps, bounds and kerf, and writes:

  cut-plan.pdf      one page per stock item, part ids and sizes
  cut-plan.csv      every part with its stock item and position

Run from the repository root:  python3 prototype/p1/cut_plan.py
Needs matplotlib.
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CUTLIST = os.path.join(HERE, "..", "..", "designs", "cad", "exports", "cutlist.csv")
KERF = 4.0          # store panel saw / circular saw blade, mm
BATTEN_KERF = 3.0   # mitre saw, mm
SHEET = (2500.0, 1220.0)
XPS = (1250.0, 600.0)
BATTEN = 2400.0

parts = {r["id"]: r for r in csv.DictReader(open(CUTLIST, newline=""))}


def dims(pid):
    r = parts[pid]
    return float(r["length_mm"]), float(r["width_mm"]), r["part"]


# Prototype additions, not in the CAD cut list (see build-guide.md)
EXTRA = {
    "X01": (728.0, 60.0, "Hinge packer strip, rear wall"),
    "X02": (30.0, 400.0, "Divider guide strip"),
    "X03": (30.0, 400.0, "Divider guide strip"),
    "X04": (30.0, 400.0, "Divider guide strip"),
    "X05": (30.0, 400.0, "Divider guide strip"),
    "X06": (30.0, 200.0, "PVC strip clamp bar"),
    "X07": (30.0, 200.0, "PVC strip clamp bar"),
}


def size(pid, rotate=False):
    if pid in EXTRA:
        w, h, name = EXTRA[pid]
    else:
        w, h, name = dims(pid)
    return (h, w, name) if rotate else (w, h, name)


def strip_row(ids, x0, y0, rotate=()):
    """Place parts left to right from (x0, y0), one kerf apart."""
    out, x = [], x0
    for pid in ids:
        w, h, name = size(pid, pid in rotate)
        out.append((pid, x, y0, w, h, name))
        x += w + KERF
    return out


def column(ids, x0, y0):
    out, y = [], y0
    for pid in ids:
        w, h, name = size(pid)
        out.append((pid, x0, y, w, h, name))
        y += h + KERF
    return out


STRIP_A = 643.0  # first store rip: lid length along slope (642.9) + margin
YB = STRIP_A + KERF

# 15 mm exterior plywood: outer skins, divider (15 mm in P1, see guide), packer, small strips
sheet15 = (
    strip_row(["P49", "P14", "P01"], 0, 0)
    + strip_row(["X02", "X03", "X04", "X05", "X06", "X07"], 2246, 0)
    + strip_row(["P21", "P35", "P42"], 0, YB)
    + [("X01", 1708, YB) + size("X01")]
    + [("P60", 1708, YB + 60 + KERF) + size("P60", True)]
)
# 9 mm exterior plywood: inner skins + rain screen
sheet9 = strip_row(["P55", "P59", "P20"], 0, 0) + strip_row(["P34", "P41", "P48", "P13"], 0, YB)

# XPS 40 mm boards 1250 x 600, cut with a knife (no guillotine constraint).
# P11 is pieced from two halves (P11a/P11b): butt joints are fine inside a closed core.
def xps(pid, x, y, rotate=False, w=None, h=None, tag=None):
    W, H, name = size(pid, rotate)
    return (tag or pid, x, y, w or W, h or H, name)


xps1 = [xps("P54", 0, 0), xps("P19", 702, 0), xps("P30", 702, 450), xps("P31", 702, 503),
        xps("P10", 856, 503)]
p11w, p11h, _ = size("P11")
xps2 = [xps("P40", 0, 0), xps("P47", 472, 0), xps("P32", 996, 0, rotate=True),
        xps("P11", 0, 449, w=p11w, h=p11h / 2, tag="P11a"),
        xps("P11", 472, 374, w=p11w, h=p11h / 2, tag="P11b"),
        xps("P33", 831, 374), xps("P12", 831, 488)]

LAYOUTS = [
    ("Sheet 1 - exterior plywood 15 mm", SHEET, sheet15),
    ("Sheet 2 - exterior plywood 9 mm", SHEET, sheet9),
    ("XPS board 1 - 40 mm", XPS, xps1),
    ("XPS board 2 - 40 mm", XPS, xps2),
]


def check(title, stock, placed, kerf):
    W, H = stock
    for pid, x, y, w, h, _ in placed:
        assert x >= 0 and y >= 0 and x + w <= W + 1e-6 and y + h <= H + 1e-6, f"{title}: {pid} outside stock"
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            sep_x = a[1] + a[3] + kerf <= b[1] + 1e-6 or b[1] + b[3] + kerf <= a[1] + 1e-6
            sep_y = a[2] + a[4] + kerf <= b[2] + 1e-6 or b[2] + b[4] + kerf <= a[2] + 1e-6
            assert sep_x or sep_y, f"{title}: {a[0]} overlaps {b[0]}"


for title, stock, placed in LAYOUTS:
    check(title, stock, placed, KERF if "XPS" not in title else 2.0)

# every CAD part placed exactly once (battens handled below)
sheet_ids = {p[0] for _, _, pl in LAYOUTS for p in pl}
batten_ids = [pid for pid, r in parts.items() if "batten" in r["material"].lower() and "25x40" not in r["material"]]
spacer_ids = [pid for pid, r in parts.items() if "25x40" in r["material"]]
leg_ids = [pid for pid, r in parts.items() if "post" in r["material"].lower()]
expected = set(parts) - set(batten_ids) - set(spacer_ids) - set(leg_ids)
placed_cad = {p.rstrip("ab") if p.startswith("P11") else p for p in sheet_ids if p.startswith("P")}
missing = expected - placed_cad
assert not missing, f"not placed: {sorted(missing)}"


def ffd(ids, stock, kerf):
    items = sorted(((pid, dims(pid)[0]) for pid in ids), key=lambda t: -t[1])
    bars = []
    for pid, L in items:
        for bar in bars:
            if bar["left"] >= L + kerf:
                bar["parts"].append((pid, L))
                bar["left"] -= L + kerf
                break
        else:
            bars.append({"parts": [(pid, L)], "left": stock - L - kerf})
    return bars


bars40 = ffd(batten_ids, BATTEN, BATTEN_KERF)
bars25 = ffd(spacer_ids, BATTEN, BATTEN_KERF)
bars70 = ffd(leg_ids, BATTEN, BATTEN_KERF)
BAR_GROUPS = [("Batten 40 x 40, 2400 mm", bars40), ("Batten 25 x 40, 2400 mm", bars25),
              ("Post 70 x 70, 2400 mm", bars70)]

# ---------------------------------------------------------------- outputs
rows = []
with PdfPages(os.path.join(HERE, "cut-plan.pdf")) as pdf:
    for title, (W, H), placed in LAYOUTS:
        fig, ax = plt.subplots(figsize=(11.69, 8.27))
        ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.5))
        for pid, x, y, w, h, name in placed:
            extra = pid.startswith("X")
            ax.add_patch(Rectangle((x, y), w, h, fc="#f3d9a4" if extra else "#cfe3f3", ec="k", lw=0.8))
            label = f"{pid}\n{w:.0f} x {h:.0f}" if min(w, h) > 80 else f"{pid} {w:.0f}x{h:.0f}"
            ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=7 if min(w, h) > 80 else 5,
                    rotation=90 if h > 2 * w and w < 80 else 0)
            rows.append([title, pid, name, f"{w:.1f}", f"{h:.1f}", f"{x:.0f}", f"{y:.0f}"])
        ax.set_xlim(-50, W + 50)
        ax.set_ylim(H + 50, -50)
        ax.set_aspect("equal")
        ax.set_title(f"OpenCatShelter C1 r1 - prototype P1 cut plan - {title} ({W:.0f} x {H:.0f} mm)", fontsize=10)
        note = (f"Kerf {KERF:.0f} mm. Sizes are rectangles: cut slopes, bevels and openings at home from the drawings. "
                "Blue = CAD part, orange = prototype addition (build guide).")
        if "Sheet" in title:
            note += f"\nStore cuts: 1) rip the full length at {STRIP_A:.0f} mm, 2) cross-cut each strip left to right, 3) rip small pieces."
        ax.text(0, H + 40, note, fontsize=7, va="top")
        ax.axis("off")
        pdf.savefig(fig)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    y = 0
    for title, bars in BAR_GROUPS:
        ax.text(0, y - 30, title, fontsize=9, weight="bold")
        for n, bar in enumerate(bars, 1):
            ax.add_patch(Rectangle((0, y), BATTEN, 60, fill=False, lw=1))
            x = 0
            for pid, L in bar["parts"]:
                ax.add_patch(Rectangle((x, y), L, 60, fc="#cfe3f3", ec="k", lw=0.6))
                ax.text(x + L / 2, y + 30, f"{pid}\n{L:.0f}", ha="center", va="center", fontsize=5.5)
                rows.append([f"{title} #{n}", pid, dims(pid)[2], f"{L:.1f}", "", f"{x:.0f}", ""])
                x += L + BATTEN_KERF
            ax.text(BATTEN + 20, y + 30, f"#{n}  offcut {bar['left']:.0f}", fontsize=6, va="center")
            y += 90
        y += 70
    ax.set_xlim(-50, BATTEN + 350)
    ax.set_ylim(y, -80)
    ax.set_aspect("auto")
    ax.axis("off")
    ax.set_title("Prototype P1 cut plan - battens and posts (kerf 3 mm; lengths are the long side, "
                 "angle cuts per cut list)", fontsize=10)
    pdf.savefig(fig)
    plt.close(fig)

with open(os.path.join(HERE, "cut-plan.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["stock", "id", "part", "length_mm", "width_mm", "x_mm", "y_mm"])
    w.writerows(rows)

for title, bars in BAR_GROUPS:
    print(f"{title}: {len(bars)} bar(s), offcuts {[round(b['left']) for b in bars]}")
print("all layouts checked: in bounds, no overlap, kerf respected, every CAD part placed")
