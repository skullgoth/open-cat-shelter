"""Cut plan for prototype P1 (C1 r1.1, method 1).

Reads designs/cad/exports/cutlist.xlsx, places every part on stock and writes:

  cut-plan.pdf      one page per sheet / board, one page for battens and posts
  cut-plan.xlsx     every part with its stock item and position

Sheet goods and boards: guillotine packing (every cut runs edge to edge of the
current piece, as a store panel saw cuts), part rotation allowed.
Battens and posts: first-fit decreasing.
Every layout is checked: inside the stock, no overlap, kerf respected, every
CAD part placed exactly once.

Run from the repository root:  python3 prototype/p1/cut_plan.py
Needs matplotlib and openpyxl. Works for any parameter set exported by the CAD.
"""
import os
import random
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from sheets import read_rows, write_rows  # noqa: E402
CUTLIST = os.path.join(HERE, "..", "..", "designs", "cad", "exports", "cutlist.xlsx")
KERF = 4.0          # store panel saw / circular saw, mm
XPS_KERF = 2.0      # knife
BATTEN_KERF = 3.0   # mitre saw
SHEET = (2500.0, 1220.0)
BOARD = (1250.0, 600.0)
BAR = 2400.0

rows = [{k: str(v) for k, v in r.items()} for r in read_rows(CUTLIST)]


def group_of(r):
    m = r["material"].lower()
    if m.startswith("xps"):
        return "xps"
    if "plywood" in m:
        mt = re.search(r"(\d+(?:\.\d+)?)\s*mm", r["material"])
        return f"ply{float(mt.group(1) if mt else r['thickness_mm']):.0f}"
    if "post" in m:
        return "post"
    if "batten" in m:
        return f"batten{float(r['thickness_mm']):.0f}"
    sys.exit(f"unknown material: {r['material']}")


