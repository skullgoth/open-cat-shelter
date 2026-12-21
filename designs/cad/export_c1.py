# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Export C1.FCStd: STEP, parameters, BOM + cut list (.xlsx), PDF drawings, DXF panel layouts.
Run: freecadcmd -c "exec(open('designs/cad/export_c1.py').read())"   (needs matplotlib, ezdxf, openpyxl)
"""
import math, os, sys, collections
import FreeCAD as App, Part, TechDraw, Import
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon
import ezdxf

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "designs", "cad")
EXP = os.path.join(HERE, "exports")
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from sheets import write_rows  # noqa: E402
os.makedirs(os.path.join(EXP, "dxf"), exist_ok=True)
doc = App.openDocument(os.path.join(HERE, "C1.FCStd"))
P = doc.getObject("Parameters")
P.set("OpenAngle", "0 deg")
doc.recompute()


def v(a):
    q = P.get(a)
    return float(q.Value) if hasattr(q, "Value") else float(q)


PITCH = math.degrees(math.atan(v("Slope")))
parts = [o for o in doc.Objects if hasattr(o, "BomRole")]
FACE = {"outer": "#cc9961", "inner": "#eed6a8", "batten": "#a87545", "insulation": "#9ecbea",
        "leg": "#735233", "screen": "#d9d9d1", "spacer": "#a87545", "divider": "#e0c28c"}

# ------------------------------------------------------------------ STEP + parameters
Import.export(parts, os.path.join(EXP, "C1.step"))
prows, r = [], 2
while P.getContents(f"A{r}"):
    prows.append([P.getContents(f"A{r}"), str(P.get(f"B{r}")), P.getContents(f"C{r}")])
    r += 1
write_rows(os.path.join(EXP, "parameters.xlsx"), ["parameter", "value", "meaning"], prows, title="Parameters",
           text=("value",), wrap=("meaning",))

# ------------------------------------------------------------------ panel frames
LID_PL = App.Placement(App.Vector(-v("SideOverhang"), v("LidY0"), v("LidZ0")), App.Rotation(App.Vector(1, 0, 0), PITCH))
# panel -> (2D mapping from local shape, normal axis index, local transform, view note)
PANELS = collections.OrderedDict([
    ("Front wall", ("xz", 1, None, "seen from the front")),
    ("Rear wall", ("xz", 1, None, "seen from the front (inside face)")),
    ("Left wall", ("yz", 0, None, "seen from inside, front to the left")),
    ("Right wall", ("yz", 0, None, "seen from outside, front to the left")),
    ("Side opening framing", ("yz", 0, None, "in the wall that carries the side opening")),
    ("Floor", ("xy", 2, None, "plan, front at the bottom")),
    ("Roof lid", ("xy", 2, LID_PL, "lid local frame, front edge at the bottom")),
    ("Roof screen", ("xy", 2, LID_PL, "screen local frame, front edge at the bottom")),
    ("Divider", ("yz", 0, None, "seen from the left")),
    ("Baffles", ("xz", 1, None, "seen from the front")),
    ("Legs", ("xz", 1, None, "")),
])
IDX = {"x": 0, "y": 1, "z": 2}


def local_shape(o, s=None):
    s = o.Shape if s is None else s
    tr = PANELS[o.BomPanel][2]
    if tr is not None:
        s = s.transformed(tr.inverse().toMatrix())
    return s


def to2d(pt, mapping):
    c = (pt.x, pt.y, pt.z)
    return (c[IDX[mapping[0]]], c[IDX[mapping[1]]])


def outline(o, solid):
    """Largest face whose normal is the panel normal -> outer loop and holes in 2D."""
    mapping, ni, _, _ = PANELS[o.BomPanel]
    s = local_shape(o, solid)
    best = None
    for fc in s.Faces:
        n = fc.normalAt(*fc.Surface.parameter(fc.CenterOfMass)) if hasattr(fc.Surface, "parameter") else None
        try:
            n = fc.normalAt(0, 0)
        except Exception:
            continue
        if abs(abs((n.x, n.y, n.z)[ni]) - 1) < 1e-6 and (best is None or fc.Area > best.Area):
            best = fc
    loops = []
    for wi, wire in enumerate(best.Wires):
        pts = [to2d(vx.Point, mapping) for vx in Part.Wire(Part.__sortEdges__(wire.Edges)).OrderedVertexes]
        loops.append(pts)
    bb = s.BoundBox
    thick = (bb.XLength, bb.YLength, bb.ZLength)[ni]
    return loops, thick


def cut_note(loops):
    outer = loops[0]
    us = [p[0] for p in outer]; ws = [p[1] for p in outer]
    L, H = max(us) - min(us), max(ws) - min(ws)
    notes = []
    if len(outer) > 4:
        notes.append("profile, see drawing")
    elif len(outer) == 4:
        # trapezoid: report short side
        xs = sorted(set(round(u, 1) for u in us))
        if len(xs) == 2:
            hl = [p[1] for p in outer if abs(p[0] - xs[0]) < 0.1]
            hr = [p[1] for p in outer if abs(p[0] - xs[1]) < 0.1]
            a, b = max(hl) - min(hl), max(hr) - min(hr)
            if abs(a - b) > 0.2:
                notes.append(f"sloped edge {PITCH:.1f} deg: {a:.0f} / {b:.0f} mm")
    for h in loops[1:]:
        hu = [p[0] for p in h]; hw = [p[1] for p in h]
        notes.append(f"opening {max(hu)-min(hu):.0f} x {max(hw)-min(hw):.0f} at {min(hu)-min(us):.0f}, {min(hw)-min(ws):.0f}")
    return L, H, "; ".join(notes)


# ------------------------------------------------------------------ cut list + BOM
rows = []
for o in parts:
    sols = o.Shape.Solids
    for k, so in enumerate(sols):
        loops, t = outline(o, so)
        L, H, note = cut_note(loops)
        label = o.Label + (f" ({chr(97 + k)})" if len(sols) > 1 else "")
        if "(sloped)" in o.Label:
            lp = loops[0]
            longest = max(math.dist(a, b) for a, b in zip(lp, lp[1:] + lp[:1]))
            L, H = longest, v("Batten")
            note = f"length along slope {longest:.0f}, both ends cut at {PITCH:.1f} deg"
        if o.BomRole in ("batten", "spacer", "leg"):
            note = (note + "; " if note else "") + ("bevelled top edge" if "bevelled" in o.Label else "")
            note = note.strip("; ")
        panel = o.BomPanel
        if panel == "Side opening framing":  # drawn and listed with the wall that carries it
            panel = "Right wall" if v("MirrorSide") > 0.5 else "Left wall"
        rows.append(dict(obj=o, loops=loops, panel=panel, part=label, role=o.BomRole,
                         material=o.BomMaterial, stock=o.BomStock, t=round(t, 1), L=round(max(L, H), 1),
                         W=round(min(L, H), 1), note=note, area=so.Volume / max(t, 1e-6)))
order = list(PANELS)
rows.sort(key=lambda r: (order.index(r["panel"]), ["outer", "batten", "insulation", "inner", "spacer", "screen", "divider", "leg"].index(r["role"]), r["part"]))
for i, r in enumerate(rows, 1):
    r["id"] = f"P{i:02d}"
write_rows(os.path.join(EXP, "cutlist.xlsx"),
           ["id", "panel", "part", "material", "thickness_mm", "length_mm", "width_mm", "cut_note"],
           [[r["id"], r["panel"], r["part"], r["material"], r["t"], r["L"], r["W"], r["note"]] for r in rows],
           title="Cut list")
agg = collections.OrderedDict()
for r in rows:
    a = agg.setdefault(r["material"], dict(stock=r["stock"], n=0, lin=0.0, area=0.0, role=r["role"]))
    a["n"] += 1; a["lin"] += r["L"]; a["area"] += r["area"]
bom = []
for i, (m, a) in enumerate(agg.items(), 1):
    if a["role"] in ("batten", "spacer", "leg"):
        q, unit = a["lin"] / 1000, "m"
        est = f"{math.ceil(q * 1.15 / 2.4)} x 2.4 m"
    else:
        q, unit = a["area"] / 1e6, "m2"
        sheet_area = 2.5 * 1.22 if "sheet" in a["stock"] else 1.25 * 0.6
        est = f"{math.ceil(q * 1.15 / sheet_area)} x {a['stock']}"
    bom.append([i, m, a["stock"], a["n"], round(q, 2), unit, est])
for i, (m, s_, u) in enumerate((
        ("Screws stainless A2 6x100 (corner and floor joints through wood; tip stays in the 44 mm batten)", "box", "~40"),
        ("Screws stainless A2 4x30 (skins to battens)", "box", "~300"),
        ("Exterior PU wood glue D4", "bottle 750 g", "1"),
        ("EPDM gasket, lid rim [guess]", "roll", "~2.6 m"),
        ("Hinges, stop chains, latches, leg brackets: see prototype/p1 shopping list", "set", "1"),
        ("Clear flexible PVC strip curtain (not modelled)", "m", "~1"),
), len(agg) + 1):
    bom.append([i, m, s_, "", u, "", ""])
write_rows(os.path.join(EXP, "bom.xlsx"),
           ["item", "material", "stock", "pieces", "net_quantity", "unit", "estimated_stock_qty_with_15pct_waste"],
           bom, title="BOM")

# ------------------------------------------------------------------ drawing helpers
A3 = (16.54, 11.69)


def frame(fig, title, sheet_no, n_sheets):
    fig.text(0.015, 0.975, title, fontsize=13, weight="bold", va="top")
    fig.text(0.985, 0.975, f"OpenCatShelter C1 - method 1 sealed sandwich panels | sheet {sheet_no}/{n_sheets}",
             fontsize=8, ha="right", va="top")
    fig.text(0.985, 0.012, "All dimensions in mm. Generated from C1.FCStd by export_c1.py. Values marked [guess] in parameters.xlsx are unconfirmed. Not for fabrication before prototype review.",
             fontsize=7, ha="right", color="#555")


def dim(ax, p, q, off, text=None, horiz=True, fs=7):
    (x1, y1), (x2, y2) = p, q
    if horiz:
        y = off
        ax.annotate("", (x1, y), (x2, y), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
        ax.plot([x1, x1], [y1, y], lw=0.3, color="k"); ax.plot([x2, x2], [y2, y], lw=0.3, color="k")
        ax.text((x1 + x2) / 2, y, text or f"{abs(x2-x1):.0f}", ha="center", va="bottom", fontsize=fs)
    else:
        x = off
        ax.annotate("", (x, y1), (x, y2), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
        ax.plot([x1, x], [y1, y1], lw=0.3, color="k"); ax.plot([x2, x], [y2, y2], lw=0.3, color="k")
        ax.text(x, (y1 + y2) / 2, text or f"{abs(y2-y1):.0f}", ha="right", va="center", fontsize=fs, rotation=90)


def draw_loops(ax, loops, color, lw=0.6, alpha=1.0, hatch=None):
    import matplotlib.path as mpath
    from matplotlib.patches import PathPatch
    verts, codes = [], []

    def area(lp):
        return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(lp, lp[1:] + lp[:1])) / 2

    s0 = area(loops[0]) > 0
    loops = [loops[0]] + [lp if (area(lp) > 0) != s0 else lp[::-1] for lp in loops[1:]]
    for lp in loops:
        verts += lp + [lp[0]]
        codes += [mpath.Path.MOVETO] + [mpath.Path.LINETO] * (len(lp) - 1) + [mpath.Path.CLOSEPOLY]
    ax.add_patch(PathPatch(mpath.Path(verts, codes), facecolor=color, edgecolor="k", lw=lw, alpha=alpha, hatch=hatch))


def section(shapes_roles, normal, d):
    out = []
    for s, role in shapes_roles:
        try:
            wires = s.slice(normal, d)
        except Exception:
            wires = []
        for wr in wires:
            if wr.isClosed():
                out.append(([(vx.Point.x, vx.Point.y, vx.Point.z) for vx in Part.Wire(Part.__sortEdges__(wr.Edges)).OrderedVertexes], role))
    return out


def proj(shape, view):
    """Visible + outline edges projected; returns list of polylines in drawing coordinates."""
    d = {"front": App.Vector(0, -1, 0), "left": App.Vector(-1, 0, 0), "top": App.Vector(0, 0, 1)}[view]
    res = TechDraw.projectEx(shape, d)
    lines = []
    for comp in (res[0], res[1], res[3]):
        if comp is None or comp.isNull():
            continue
        for e in comp.Edges:
            pts = e.discretize(Deflection=0.5) if e.Length > 0.5 else [e.Vertexes[0].Point, e.Vertexes[-1].Point]
            if view == "front":
                lines.append([(p.y, -p.x) for p in pts])  # -> (x, z)
            elif view == "left":
                lines.append([(-p.y, -p.x) for p in pts])  # -> (y, z), front at left? y increases to the right
            else:
                lines.append([(p.x, p.y) for p in pts])
    return lines


def fix_view(lines, ref_bb):
    """Align projected lines to model coordinates using the bounding box."""
    xs = [p[0] for l in lines for p in l]; ys = [p[1] for l in lines for p in l]
    return lines, (min(xs), max(xs), min(ys), max(ys))


# ------------------------------------------------------------------ PDF
pdf_path = os.path.join(EXP, "C1-drawings.pdf")
W, D, T, G = v("Width"), v("Depth"), v("Wall"), v("GroundClearance")
O, F, I, B = v("OuterSkin"), v("Core"), v("InnerSkin"), v("Batten")
ez, eh, ew = v("EntryZ"), v("EntryHeight"), v("EntryWidth")
fx, sy = v("FrontEntryX"), v("SideEntryY")
all_shape = Part.makeCompound([o.Shape for o in parts if o.BomPanel not in ("Divider", "Baffles")])
bb_all = all_shape.BoundBox
panel_list = [p for p in PANELS if any(r["panel"] == p for r in rows)]
n_sheets = 3 + len(panel_list)
sheet = 0
with PdfPages(pdf_path) as pdf:
    # ---- sheet 1: general arrangement
    sheet += 1
    fig = plt.figure(figsize=A3)
    frame(fig, "General arrangement (closed roof, left-exit variant)" if v("MirrorSide") == 0 else "General arrangement (mirrored variant)", sheet, n_sheets)
    views = [("front", "Front elevation", (0.04, 0.38, 0.30, 0.55)), ("left", "Left elevation (front at right)", (0.36, 0.38, 0.30, 0.55)),
             ("top", "Plan (front at bottom)", (0.68, 0.38, 0.30, 0.55))]
    for view, ttl, rect in views:
        ax = fig.add_axes(rect)
        lines = proj(all_shape, view)
        xs = [p[0] for l in lines for p in l]; ys = [p[1] for l in lines for p in l]
        # translate to model coordinates
        if view == "front":
            dx, dy = bb_all.XMin - min(xs), bb_all.ZMin - min(ys)
        elif view == "left":
            dx, dy = bb_all.YMin - min(xs), bb_all.ZMin - min(ys)
        else:
            dx, dy = bb_all.XMin - min(xs), bb_all.YMin - min(ys)
        for l in lines:
            ax.plot([p[0] + dx for p in l], [p[1] + dy for p in l], lw=0.5, color="k")
        ax.set_aspect("equal"); ax.axis("off"); ax.set_title(ttl, fontsize=9)
        if view == "front":
            dim(ax, (0, G), (W, G), -60, f"body {W:.0f}")
            dim(ax, (bb_all.XMin, bb_all.ZMax), (bb_all.XMax, bb_all.ZMax), bb_all.ZMax + 30, f"roof {bb_all.XLength:.0f}")
            dim(ax, (0, 0), (0, bb_all.ZMax), -70, f"{bb_all.ZMax:.0f}", horiz=False)
            dim(ax, (0, 0), (0, G), -25, f"{G:.0f}", horiz=False)
            dim(ax, (fx, ez), (fx + ew, ez), ez - 25, f"{ew:.0f}")
            dim(ax, (fx + ew, ez), (fx + ew, ez + eh), fx + ew + 30, f"{eh:.0f}", horiz=False)
            dim(ax, (0, ez + eh), (fx, ez + eh), ez + eh + 25, f"{fx:.0f}")
            dim(ax, (W, 0), (W, ez), W + 30, f"{ez:.0f}", horiz=False)
        elif view == "left":
            dim(ax, (0, G), (D, G), -60, f"body {D:.0f}")
            dim(ax, (bb_all.YMin, bb_all.ZMax), (bb_all.YMax, bb_all.ZMax), bb_all.ZMax + 30, f"roof {bb_all.YLength:.0f}")
        else:
            dim(ax, (bb_all.XMin, bb_all.YMin), (bb_all.XMax, bb_all.YMin), bb_all.YMin - 50, f"{bb_all.XLength:.0f}")
            dim(ax, (bb_all.XMin, bb_all.YMin), (bb_all.XMin, bb_all.YMax), bb_all.XMin - 40, f"{bb_all.YLength:.0f}", horiz=False)
    ax = fig.add_axes((0.04, 0.04, 0.92, 0.30)); ax.axis("off")
    txt = (f"Wall / floor / lid build-up (outside to inside): outer plywood {O:.0f} | batten frame {F:.0f} x {B:.0f} with {F:.0f} mm insulation core | inner plywood {I:.0f}  = {T:.0f} mm\n"
           f"Clear interior {v('ClearWidth'):.0f} x {v('ClearDepth'):.0f} mm, height {v('FrontHeight'):.0f} front / {v('RearHeight'):.0f} rear, roof pitch {PITCH:.1f} deg. Floor underside {G:.0f} mm above ground.\n"
           f"Openings {ew:.0f} x {eh:.0f} mm clear, sill {v('EntrySill'):.0f} mm above floor. Front opening and side opening swap sides with parameter MirrorSide.\n"
           "ENV-01: every panel edge and every opening is framed by battens; the insulation only touches battens and skins (checked in CAD, see verification.txt).\n"
           "Corners are lapped: the front and rear outer skins cover the side-wall edges; side cores butt on the front/rear outer skins; the floor nests between the wall inner skins.\n"
           "Joints are screwed through solid wood only: through the side wall batten zone into the end battens of the front/rear core, and through the wall bottom battens into the floor battens.\n"
           "Not modelled yet: hinges, stay and latch, gasket, PVC strips, divider guides, vents, drip edges, leg fixings, edge radii (WEL-02 >= 3 mm, to apply at fabrication).")
    ax.text(0, 1, txt, va="top", fontsize=8.5, linespacing=1.7)
    pdf.savefig(fig); plt.close(fig)

    # ---- sheet 2: sections
    sheet += 1
    fig = plt.figure(figsize=A3)
    frame(fig, "Sections - sandwich and joints", sheet, n_sheets)
    sr = [(o.Shape, o.BomRole) for o in parts]
    zc = ez + eh / 2
    ax = fig.add_axes((0.03, 0.08, 0.45, 0.84))
    for pts, role in section(sr, App.Vector(0, 0, 1), zc):
        draw_loops(ax, [[(p[0], p[1]) for p in pts]], FACE[role], lw=0.4, hatch="xx" if role == "insulation" else None)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"A-A horizontal section at z = {zc:.0f} (through both openings), front at bottom", fontsize=9)
    dim(ax, (0, 0), (W, 0), -40, f"{W:.0f}")
    dim(ax, (0, 0), (0, D), -40, f"{D:.0f}", horiz=False)
    xc = round(v("Width") * 0.3)
    ax = fig.add_axes((0.52, 0.50, 0.45, 0.42))
    for pts, role in section(sr, App.Vector(1, 0, 0), xc):
        draw_loops(ax, [[(p[1], p[2]) for p in pts]], FACE[role], lw=0.4, hatch="xx" if role == "insulation" else None)
    ax.autoscale_view(); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"B-B vertical section at x = {xc:.0f}, front at left", fontsize=9)
    # detail corner
    ax = fig.add_axes((0.52, 0.06, 0.22, 0.40))
    for pts, role in section(sr, App.Vector(0, 0, 1), zc):
        draw_loops(ax, [[(p[0], p[1]) for p in pts]], FACE[role], lw=0.5, hatch="xx" if role == "insulation" else None)
    ax.set_xlim(-20, 3 * T); ax.set_ylim(-20, 3 * T); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Detail C: front-left corner (lapped joint)", fontsize=9)
    for a_, b_, t_ in ((0, O, O), (O, O + F, F), (O + F, T, I)):
        dim(ax, (a_, 3 * T), (b_, 3 * T), 3 * T - 12, f"{t_:.0f}", fs=6)
    dim(ax, (3 * T, 0), (3 * T, O), 3 * T - 6, f"{O:.0f}", horiz=False, fs=6)
    dim(ax, (3 * T, O), (3 * T, O + F), 3 * T - 6, f"{F:.0f}", horiz=False, fs=6)
    dim(ax, (3 * T, O + F), (3 * T, T), 3 * T - 6, f"{I:.0f}", horiz=False, fs=6)
    dim(ax, (0, O), (0, O + B), -10, f"{B:.0f}", horiz=False, fs=6)
    ax = fig.add_axes((0.76, 0.06, 0.22, 0.40))
    for pts, role in section(sr, App.Vector(1, 0, 0), xc):
        draw_loops(ax, [[(p[1], p[2]) for p in pts]], FACE[role], lw=0.5, hatch="xx" if role == "insulation" else None)
    ax.set_xlim(-60, 3 * T); ax.set_ylim(G - 30, G + 3 * T); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Detail D: floor to front wall", fontsize=9)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=FACE[k], ec="k", hatch="xx" if k == "insulation" else None) for k in ("outer", "batten", "insulation", "inner")]
    fig.legend(handles, ["outer plywood", "batten (solid wood)", "insulation", "inner plywood"], loc="lower left", fontsize=8, ncol=4)
    pdf.savefig(fig); plt.close(fig)

    # ---- sheet 3: cut list table
    sheet += 1
    fig = plt.figure(figsize=A3)
    frame(fig, "Cut list (every part, IDs used on the panel sheets)", sheet, n_sheets)
    ax = fig.add_axes((0.02, 0.03, 0.96, 0.92)); ax.axis("off")
    cells = [[r["id"], r["part"], r["material"].split(" [")[0][:34], f"{r['t']:.0f}", f"{r['L']:.0f}", f"{r['W']:.0f}", r["note"][:70]] for r in rows]
    tb = ax.table(cellText=cells, colLabels=["ID", "Part", "Material", "T", "L", "W", "Cut note"], loc="upper left",
                  colWidths=[0.04, 0.27, 0.22, 0.04, 0.05, 0.05, 0.33], cellLoc="left")
    tb.auto_set_font_size(False); tb.set_fontsize(5.6); tb.scale(1, 0.62)
    pdf.savefig(fig); plt.close(fig)

    # ---- one sheet per panel
    for panel in panel_list:
        sheet += 1
        prs = [r for r in rows if r["panel"] == panel]
        mapping, ni, tr, note = PANELS[panel]
        layers = [("outer", "Outer skin"), ("batten", "Core: battens + insulation"), ("inner", "Inner skin")]
        if panel in ("Roof screen", "Divider", "Baffles", "Legs", "Side opening framing"):
            layers = [(None, "Parts")]
        fig = plt.figure(figsize=A3)
        frame(fig, f"{panel} - {note}", sheet, n_sheets)
        n = len(layers)
        dxf = ezdxf.new(); msp = dxf.modelspace()
        xoff = 0.0
        for k, (role, ttl) in enumerate(layers):
            ax = fig.add_axes((0.03 + k * (0.95 / n), 0.36, 0.95 / n - 0.02, 0.56))
            sel = [r for r in prs if role is None or r["role"] == role or (role == "batten" and r["role"] == "insulation")]
            if not sel:
                ax.axis("off"); continue
            for r in sel:
                draw_loops(ax, r["loops"], FACE[r["role"]], hatch="xx" if r["role"] == "insulation" else None)
                us = [p[0] for p in r["loops"][0]]; ws = [p[1] for p in r["loops"][0]]
                ax.text((min(us) + max(us)) / 2, (min(ws) + max(ws)) / 2, r["id"], fontsize=6, ha="center", va="center",
                        rotation=90 if (max(ws) - min(ws)) > 3 * (max(us) - min(us)) else 0,
                        bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))
                for lp in r["loops"]:
                    msp.add_lwpolyline([(p[0] + xoff, p[1]) for p in lp], close=True, dxfattribs={"layer": f"{r['role']}"})
                msp.add_text(r["id"], dxfattribs={"layer": "ids", "height": 8}).set_placement(((min(us) + max(us)) / 2 + xoff, (min(ws) + max(ws)) / 2))
            allu = [p[0] for r in sel for p in r["loops"][0]]; allw = [p[1] for r in sel for p in r["loops"][0]]
            u0, u1, w0, w1 = min(allu), max(allu), min(allw), max(allw)
            span = max(u1 - u0, w1 - w0)
            dim(ax, (u0, w0), (u1, w0), w0 - 0.06 * span, f"{u1-u0:.0f}")
            dim(ax, (u0, w0), (u0, w1), u0 - 0.06 * span, f"{w1-w0:.0f}", horiz=False)
            # chain dims of vertical members / openings along the bottom
            edges = sorted(set(round(e, 1) for r in sel if r["role"] in ("batten", "outer", "inner") for lp in r["loops"]
                               for e in [min(p[0] for p in lp), max(p[0] for p in lp)]))
            if 2 < len(edges) <= 14:
                for a, b2 in zip(edges, edges[1:]):
                    if b2 - a > 1:
                        dim(ax, (a, w0), (b2, w0), w0 - 0.13 * span, f"{b2-a:.0f}", fs=5.5)
            hed = sorted(set(round(e, 1) for r in sel if r["role"] in ("batten", "outer", "inner") for lp in r["loops"]
                             for e in [min(p[1] for p in lp), max(p[1] for p in lp)]))
            if 2 < len(hed) <= 14:
                for a, b2 in zip(hed, hed[1:]):
                    if b2 - a > 1:
                        dim(ax, (u1, a), (u1, b2), u1 + 0.10 * span, f"{b2-a:.0f}", horiz=False, fs=5.5)
            ax.set_xlim(u0 - 0.2 * span, u1 + 0.15 * span); ax.set_ylim(w0 - 0.2 * span, w1 + 0.08 * span)
            ax.set_aspect("equal"); ax.axis("off"); ax.set_title(ttl, fontsize=9)
            xoff += (u1 - u0) + 150
        dxf.saveas(os.path.join(EXP, "dxf", panel.lower().replace(" ", "-") + ".dxf"))
        ax = fig.add_axes((0.03, 0.03, 0.94, 0.30)); ax.axis("off")
        cells = [[r["id"], r["part"], r["material"].split(" [")[0][:40], f"{r['t']:.0f}", f"{r['L']:.0f}", f"{r['W']:.0f}", r["note"][:80]] for r in prs]
        tb = ax.table(cellText=cells, colLabels=["ID", "Part", "Material", "T", "L", "W", "Cut note"], loc="upper left",
                      colWidths=[0.04, 0.26, 0.24, 0.04, 0.05, 0.05, 0.32], cellLoc="left")
        tb.auto_set_font_size(False); tb.set_fontsize(6.5); tb.scale(1, 1.0)
        pdf.savefig(fig); plt.close(fig)
print("exported", len(rows), "parts,", sheet, "sheets")