groups = {}
for r in rows:
    g, L, Wd = group_of(r), float(r["length_mm"]), float(r["width_mm"])
    if g == "xps" and min(L, Wd) > min(BOARD):
        # insulation larger than a board: butt-jointed strips, each as wide as a board allows
        long_, short = max(L, Wd), min(L, Wd)
        n = int(-(-short // min(BOARD)))
        for k in range(n):
            w = min(BOARD) if k < n - 1 else round(short - (n - 1) * min(BOARD), 1)
            groups.setdefault(g, []).append((f"{r['id']}{'abcdefgh'[k]}", long_, w, r["part"] + f" (strip {k + 1}/{n}, butt joint)"))
        continue
    groups.setdefault(g, []).append((r["id"], L, Wd, r["part"]))

# Prototype additions (build guide), cut from the outer-skin sheet offcuts
outer_t = [g for g in groups if g.startswith("ply")]
outer = max(outer_t, key=lambda g: int(g[3:]))
wall = sum(float(r["thickness_mm"]) for r in rows if r["part"].startswith("Front wall - ") and "insulation" not in r["part"]
           and r["part"].endswith(("outer skin", "inner skin", "batten bottom")))
width = max(float(r["length_mm"]) for r in rows if r["part"] == "Front wall - outer skin")
EXTRA = [("X01", width, 60.0, "Hinge packer strip, rear wall")]
EXTRA += [(f"X0{i}", 200.0, 30.0, "PVC strip clamp bar") for i in (2, 3)]
groups[outer] += EXTRA


def guillotine_once(items, stock, kerf, split_short=True):
    """Best-area-fit guillotine packing of items in the given order."""
    W, H = stock
    sheets = []
    for pid, a, b, name in items:
        best = None
        for si, (free, _) in enumerate(sheets):
            for fi, (fx, fy, fw, fh) in enumerate(free):
                for w, h in ((a, b), (b, a)):
                    if w <= fw + 1e-6 and h <= fh + 1e-6:
                        waste = fw * fh - w * h
                        if best is None or waste < best[0]:
                            best = (waste, si, fi, w, h)
        if best is None:
            if max(a, b) > max(W, H) or min(a, b) > min(W, H):
                sys.exit(f"{pid} {a}x{b} larger than stock {W}x{H}")
            sheets.append(([(0.0, 0.0, W, H)], []))
            free = sheets[-1][0]
            w, h = (a, b) if a <= W and b <= H else (b, a)
            best = (0, len(sheets) - 1, 0, w, h)
        _, si, fi, w, h = best
        free, placed = sheets[si]
        fx, fy, fw, fh = free.pop(fi)
        placed.append((pid, fx, fy, w, h, name))
        rw, rh = fw - w - kerf, fh - h - kerf
        # split along the shorter leftover so the bigger offcut stays whole
        if (rw < rh) == split_short:
            if rw > 0:
                free.append((fx + w + kerf, fy, rw, h))
            if rh > 0:
                free.append((fx, fy + h + kerf, fw, rh))
        else:
            if rw > 0:
                free.append((fx + w + kerf, fy, rw, fh))
            if rh > 0:
                free.append((fx, fy + h + kerf, w, rh))
    return [p for _, p in sheets]


def guillotine(items, stock, kerf, tries=4000):
    """Multi-start: several sort orders and seeded shuffles; fewest sheets, then most compact last sheet."""
    rng = random.Random(1)
    orders = [sorted(items, key=k) for k in (lambda t: -t[1] * t[2], lambda t: -max(t[1], t[2]),
                                               lambda t: -min(t[1], t[2]), lambda t: -(t[1] + t[2]))]
    for _ in range(tries):
        o = sorted(items, key=lambda t: -t[1] * t[2])
        i, j = rng.randrange(len(o)), rng.randrange(len(o))
        o[i], o[j] = o[j], o[i]
        if rng.random() < 0.5:
            k = rng.randrange(len(o))
            o.insert(rng.randrange(len(o)), o.pop(k))
        orders.append(o)
    best, best_key = None, None
    for o in orders:
        for split in (True, False):
            res = guillotine_once(o, stock, kerf, split)
            key = (len(res), sum(w * h for _, _, _, w, h, _ in res[-1]))
            if best_key is None or key < best_key:
                best, best_key = res, key
    return best


def check(title, stock, placed, kerf):
    W, H = stock
    for pid, x, y, w, h, _ in placed:
        assert x >= -1e-6 and y >= -1e-6 and x + w <= W + 1e-6 and y + h <= H + 1e-6, f"{title}: {pid} outside stock"
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            sep_x = a[1] + a[3] + kerf <= b[1] + 1e-6 or b[1] + b[3] + kerf <= a[1] + 1e-6
            sep_y = a[2] + a[4] + kerf <= b[2] + 1e-6 or b[2] + b[4] + kerf <= a[2] + 1e-6
            assert sep_x or sep_y, f"{title}: {a[0]} overlaps {b[0]}"


def ffd(items, stock, kerf):
    bars = []
    for pid, L, _, name in sorted(items, key=lambda t: -t[1]):
        assert L <= stock, f"{pid} longer than {stock}"
        for bar in bars:
            if bar["left"] >= L + kerf:
                bar["parts"].append((pid, L, name))
                bar["left"] -= L + kerf
                break
        else:
            bars.append({"parts": [(pid, L, name)], "left": stock - L - kerf})
    return bars


LAYOUTS = []
for g in sorted(k for k in groups if k.startswith("ply")):
    for n, placed in enumerate(guillotine(groups[g], SHEET, KERF), 1):
        LAYOUTS.append((f"Plywood {g[3:]} mm - sheet {n}", SHEET, placed, KERF))
for n, placed in enumerate(guillotine(groups["xps"], BOARD, XPS_KERF), 1):
    LAYOUTS.append((f"XPS 40 mm - board {n}", BOARD, placed, XPS_KERF))
for title, stock, placed, kerf in LAYOUTS:
    check(title, stock, placed, kerf)

BAR_GROUPS = []
for g in sorted(k for k in groups if k.startswith("batten")):
    sec = next(r["material"] for r in rows if group_of(r) == g)
    BAR_GROUPS.append((f"{sec}, {BAR:.0f} mm", ffd(groups[g], BAR, BATTEN_KERF)))
BAR_GROUPS.append(("Post 70 x 70, 2400 mm", ffd(groups["post"], BAR, BATTEN_KERF)))

placed_ids = [p[0] for _, _, pl, _ in LAYOUTS for p in pl] + [p[0] for _, bars in BAR_GROUPS for b in bars for p in b["parts"]]
expected = [p[0] for g in groups.values() for p in g]
assert sorted(placed_ids) == sorted(expected), "every part must be placed exactly once"

# ---------------------------------------------------------------- outputs
out = []
with PdfPages(os.path.join(HERE, "cut-plan.pdf")) as pdf:
    for title, (W, H), placed, kerf in LAYOUTS:
        fig, ax = plt.subplots(figsize=(11.69, 8.27))
        ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.5))
        for pid, x, y, w, h, name in placed:
            ax.add_patch(Rectangle((x, y), w, h, fc="#f3d9a4" if pid.startswith("X") else "#cfe3f3", ec="k", lw=0.8))
            big = min(w, h) > 80
            ax.text(x + w / 2, y + h / 2, f"{pid}\n{w:.0f} x {h:.0f}" if big else f"{pid} {w:.0f}x{h:.0f}",
                    ha="center", va="center", fontsize=7 if big else 5, rotation=90 if (h > 2 * w and w < 80) else 0)
            out.append([title, pid, name, f"{w:.1f}", f"{h:.1f}", f"{x:.0f}", f"{y:.0f}"])
        ax.set_xlim(-50, W + 50)
        ax.set_ylim(H + 60, -50)
        ax.set_aspect("equal")
        ax.set_title(f"OpenCatShelter C1 r1.1 - prototype P1 cut plan - {title} ({W:.0f} x {H:.0f} mm)", fontsize=10)
        ax.text(0, H + 40, f"Kerf {kerf:.0f} mm. Rectangles only: cut slopes and openings at home from the drawings. "
                "Blue = CAD part (id = cut list), orange = prototype addition (build guide).", fontsize=7, va="top")
        ax.axis("off")
        pdf.savefig(fig)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    y = 0
    for title, bars in BAR_GROUPS:
        ax.text(0, y - 30, title, fontsize=9, weight="bold")
        for n, bar in enumerate(bars, 1):
            ax.add_patch(Rectangle((0, y), BAR, 60, fill=False, lw=1))
            x = 0
            for pid, L, name in bar["parts"]:
                ax.add_patch(Rectangle((x, y), L, 60, fc="#cfe3f3", ec="k", lw=0.6))
                ax.text(x + L / 2, y + 30, f"{pid}\n{L:.0f}", ha="center", va="center", fontsize=5.5)
                out.append([f"{title} #{n}", pid, name, f"{L:.1f}", "", f"{x:.0f}", ""])
                x += L + BATTEN_KERF
            ax.text(BAR + 20, y + 30, f"#{n}  offcut {bar['left']:.0f}", fontsize=6, va="center")
            y += 90
        y += 70
    ax.set_xlim(-50, BAR + 350)
    ax.set_ylim(y, -80)
    ax.axis("off")
    ax.set_title("Prototype P1 cut plan - battens and posts (kerf 3 mm; lengths are the long side, angle cuts per cut list)",
                 fontsize=10)
    pdf.savefig(fig)
    plt.close(fig)

write_rows(os.path.join(HERE, "cut-plan.xlsx"), ["stock", "id", "part", "length_mm", "width_mm", "x_mm", "y_mm"],
           out, title="Cut plan")

for title, _, placed, _ in LAYOUTS:
    print(f"{title}: {len(placed)} parts")
for title, bars in BAR_GROUPS:
    print(f"{title}: {len(bars)} bar(s), offcuts {[round(b['left']) for b in bars]}")
print("checked: in bounds, no overlap, kerf respected, every part placed once")
