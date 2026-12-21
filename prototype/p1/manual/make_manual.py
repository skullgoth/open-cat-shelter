# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Picture assembly manual for prototype P1, drawn from the CAD model.

Run from the repository root (FreeCAD 26.3 with matplotlib):
    freecadcmd -c "exec(open('prototype/p1/manual/make_manual.py').read())"
Writes prototype/p1/manual/assembly-manual.pdf (and page previews in manual/png/, not versioned).

Every view is an orthographic line drawing of the real CAD solids: parts added in
a step are drawn bold and pulled out along their assembly direction, parts already
in place are grey. Prototype hardware that is not in the CAD yet (packer, hinges,
brackets, flaps, liner) is drawn from the build-guide dimensions.
"""
import math
import os
import sys

import numpy as np
import FreeCAD as App
import Part
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.collections import LineCollection, PolyCollection  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

ROOT = os.path.join(os.getcwd())
CAD = os.path.join(ROOT, "designs", "cad", "C1.FCStd")
OUT = os.path.join(ROOT, "prototype", "p1", "manual")
V = App.Vector
sys.path.insert(0, os.path.join(ROOT, "tools"))
from sheets import read_rows  # noqa: E402

doc = App.openDocument(CAD)
P = doc.getObject("Parameters")


def par(alias):
    q = P.get(alias)
    return float(q.Value) if hasattr(q, "Value") else float(q)


W, D, WALL = par("Width"), par("Depth"), par("Wall")
OS, CORE, IS = par("OuterSkin"), par("Core"), par("InnerSkin")
G = par("GroundClearance")

# ------------------------------------------------------------------ part ids from the cut list
cut = read_rows(os.path.join(ROOT, "designs", "cad", "exports", "cutlist.xlsx"))
ids_by_label = {}
for r in cut:
    base = r["part"].split(" (")[0] if "insulation (" in r["part"] else r["part"]
    ids_by_label.setdefault(base, []).append(r["id"])


def pid(label):
    ids = ids_by_label.get(label, [])
    if len(ids) > 1:
        return f"{ids[0]}–{ids[-1][1:]}"
    return ids[0] if ids else ""


SOLIDS = {o.Label: o for o in doc.Objects if hasattr(o, "BomRole") and o.Visibility}


def S(label):
    return SOLIDS[label].Shape.copy()


def panel(name):
    return [l for l, o in SOLIDS.items() if o.BomPanel == name]


def role(label):
    return SOLIDS[label].BomRole if label in SOLIDS else "extra"


# ------------------------------------------------------------------ projection and drawing
class View:
    def __init__(self, az=-35.0, el=28.0):
        a, e = math.radians(az), math.radians(el)
        cam = V(math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))
        self.c = cam * -1  # looks into the scene
        self.c.normalize()
        sx = self.c.cross(V(0, 0, 1))
        sx.normalize()
        self.sx = sx
        self.sy = sx.cross(self.c)

    def p(self, v):
        return (v.dot(self.sx), v.dot(self.sy))

    def depth(self, v):
        return v.dot(self.c)


INK, GREY = "#111111", "#a8a8a8"
FILL = {"insulation": (0.84, 0.93, 1.0), "extra": (0.99, 0.93, 0.80), "hw": (0.82, 0.84, 0.88)}


def shade(n, view, base=(1, 1, 1), ctx=False):
    """Headlight from the viewer, slightly from the upper left: faces never go dark."""
    light = view.c * -1 + view.sy * 0.6 - view.sx * 0.3
    light.normalize()
    k = 0.84 + 0.16 * max(0.0, n.dot(light))
    if ctx:
        return (0.95, 0.95, 0.95)
    return tuple(min(1, c * k) for c in base)


def draw_shape(ax, shape, view, kind="new", fillbase=(1, 1, 1), lw=None):
    """Painter per face: front-facing faces of one solid, far to near, fill + outline."""
    items = []
    for f in shape.Faces:
        try:
            u0, u1, v0, v1 = f.ParameterRange
            n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        except Exception:
            continue
        if n.dot(view.c) > -1e-6:
            continue
        verts, tris = f.tessellate(1.0)
        if not tris:
            continue
        polys = [[view.p(verts[i]) for i in t] for t in tris]
        edges = [[view.p(q) for q in e.discretize(Deflection=0.5)] for e in f.Edges]
        d = sum(view.depth(q) for q in verts) / len(verts)
        items.append((d, polys, edges, n))
    items.sort(key=lambda t: -t[0])
    ctx = kind == "ctx"
    for _, polys, edges, n in items:
        col = shade(n, view, fillbase, ctx)
        ax.add_collection(PolyCollection(polys, facecolors=[col], edgecolors=[col], linewidths=0.4, zorder=next(Z)))
        ax.add_collection(LineCollection(edges, colors=GREY if ctx else INK,
                                         linewidths=lw or (0.4 if ctx else 0.9), zorder=next(Z), capstyle="round"))


class Counter:
    def __init__(self):
        self.n = 0

    def __next__(self):
        self.n += 1
        return self.n


Z = Counter()


def center(shape):
    b = shape.BoundBox
    return V((b.XMin + b.XMax) / 2, (b.YMin + b.YMax) / 2, (b.ZMin + b.ZMax) / 2)


RES = 1900  # raster width in pixels


def render(ax, view, objs):
    """Z-buffer line art. objs: [(shape, kind, base_rgb)]. Lines where part, face plane or depth changes."""
    tris = []  # (u0,v0,d0,u1,v1,d1,u2,v2,d2, obj, face, r,g,b)
    fid = 0
    for oi, (shape, kind, base) in enumerate(objs):
        for f in shape.Faces:
            try:
                u0, u1, v0, v1 = f.ParameterRange
                n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
            except Exception:
                continue
            if n.dot(view.c) > 1e-6:
                continue
            verts, tt = f.tessellate(0.5)
            col = shade(n, view, base, kind == "ctx")
            fid += 1
            pv = [(view.p(q)[0], view.p(q)[1], view.depth(q)) for q in verts]
            for t in tt:
                tris.append([*pv[t[0]], *pv[t[1]], *pv[t[2]], oi, fid, *col])
    if not tris:
        return
    T = np.array(tris, dtype=float)
    us, vs = T[:, [0, 3, 6]], T[:, [1, 4, 7]]
    umin, umax, vmin, vmax = us.min(), us.max(), vs.min(), vs.max()
    pad = 0.03 * max(umax - umin, vmax - vmin)
    umin, umax, vmin, vmax = umin - pad, umax + pad, vmin - pad, vmax + pad
    sc = RES / (umax - umin)
    Wp, Hp = RES, int((vmax - vmin) * sc) + 1
    zb = np.full((Hp, Wp), np.inf)
    ob = np.full((Hp, Wp), -1, dtype=int)
    fb = np.full((Hp, Wp), -1, dtype=int)
    img = np.ones((Hp, Wp, 3))
    for t in T:
        x = (t[[0, 3, 6]] - umin) * sc
        y = (vmax - t[[1, 4, 7]]) * sc
        z = t[[2, 5, 8]]
        x0, x1 = max(int(np.floor(x.min())), 0), min(int(np.ceil(x.max())), Wp - 1)
        y0, y1 = max(int(np.floor(y.min())), 0), min(int(np.ceil(y.max())), Hp - 1)
        if x1 < x0 or y1 < y0:
            continue
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l0 = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / den
        l1 = ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / den
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3)
        if not m.any():
            continue
        zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        w = m & (zz < sub - 1e-6)
        sub[w] = zz[w]
        ob[y0:y1 + 1, x0:x1 + 1][w] = int(t[9])
        fb[y0:y1 + 1, x0:x1 + 1][w] = int(t[10])
        img[y0:y1 + 1, x0:x1 + 1][w] = t[11:14]
    # edges: object change, face change with different shade, or depth jump
    kinds = np.array([o[1] == "new" for o in objs] + [False])
    edge_new = np.zeros((Hp, Wp), bool)
    edge_ctx = np.zeros((Hp, Wp), bool)
    for dy, dx in ((0, 1), (1, 0)):
        A = (slice(0, Hp - dy), slice(0, Wp - dx))
        B = (slice(dy, Hp), slice(dx, Wp))
        oa, obb = ob[A], ob[B]
        diff = (oa != obb)
        same = ~diff & (oa >= 0)
        sh = np.abs(img[A] - img[B]).sum(axis=2) > 0.02
        za, zb2 = zb[A], zb[B]
        jump = same & np.isfinite(za) & np.isfinite(zb2) & (np.abs(za - zb2) > 4.0)
        e = diff | (same & (fb[A] != fb[B]) & sh) | jump
        isnew = kinds[np.where(oa >= 0, oa, -1)] | kinds[np.where(obb >= 0, obb, -1)]
        front_new = np.where(za <= zb2, kinds[np.where(oa >= 0, oa, -1)], kinds[np.where(obb >= 0, obb, -1)])
        edge_new[A] |= e & (front_new | (diff & isnew))
        edge_ctx[A] |= e
    # thicken new-part lines
    thick = edge_new.copy()
    thick[1:, :] |= edge_new[:-1, :]
    thick[:, 1:] |= edge_new[:, :-1]
    thick[1:, 1:] |= edge_new[:-1, :-1]
    img[edge_ctx & ~thick] = (0.62, 0.62, 0.62)
    img[thick] = (0.07, 0.07, 0.07)
    ax.imshow(img, extent=(umin, umax, vmin, vmax), interpolation="antialiased", zorder=1)
    ax.set_xlim(umin, umax)
    ax.set_ylim(vmin, vmax)


def scene(ax, view, ctx=(), new=(), offset=None, labels=True, arrows=True, extra=()):
    """ctx: labels or shapes in place (grey). new: label | (tag, shape, rgb[, offset]) pulled by offset."""
    offset = offset or V(0, 0, 0)
    objs = []
    for c in ctx:
        objs.append((S(c) if isinstance(c, str) else c[1], "ctx", (1, 1, 1)))
    tags = []
    for n in new:
        if isinstance(n, str):
            sh, base, tag, off = S(n), FILL.get(role(n), (1, 1, 1)), pid(n), offset
        else:
            tag, sh, base = n[0], n[1], n[2]
            off = n[3] if len(n) > 3 else offset
        c0 = center(sh)
        if not isinstance(n, str) and len(n) > 4:  # arrow aims at the part's moved position (screws)
            c0 = c0 + n[4]
        sh.translate(off)
        objs.append((sh, "new", base))
        if tag:
            tags.append((tag, c0, center(sh)))
    for e in extra:
        objs.append((e[0], "new", e[1]))
    render(ax, view, objs)
    if arrows:
        for tag, c0, c1 in tags:
            if (c1 - c0).Length > 1:
                ax.annotate("", xy=view.p(c0), xytext=view.p(c1), zorder=900,
                            arrowprops=dict(arrowstyle="-|>", lw=0.9, ls=(0, (4, 3)), color=INK, shrinkA=0, shrinkB=0))
    if labels:
        for tag, c0, c1 in tags:
            if not tag.strip():
                continue
            x, y = view.p(c1)
            ax.text(x, y, tag, fontsize=7, ha="center", va="center", zorder=1000, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=INK, lw=0.6))
    ax.set_aspect("equal")
    ax.axis("off")


# ------------------------------------------------------------------ pictograms
def screw_icon(ax, x, y, length, dia, count, s=1.0):
    """Countersunk screw seen from the side, with size and count."""
    L = 46 * s
    head = [(x, y + 7 * s), (x + 7 * s, y + 3 * s), (x + 7 * s, y - 3 * s), (x, y - 7 * s)]
    ax.add_patch(Polygon(head, closed=True, fc="white", ec=INK, lw=0.9))
    ax.add_patch(Rectangle((x + 7 * s, y - 2.5 * s), L - 9 * s, 5 * s, fc="white", ec=INK, lw=0.9))
    ax.add_patch(Polygon([(x + L - 2 * s, y + 2.5 * s), (x + L + 4 * s, y), (x + L - 2 * s, y - 2.5 * s)], fc="white", ec=INK, lw=0.9))
    for k in range(5):
        xx = x + (12 + k * 7) * s
        ax.plot([xx, xx + 3.5 * s], [y - 2.5 * s, y + 2.5 * s], color=INK, lw=0.6)
    ax.text(x + L / 2, y - 12 * s, f"{dia} × {length}", ha="center", va="top", fontsize=8)
    ax.text(x + L + 12 * s, y, f"×{count}", ha="left", va="center", fontsize=11, weight="bold")


def glue_icon(ax, x, y, s=1.0):
    ax.add_patch(FancyBboxPatch((x, y - 12 * s), 16 * s, 22 * s, boxstyle="round,pad=1", fc="white", ec=INK, lw=0.9))
    ax.add_patch(Polygon([(x + 4 * s, y + 10 * s), (x + 8 * s, y + 20 * s), (x + 12 * s, y + 10 * s)], fc="white", ec=INK, lw=0.9))
    ax.add_patch(Circle((x + 8 * s, y - 20 * s), 2.2 * s, fc=INK, ec=INK))
    ax.text(x + 8 * s, y - 2 * s, "PU", ha="center", va="center", fontsize=6, weight="bold")


def drill_icon(ax, x, y, dia, s=1.0):
    ax.add_patch(Rectangle((x, y - 3 * s), 30 * s, 6 * s, fc="white", ec=INK, lw=0.9))
    for k in range(4):
        ax.plot([x + (3 + k * 7) * s, x + (7 + k * 7) * s], [y - 3 * s, y + 3 * s], color=INK, lw=0.6)
    ax.add_patch(Polygon([(x + 30 * s, y + 3 * s), (x + 36 * s, y), (x + 30 * s, y - 3 * s)], fc="white", ec=INK, lw=0.9))
    ax.text(x + 18 * s, y - 9 * s, f"Ø{dia}", ha="center", va="top", fontsize=8)


def no_foam_icon(ax, x, y, s=1.0):
    """Panel edge: wood only, foam hidden (tick)."""
    ax.add_patch(Rectangle((x, y), 9 * s, 30 * s, fc="white", ec=INK, lw=0.9))
    ax.add_patch(Rectangle((x + 9 * s, y), 18 * s, 30 * s, fc=FILL["insulation"], ec=INK, lw=0.9))
    ax.add_patch(Rectangle((x + 27 * s, y), 6 * s, 30 * s, fc="white", ec=INK, lw=0.9))
    ax.add_patch(Rectangle((x, y + 30 * s), 33 * s, 8 * s, fc=(0.93, 0.85, 0.70), ec=INK, lw=0.9))
    ax.add_patch(Circle((x + 48 * s, y + 20 * s), 10 * s, fc="white", ec="#1b7f2a", lw=1.6))
    ax.plot([x + 43 * s, x + 47 * s, x + 54 * s], [y + 20 * s, y + 15 * s, y + 26 * s], color="#1b7f2a", lw=2)


def page(pdf, n, title_ids, draw, side=None, note=None):
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.text(0.035, 0.93, str(n) if n else "", fontsize=40, weight="bold", va="center")
    if title_ids:
        fig.text(0.10, 0.93, title_ids, fontsize=11, va="center", color="#333333")
    fig.text(0.965, 0.03, "OpenCatShelter C1 r2 · P1", fontsize=7, ha="right", color="#777777")
    ax = fig.add_axes((0.03, 0.05, 0.70 if side else 0.94, 0.82))
    draw(ax)
    if side:
        sax = fig.add_axes((0.75, 0.08, 0.22, 0.78))
        sax.set_xlim(0, 120)
        sax.set_ylim(0, 300)
        sax.axis("off")
        sax.add_patch(Rectangle((0, 0), 120, 300, fill=False, ec="#cccccc", lw=0.8))
        side(sax)
    if note:
        fig.text(0.035, 0.07, note, fontsize=9, va="bottom", color="#222222")
    pdf.savefig(fig)
    fig.savefig(os.path.join(OUT, "png", f"page-{pdf.get_pagecount():02d}.png"), dpi=110)
    plt.close(fig)


def hw_list(*rows):
    """Side box rows: ('screw', len, dia, n) | ('glue',) | ('drill', dia) | ('foam',) | ('text', str)."""
    def f(ax):
        y = 280
        for r in rows:
            if r[0] == "screw":
                screw_icon(ax, 10, y - 8, r[1], r[2], r[3], s=1.0)
                y -= 42
            elif r[0] == "glue":
                glue_icon(ax, 14, y - 20)
                y -= 52
            elif r[0] == "drill":
                drill_icon(ax, 10, y - 8, r[1])
                y -= 34
            elif r[0] == "foam":
                no_foam_icon(ax, 10, y - 45)
                y -= 58
            elif r[0] == "chain":
                from matplotlib.patches import Ellipse
                for k in range(5):
                    ax.add_patch(Ellipse((16 + k * 9, y - 8), 12, 6 if k % 2 == 0 else 3, fill=False, ec=INK, lw=1))
                ax.text(70, y - 8, r[1], fontsize=11, weight="bold", va="center")
                y -= 30
            elif r[0] == "text":
                ax.text(8, y - 6, r[1], fontsize=9, va="top")
                y -= 14 * (r[1].count("\n") + 1) + 8
    return f


class _Shift:
    """Axes proxy that moves every y coordinate down by dy (to stack a hw_list under a sketch)."""
    def __init__(self, ax, dy):
        self.ax, self.dy = ax, dy

    def text(self, x, y, *a, **k):
        return self.ax.text(x, y + self.dy, *a, **k)

    def plot(self, xs, ys, *a, **k):
        return self.ax.plot(xs, [v + self.dy for v in ys], *a, **k)

    def add_patch(self, p):
        p.set_transform(matplotlib.transforms.Affine2D().translate(0, self.dy) + self.ax.transData)
        return self.ax.add_patch(p)


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))


# ------------------------------------------------------------------ assemblies
FRONT, REAR, LEFT, RIGHT = panel("Front wall"), panel("Rear wall"), panel("Left wall"), panel("Right wall")
SIDEFR = panel("Side opening framing")
LEFT = LEFT + SIDEFR
FLOOR, LEGS, LID, SCREEN, DIV = panel("Floor"), panel("Legs"), panel("Roof lid"), panel("Roof screen"), panel("Divider")
BAF = panel("Baffles")
BAF_FIX = [l for l in BAF if "guide" in l or "rail" in l]
BAF_LOOSE = [l for l in BAF if l not in BAF_FIX]
RING = FRONT + REAR + LEFT + RIGHT
BODY = RING + FLOOR


def fuse(labels):
    return [S(l) for l in labels]


# prototype hardware (build guide)
REAR_TOP = SOLIDS["Rear wall - outer skin"].Shape.BoundBox.ZMax
PACKER = box(0, D, REAR_TOP - 60, W, 15, 60)
HINGE_X = (150, W / 2, W - 150)
HL = 80  # lift-off hinge (paumelle) length along its pin


def paumelle(xc):
    """Lift-off hinge, open flat: lower leaf on the packer, knuckle on the packer top line,
    upper leaf (goes on the lid) standing up. Pin sticks out on the right, the same on all three.
    Returns (shape, screw points of the lower leaf)."""
    y0, zk = D + 15, REAR_TOP
    knuckle = prism(V(xc - HL / 2, y0 + 5, zk), V(1, 0, 0), 5, HL, 12)
    pin = prism(V(xc + HL / 2, y0 + 5, zk), V(1, 0, 0), 2, 8, 8)
    low = box(xc - HL / 2, y0, zk - 40, HL, 2, 40)
    up = box(xc - HL / 2, y0, zk, HL, 2, 40)
    sh = knuckle.fuse([pin, low, up]).removeSplitter()
    pts = []
    for dx in (-25, 0, 25):
        for z, leaf in ((zk - 22, low), (zk + 22, up)):
            sh = sh.cut(hole(V(xc + dx, y0 + 2, z), V(0, -1, 0)))
        pts.append((V(xc + dx, y0 + 2, zk - 22), V(0, -1, 0)))
    return sh, pts


xm = W / 2
GUIDE_LABELS = [l for l in DIV if l.startswith("Divider guide")]
SLOT = par("DividerThk") + 2 * par("SlotPlay")
# liners lie in the nests only: between the baffle rails and the rear divider guides
NEST_Y0 = SOLIDS["Baffle floor rail L R"].Shape.BoundBox.YMax + 2
NEST_Y1 = D - WALL - par("GuideT") - 2
LINER_D = math.floor((NEST_Y1 - NEST_Y0) / 5) * 5
LINER_W = math.floor((W - 2 * WALL - par("DividerThk") - 2 * par("DividerGap") - 4) / 2 / 5) * 5
LINERS = [box(WALL + 2, NEST_Y0, par("FloorTop"), LINER_W, LINER_D, 4),
          box(W - WALL - 2 - LINER_W, NEST_Y0, par("FloorTop"), LINER_W, LINER_D, 4)]


LEG = 70.0
BT = 3.0  # bracket plate thickness


def prism(p0, d, r, length, n=10):
    """Faceted cylinder from p0 along unit vector d."""
    a = V(1, 0, 0) if abs(d.x) < 0.9 else V(0, 1, 0)
    u = d.cross(a)
    u.normalize()
    w = d.cross(u)
    pts = [p0 + u * (r * math.cos(2 * math.pi * k / n)) + w * (r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(d * length)


def screw(p0, d, dia=5, length=40):
    """Countersunk screw: head at p0 (on the face it goes into), shank along d."""
    return prism(p0 - d * 2, d, dia, 2).fuse(prism(p0, d, dia / 2, length)).removeSplitter()


SCREW_RGB = (0.6, 0.6, 0.66)


def screws_at(pts, dia, length, pull, base=None):
    """Scene items: screws at their final place (head at p, along d), pulled back by `pull` along -d,
    then moved with `base` (the offset of the part they come with). Dashed arrow to the hole."""
    base = base or V(0, 0, 0)
    return [(" ", screw(p, d, dia, length), SCREW_RGB, base - d * pull, base) for p, d in pts]


def lin(a, b, n):
    return [a + (b - a) * k / (n - 1) for k in range(n)] if n > 1 else [(a + b) / 2]


def strip_pts(label, n=3):
    """Screws through a thin strip into what it rests on: the floor (strip lying flat) or the nearest wall."""
    b = SOLIDS[label].Shape.BoundBox
    ext = {"x": b.XLength, "y": b.YLength, "z": b.ZLength}
    thin = min(ext, key=ext.get)
    long_ = max(ext, key=ext.get)
    c = V(b.Center)
    if thin == "z":
        head, d = V(c.x, c.y, b.ZMax), V(0, 0, -1)
    elif thin == "x":
        d = V(-1, 0, 0) if c.x < W / 2 else V(1, 0, 0)
        head = V(b.XMax if d.x < 0 else b.XMin, c.y, c.z)
    else:
        d = V(0, -1, 0) if c.y < D / 2 else V(0, 1, 0)
        head = V(c.x, b.YMax if d.y < 0 else b.YMin, c.z)
    lo, hi = {"x": (b.XMin, b.XMax), "y": (b.YMin, b.YMax), "z": (b.ZMin, b.ZMax)}[long_]
    pts = []
    for t in lin(lo + (hi - lo) / 6, hi - (hi - lo) / 6, n):
        q = V(head)
        setattr(q, long_, t)
        pts.append((q, d))
    return pts


def hole(p0, d):
    return prism(p0 - d * 5, d, 2.8, 20)


def leg_brackets(cx, cy):
    """Two L brackets on the inner faces of the leg at corner (cx, cy) in {0, 1}, with their 4 + 4 screws.
    Vertical leaf on the leg, horizontal leaf under the floor, kept within the leg width so the floor
    screws land in the floor batten. Returns (plates, screws); a screw is (shape, pull direction)."""
    plates, screws, holes = [], [], []
    x0 = 0 if cx == 0 else W - LEG
    y0 = 0 if cy == 0 else D - LEG
    sx = 1 if cx == 0 else -1  # towards the inside
    sy = 1 if cy == 0 else -1
    for along in ("x", "y"):  # bracket on the leg face normal to x, then to y
        if along == "x":
            fx = x0 + LEG if sx > 0 else x0  # inner face x
            ya = y0 + 15
            vert = box(fx if sx > 0 else fx - BT, ya, G - 40, BT, 40, 40)
            hor = box(fx if sx > 0 else fx - 40, ya, G - BT, 40, 40, BT)
            for z in (G - 30, G - 16):  # into the leg, along -sx
                p0 = V(fx + sx * BT, ya + 20, z)
                screws.append((screw(p0, V(-sx, 0, 0)), V(sx, 0, 0)))
                holes.append(hole(p0, V(-sx, 0, 0)))
            for d in (14, 30):  # up into the floor batten
                p0 = V(fx + sx * d, ya + 20, G - BT)
                screws.append((screw(p0, V(0, 0, 1)), V(0, 0, -1)))
                holes.append(hole(p0, V(0, 0, 1)))
        else:
            fy = y0 + LEG if sy > 0 else y0
            xa = x0 + 15
            vert = box(xa, fy if sy > 0 else fy - BT, G - 40, 40, BT, 40)
            hor = box(xa, fy if sy > 0 else fy - 40, G - BT, 40, 40, BT)
            for z in (G - 30, G - 16):
                p0 = V(xa + 20, fy + sy * BT, z)
                screws.append((screw(p0, V(0, -sy, 0)), V(0, sy, 0)))
                holes.append(hole(p0, V(0, -sy, 0)))
            for d in (14, 30):
                p0 = V(xa + 20, fy + sy * d, G - BT)
                screws.append((screw(p0, V(0, 0, 1)), V(0, 0, -1)))
                holes.append(hole(p0, V(0, 0, 1)))
        pl = vert.fuse(hor).removeSplitter()
        for h in holes:
            pl = pl.cut(h)
        plates.append(pl)
        holes = []
    return plates, screws


LEG_HW = {(cx, cy): leg_brackets(cx, cy) for cx in (0, 1) for cy in (0, 1)}
HINGES = [paumelle(x) for x in HINGE_X]
BRACKETS = [p for v in LEG_HW.values() for p in v[0]]
LEG_AT = {(0, 0): "Leg FL", (1, 0): "Leg FR", (0, 1): "Leg RL", (1, 1): "Leg RR"}


def flip(shape):
    """Floor laid upside down: half turn about the module's long axis, at floor height."""
    sh = shape.copy()
    sh.rotate(V(W / 2, D / 2, G), V(1, 0, 0), 180)
    return sh


FE = SOLIDS["Front wall - outer skin"].Shape.BoundBox
FX = par("FrontEntryX")
EZ, EH, EW = par("EntryZ"), par("EntryHeight"), par("EntryWidth")
SY = par("SideEntryY")
FLAP_W, FLAP_N = 60, 4
FLAP_L = int(EH - 10 + 5 + 30)  # 10 mm above the threshold, 30 mm clamped
BAR_L = EW + 60
FLAPS_F = [box(FX - 7.5 + i * 45, -4, EZ + 10, FLAP_W, 2, FLAP_L) for i in range(FLAP_N)]
CLAMP_F = box(FX - 30, -19, EZ + EH + 5, BAR_L, 15, 30)
FLAPS_S = [box(-4, SY - 7.5 + i * 45, EZ + 10, 2, FLAP_W, FLAP_L) for i in range(FLAP_N)]
CLAMP_S = box(-19, SY - 30, EZ + EH + 5, 15, BAR_L, 30)
GASKET = []
for lab in ("Front wall - outer skin", "Rear wall - outer skin", "Left wall - outer skin", "Right wall - outer skin"):
    sk = S(lab)
    top = max((f for f in sk.Faces if f.normalAt(*f.ParameterRange[::2]).z > 0.5), key=lambda f: f.CenterOfMass.z)
    GASKET.append(top.extrude(V(0, 0, 6)))

# ------------------------------------------------------------------ pages
os.makedirs(os.path.join(OUT, "png"), exist_ok=True)
for f in os.listdir(os.path.join(OUT, "png")):
    if f.startswith("page-") and f.endswith(".png"):
        os.remove(os.path.join(OUT, "png", f))

VIEW = View(-35, 26)
VIEW_BACK = View(145, 24)
VIEW_LOW = View(-35, -18)
VIEW_IN = View(150, 30)

_step = Counter()


def step():
    return next(_step)


with PdfPages(os.path.join(OUT, "assembly-manual.pdf")) as pdf:
    # cover
    def cover(ax):
        scene(ax, VIEW, ctx=[], new=BODY + LEGS + LID + SCREEN, labels=False, arrows=False)
    page(pdf, None, "OpenCatShelter  C1 r2  ·  P1", cover)

    # 1-18 each panel is built the same way: frame on the outer skin, XPS in the bays, inner skin screwed on
    def skin_screws(inner, outer, battens):
        sk = S(inner)
        oc = center(S(outer))
        face = max((f for f in sk.Faces if f.normalAt(*f.ParameterRange[::2]).dot(f.CenterOfMass - oc) > 0), key=lambda f: f.Area)
        n = face.normalAt(*face.ParameterRange[::2])
        p0 = face.CenterOfMass
        pts = []
        for l in battens:
            for so in SOLIDS[l].Shape.Solids:
                e = max(so.Edges, key=lambda e: e.Length)
                u = e.Vertexes[1].Point - e.Vertexes[0].Point
                L = u.Length
                u.normalize()
                c = so.CenterOfMass
                for t in lin(-L / 2 + 25, L / 2 - 25, max(2, round(L / 150) + 1)):
                    q = c + u * t
                    q = q + n * (p0 - q).dot(n)
                    pts.append((q, n * -1))
        return pts

    PANEL_BUILD = [("Front wall", FRONT, VIEW_IN, V(0, 160, 0)),
                   ("Rear wall", REAR, View(-30, 30), V(0, -160, 0)),
                   ("Left wall", LEFT, View(60, 30), V(160, 0, 0)),
                   ("Right wall", RIGHT, View(-120, 30), V(-160, 0, 0)),
                   ("Floor", FLOOR, View(-35, 55), V(0, 0, 160)),
                   ("Lid", LID, View(-35, -45), V(0, 0, -160))]
    for name, labels, view, off in PANEL_BUILD:
        outer = next(l for l in labels if role(l) == "outer")
        inner = next(l for l in labels if role(l) == "inner")
        batt = [l for l in labels if role(l) == "batten"]
        ins = [l for l in labels if role(l) == "insulation"]
        nb = sum(len(SOLIDS[l].Shape.Solids) for l in batt)
        pts = skin_screws(inner, outer, batt)
        ns = len(pts)
        upside = " · upside down" if name == "Lid" else ""

        def f1(ax, outer=outer, batt=batt, view=view, off=off):
            scene(ax, view, ctx=[outer], new=batt, offset=off)
        page(pdf, step(), f"{name}{upside}  ·  {pid(outer)} + {nb} × 44×44", f1,
             side=hw_list(("glue",), ("drill", 3), ("screw", 30, 4, f"≈{ns}"), ("text", "from the outer face\n↔ 150")))

        def f2(ax, outer=outer, batt=batt, ins=ins, view=view, off=off):
            scene(ax, view, ctx=[outer] + batt, new=ins, offset=off)
        page(pdf, step(), f"{name}  ·  XPS 40  {', '.join(pid(l) for l in ins)}", f2, side=hw_list(("text", "40 + 4 = 44"), ("glue",)))

        def f3(ax, outer=outer, batt=batt, ins=ins, inner=inner, view=view, off=off, pts=pts):
            scene(ax, view, ctx=[outer] + ins + batt,
                  new=[(pid(inner), S(inner), (1, 1, 1), off)] + screws_at(pts, 4, 30, 90, off))
        page(pdf, step(), f"{name}  ·  {pid(inner)}", f3, side=hw_list(("glue",), ("screw", 30, 4, f"≈{ns}"), ("text", "↔ 150"), ("foam",)))

    # 4 the six panels
    def s4(ax):
        sh = []
        offs = {"Front wall": V(0, -350, 0), "Rear wall": V(0, 350, 0), "Left wall": V(-350, 0, 0),
                "Right wall": V(350, 0, 0), "Floor": V(0, 0, -250), "Roof lid": V(0, 0, 350)}
        for name, labels in (("Front wall", FRONT), ("Rear wall", REAR), ("Left wall", LEFT), ("Right wall", RIGHT),
                             ("Floor", FLOOR), ("Roof lid", LID)):
            for l in labels:
                s = S(l)
                s.translate(offs[name])
                sh.append((pid(l) if role(l) == "outer" else "", s, FILL.get(role(l), (1, 1, 1)), V(0, 0, 0)))
        scene(ax, VIEW, new=sh, arrows=False)
    page(pdf, step(), "× 6", s4, side=hw_list(("foam",)))

    # 5 floor + legs: the floor is laid upside down, legs and brackets are screwed on its underside
    def s5(ax):
        ax.set_position((0.03, 0.05, 0.45, 0.82))
        up = V(0, 0, 1)
        new = []
        for k, l in LEG_AT.items():
            new.append((pid(l), flip(S(l)), (0.96, 0.92, 0.85), up * 200))
            new += [("", flip(p), FILL["hw"], up * 110) for p in LEG_HW[k][0]]
        scene(ax, View(-30, 55), ctx=[("", flip(S(l))) for l in FLOOR], new=new)
        # detail: one corner, real size, screws pulled out along their axis
        dax = ax.figure.add_axes((0.47, 0.10, 0.27, 0.74))
        clip = box(-5, -5, G - 60, 170, 170, 200)
        ctx = [("", flip(S(l).common(clip))) for l in FLOOR]
        plates, scr = LEG_HW[(0, 0)]
        nd = [("P72", flip(S("Leg FL")), (0.96, 0.92, 0.85), V(0, 0, 0))]
        nd += [("", flip(p), FILL["hw"], V(0, 0, 0)) for p in plates]
        for i, (sh, pull) in enumerate(scr):
            pv = flip(Part.makeLine(V(0, 0, 0), pull)).Vertexes  # direction after the flip
            d = pv[1].Point - pv[0].Point
            nd.append((" ", flip(sh), SCREW_RGB, d * (75 if i % 2 == 0 else 125)))
        scene(dax, View(40, 32), ctx=ctx, new=nd, labels=False)
        dax.set_title("1 leg = 2 brackets, 8 screws", fontsize=9)
    page(pdf, step(), f"{pid('Floor - outer skin (underside)')} upside down + 70×70 × 4", s5,
         side=hw_list(("text", "∟ × 8"), ("screw", 40, 5, 32), ("text", "4 into the leg\n4 into the floor\nper leg"), ("text", "leg 15 proud of\nthe floor edges")),
         note="Floor upside down. Each leg: 2 angle brackets on its two inner faces, one leaf on the leg, one on the floor. Keep the brackets within the leg width: the floor screws land in the floor batten.")

    # 6 rear wall stands on the floor (not screwed to it)
    def s6(ax):
        scene(ax, VIEW, ctx=FLOOR + LEGS, new=REAR, offset=V(0, 0, 250))
    page(pdf, step(), pid("Rear wall - outer skin"), s6, side=hw_list(("text", "↓ floor"), ("text", "no screw\ninto the floor")),
         note="The walls stand on the floor; their outer skins hang down over its edge. They are screwed to each other only.")

    # corner screws: side wall into the front/rear end batten (6 x 100), front/rear skin into the side wall (5 x 50)
    def corner_screws(end):
        y_end = D - OS - 22 if end == "rear" else OS + 22
        z_hi = (par("FloorTop") + par("RearHeight") if end == "rear" else par("FloorTop") + par("FrontHeight")) - 60
        zs = lin(par("FloorTop") + 50, z_hi, 5)
        out = []
        for x0, dx, side_off in ((0, 1, V(-300, 0, 0)), (W, -1, V(300, 0, 0))):
            pts = [(V(x0, y_end, z), V(dx, 0, 0)) for z in zs]
            skin = [(V(x0 + dx * (OS + CORE / 2), D if end == "rear" else 0, z), V(0, -1 if end == "rear" else 1, 0)) for z in zs]
            if end == "rear":  # side walls come in: their screws come with them; rear skin screws go into the arriving wall
                out += screws_at(pts, 6, 100, 90, side_off) + screws_at(skin, 5, 50, 90)
            else:  # front wall comes in: side-wall screws wait in place, front skin screws come with the front wall
                out += screws_at(pts, 6, 100, 90) + screws_at(skin, 5, 50, 90, V(0, -350, 0))
        return out

    # 7 side walls
    def s7(ax):
        scene(ax, VIEW, ctx=REAR + FLOOR + LEGS, new=[(pid("Left wall - outer skin"), S(l), FILL.get(role(l), (1, 1, 1)), V(-300, 0, 0)) if role(l) == "outer"
                                                     else ("", S(l), FILL.get(role(l), (1, 1, 1)), V(-300, 0, 0)) for l in LEFT] +
              [(pid("Right wall - outer skin"), S(l), FILL.get(role(l), (1, 1, 1)), V(300, 0, 0)) if role(l) == "outer"
               else ("", S(l), FILL.get(role(l), (1, 1, 1)), V(300, 0, 0)) for l in RIGHT] + corner_screws("rear"))
    page(pdf, step(), "", s7, side=hw_list(("drill", 4), ("screw", 100, 6, "2×5"), ("screw", 50, 5, "2×5"), ("text", "↔ 22  /  37")))

    # 8 front wall
    def s8(ax):
        scene(ax, VIEW, ctx=REAR + FLOOR + LEGS + LEFT + RIGHT, new=[(pid(l) if role(l) == "outer" else "", S(l), FILL.get(role(l), (1, 1, 1)), V(0, -350, 0)) for l in FRONT] + corner_screws("front"))
    page(pdf, step(), pid("Front wall - outer skin"), s8,
         side=hw_list(("drill", 4), ("screw", 100, 6, "2×5"), ("screw", 50, 5, "2×5")))

    # 8b skirt screws: body ring to floor
    def s8b(ax):
        zs = G + 37
        pts = [(V(x, 0, zs), V(0, 1, 0)) for x in lin(100, W - 100, 5)] + [(V(x, D, zs), V(0, -1, 0)) for x in lin(100, W - 100, 5)]
        pts += [(V(0, y, zs), V(1, 0, 0)) for y in lin(120, D - 120, 3)] + [(V(W, y, zs), V(-1, 0, 0)) for y in lin(120, D - 120, 3)]
        scene(ax, VIEW, ctx=FLOOR + LEGS + RING, new=screws_at(pts, 5, 50, 110))
    page(pdf, step(), "", s8b, side=hw_list(("drill", 4), ("screw", 50, 5, 16), ("text", "↕ 37"), ("text", "front, rear × 5\nsides × 3")),
         note="Body standing on the floor. Skirt screws 37 mm above the bottom edge, into the floor battens. Remove them to lift the body off.")

    # 9 gasket + packer + hinges (from behind)
    def s9(ax):
        ax.set_position((0.03, 0.05, 0.47, 0.82))
        scene(ax, VIEW_BACK, ctx=BODY + LEGS,
              new=[("X01", PACKER.copy(), FILL["extra"], V(0, 200, 0))] +
                  screws_at([(V(x, D + 15, REAR_TOP - 30), V(0, -1, 0)) for x in lin(60, W - 60, 6)], 5, 50, 90, V(0, 200, 0)) + [("paumelle" if i == 0 else "", h.copy(), FILL["hw"], V(0, 320, 0)) for i, (h, _) in enumerate(HINGES)] +
                  [it for _, pts in HINGES for it in screws_at(pts, 4, 25, 70, V(0, 320, 0))] +
                  [("", g.copy(), (0.25, 0.25, 0.25), V(0, 0, 120)) for g in GASKET])
        # detail: one paumelle, large, the two halves lifted apart along the pin
        dax = ax.figure.add_axes((0.51, 0.30, 0.22, 0.40))
        xc, y0, zk = HINGE_X[0], D + 15, REAR_TOP
        clip_low = box(xc - 60, y0 - 1, zk - 50, 120, 20, 50)
        h = HINGES[0][0]
        low = h.common(clip_low)
        up = h.cut(clip_low)
        scene(dax, View(150, 20), new=[("", low, FILL["hw"], V(0, 0, 0)), ("", up, FILL["hw"], V(35, 0, 0))], labels=False)
        dax.set_title("pin leaf on the packer, lid leaf slides off the pin", fontsize=8)
    page(pdf, step(), "X01 + EPDM", s9, side=hw_list(("screw", 50, 5, 6), ("text", "paumelle × 3\n(lift-off hinge)\npins all on the\nsame side →"), ("screw", 25, 4, "3 × 3"), ("text", "↔ 150 from each\nside, 1 in the middle")),
         note="Packer X01 on the rear wall, then 3 lift-off hinges with their lower leaf on it. The upper leaf goes on the lid at the next step (3 more screws each).")

    # 10 lid
    def s10(ax):
        scene(ax, VIEW, ctx=BODY + LEGS, new=[(pid(l) if role(l) == "outer" else "", S(l), FILL.get(role(l), (1, 1, 1)), V(0, 0, 300)) for l in LID])
    page(pdf, step(), pid("Lid - outer skin"), s10, side=hw_list(("text", "← 25 →  ↓ 40"), ("text", "∠ 110°"), ("chain", "× 2"), ("text", "⊓ × 2")))

    # screen screws: through each spacer into the lid (5), through the sheet into each spacer (4)
    def screen_screws():
        out = []
        for l in SCREEN:
            if role(l) != "spacer":
                continue
            sh = S(l)
            top = max(sh.Faces, key=lambda f: f.normalAt(*f.ParameterRange[::2]).z)
            n = top.normalAt(*top.ParameterRange[::2])
            e = max(top.Edges, key=lambda e: e.Length)
            u = e.Vertexes[1].Point - e.Vertexes[0].Point
            L = u.Length
            u.normalize()
            c = top.CenterOfMass
            out += screws_at([(c + u * t, n * -1) for t in lin(-L / 2 + 40, L / 2 - 40, 5)], 4, 40, 70, V(0, 0, 150))
            out += screws_at([(c + n * 10 + u * t, n * -1) for t in lin(-L / 2 + 70, L / 2 - 70, 4)], 4, 30, 70, V(0, 0, 330))
        return out

    # 11 screen
    def s11(ax):
        scene(ax, VIEW, ctx=BODY + LEGS + LID,
              new=[(pid(l), S(l), (1, 1, 1), V(0, 0, 150)) for l in SCREEN if role(l) == "spacer"] +
                  [(pid("Screen sheet"), S("Screen sheet"), (0.97, 0.97, 0.97), V(0, 0, 330))] + screen_screws())
    page(pdf, step(), f"{pid('Screen spacer L')}–{pid('Screen sheet')[1:]}", s11,
         side=hw_list(("screw", 40, 4, 15), ("screw", 30, 4, 12)))

    # ---- dimensioned plan (top view, lid off), mm
    def dim(ax, p, q, off, text, vertical=False):
        (x1, y1), (x2, y2) = p, q
        ox, oy = off
        for (x, y) in (p, q):
            ax.plot([x, x + ox], [y, y + oy], color="#777777", lw=0.5)
        a, b = (x1 + ox, y1 + oy), (x2 + ox, y2 + oy)
        ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<|-|>", lw=0.8, color=INK, shrinkA=0, shrinkB=0,
                                                         mutation_scale=7))
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ax.text(mx, my, text, fontsize=8.5, weight="bold", ha="center", va="center", rotation=90 if vertical else 0,
                bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none"))

    def plan(new, ctx=(), dims=(), title=""):
        def f(ax):
            ax.set_position((0.02, 0.05, 0.36, 0.82))
            pax = ax.figure.add_axes((0.37, 0.10, 0.37, 0.76))
            pax.add_patch(Rectangle((0, 0), W, D, fc=(0.93, 0.85, 0.70), ec=INK, lw=0.8))
            pax.add_patch(Rectangle((WALL, WALL), W - 2 * WALL, D - 2 * WALL, fc="white", ec=INK, lw=0.8))
            # entrances
            pax.add_patch(Rectangle((FX, 0), EW, WALL, fc="white", ec="white"))
            sx_ = 0 if par("MirrorSide") == 0 else W - WALL
            pax.add_patch(Rectangle((sx_, SY), WALL, EW, fc="white", ec="white"))
            for l, fc, ls in [(l, (0.85, 0.85, 0.85), "-") for l in ctx] + [(l, FILL["extra"], "-") for l in new]:
                b = SOLIDS[l].Shape.BoundBox
                pax.add_patch(Rectangle((b.XMin, b.YMin), b.XLength, b.YLength, fc=fc, ec=INK, lw=1.2 if l in new else 0.5, ls=ls))
            for d in dims:
                dim(pax, *d)
            pax.text(W / 2, -95, "FRONT", ha="center", fontsize=8, weight="bold")
            pax.set_xlim(-140, W + 140)
            pax.set_ylim(-140, D + 160)
            pax.set_aspect("equal")
            pax.axis("off")
            pax.set_title(title or "top view, mm", fontsize=9)
        return f

    def bb(l):
        return SOLIDS[l].Shape.BoundBox

    # baffles: guides on the side walls, rails on the floor, then the baffles drop in
    VIEW_TOP = View(-25, 70)
    bfix = [(pid(l) if l.endswith(" F") else "", S(l), FILL["extra"], V(0, 0, 330)) for l in BAF_FIX]
    bfix += [it for l in BAF_FIX for it in screws_at(strip_pts(l), 4, 25, 60, V(0, 0, 330))]

    gLF, rLF, rLR = bb("Baffle guide L F"), bb("Baffle floor rail L F"), bb("Baffle floor rail L R")
    rRF = bb("Baffle floor rail R F")
    slot_y = (gLF.YMax + bb("Baffle guide L R").YMin) / 2

    def sb1(ax):
        plan(BAF_FIX, dims=[((WALL, WALL), (WALL, slot_y), (-110, 0), f"{slot_y - WALL:g}", True),
                            ((W - WALL, WALL), (W - WALL, slot_y), (110, 0), f"{slot_y - WALL:g}", True),
                            ((WALL, rLR.YMax), (rLR.XMin, rLR.YMax), (0, 130), f"{rLR.XMin - WALL:g}"),
                            ((rLR.XMin, rLR.YMax), (rLR.XMax, rLR.YMax), (0, 60), f"{rLR.XLength:g}"),
                            ((rRF.XMin, rLR.YMax), (rRF.XMax, rLR.YMax), (0, 60), f"{rRF.XLength:g}"),
                            ((rRF.XMax, rLR.YMax), (W - WALL, rLR.YMax), (0, 130), f"{W - WALL - rRF.XMax:g}")],
             title=f"top view, mm · slot {SLOT:g} · guides 30 × 15, {gLF.ZLength:g} high")(ax)
        scene(ax, VIEW_TOP, ctx=BODY, new=bfix)
    yc = (SOLIDS["Baffle L"].Shape.BoundBox.YMin + SOLIDS["Baffle L"].Shape.BoundBox.YMax) / 2 - WALL
    page(pdf, step(), f"{pid(BAF_FIX[0])}–{pid(BAF_FIX[-1])[1:]}  ·  15 × 30", sb1,
         side=hw_list(("screw", 25, 4, "8 × 3"), ("text", f"{SLOT:g} slot"), ("text", f"↔ {yc:g}  (front wall →\nslot centre)"), ("text", "rails: 25 from\nthe side wall")),
         note="Two guides on each side wall, standing on the floor; two rails flat on the floor in line with them. Same 18 mm slot as the divider.")

    bL, dv = bb("Baffle L"), bb("Divider panel")

    def sb2(ax):
        plan(BAF_LOOSE, ctx=BAF_FIX + ["Divider panel"], dims=[((bL.XMin, bL.YMax), (bL.XMax, bL.YMax), (0, 90), f"{bL.XLength:g}"),
                                           ((bL.XMax, bL.YMax), (dv.XMin, bL.YMax), (0, 90), f"{dv.XMin - bL.XMax:g}")],
             title=f"top view, mm · baffle {bL.XLength:g} × {bL.ZLength:g} high, divider in grey")(ax)
        scene(ax, VIEW_TOP, ctx=BODY + BAF_FIX, new=[(pid(l), S(l), (1, 1, 1), V(0, 0, 400)) for l in BAF_LOOSE])
    page(pdf, step(), f"{pid(BAF_LOOSE[0])} + {pid(BAF_LOOSE[1])}", sb2, side=hw_list(("text", "↓  floor"), ("text", "no screw, no glue"),
                                                                                       ("text", f"↔ {par('BaffleGap'):g} gap")),
         note="Each baffle shields its nest from its entrance. The 180 mm gap at the divider is the way into the nest.")

    # divider guides: screwed to the front and rear inner faces, standing on the floor (lid removed)

    def guide_detail(ax):
        """Top view of one slot: wall inner face, two guides, divider, dimensions."""
        y = 255
        ax.text(8, y + 22, "▼", fontsize=8)
        ax.add_patch(Rectangle((5, y), 110, 10, fc=(0.93, 0.85, 0.70), ec=INK, lw=0.9))
        gx = 60 - SLOT / 2 * 1.2
        for x0 in (gx - 30 * 1.2, 60 + SLOT / 2 * 1.2):
            ax.add_patch(Rectangle((x0, y - 15 * 1.2), 30 * 1.2, 15 * 1.2, fc=FILL["extra"], ec=INK, lw=1.4))
        ax.add_patch(Rectangle((60 - 7.5 * 1.2, y - 40), 15 * 1.2, 40, fc="white", ec=GREY, lw=0.8, ls=(0, (3, 2))))
        ax.annotate("", xy=(60 - SLOT / 2 * 1.2, y - 27), xytext=(60 + SLOT / 2 * 1.2, y - 27),
                    arrowprops=dict(arrowstyle="<->", lw=0.7, color=INK, shrinkA=0, shrinkB=0))
        ax.text(60, y - 50, f"{SLOT:g}", ha="center", fontsize=10, weight="bold")
        ax.text(8, y - 70, f"30 × 15\n{par('DividerThk'):g} + 2 × {par('SlotPlay'):g}", fontsize=8, va="top")
        hw_list(("screw", 25, 4, "4 × 3"), ("text", "↕ 0  (floor)"), ("text", f"↔ {W / 2 - WALL:g}  (side wall → slot centre)"))(_Shift(ax, -125))

    def s12(ax):
        xc_ = (bb(GUIDE_LABELS[0]).XMax + bb(GUIDE_LABELS[1]).XMin) / 2
        plan(GUIDE_LABELS, ctx=BAF, dims=[((WALL, D - WALL), (xc_, D - WALL), (0, 80), f"{xc_ - WALL:g}"),
                                          ((xc_, D - WALL), (W - WALL, D - WALL), (0, 80), f"{W - WALL - xc_:g}"),
                                          ((WALL, WALL), (xc_, WALL), (0, -60), f"{xc_ - WALL:g}")],
             title=f"top view, mm · slot {SLOT:g} · front guides {bb(GUIDE_LABELS[0]).ZLength:.0f}, rear {bb(GUIDE_LABELS[2]).ZLength:.0f} high")(ax)
        scene(ax, VIEW_TOP, ctx=BODY + BAF,
              new=[(pid(l) if i in (0, 2) else "", S(l), FILL["extra"], V(0, 0, 380))
                   for i, l in enumerate(GUIDE_LABELS)] +
              [it for l in GUIDE_LABELS for it in screws_at(strip_pts(l), 4, 25, 60, V(0, 0, 380))])
    gids = [pid(l) for l in GUIDE_LABELS]
    page(pdf, step(), f"{gids[0]}–{gids[-1][1:]}  ·  15 × 30", s12, side=guide_detail,
         note=f"Guide on the floor, flat against the inner skin. 3 screws each. Slot centre {W / 2 - WALL:g} mm from each side wall.")

    # 13 divider slides down into the slots and stands on the floor
    def s13(ax):
        py0 = D - WALL - par("DividerGap") - par("PassOffset") - par("PassWidth")
        f = plan(["Divider panel"], ctx=BAF + GUIDE_LABELS,
                 dims=[((dv.XMax, dv.YMin), (dv.XMax, dv.YMax), (200, 0), f"{dv.YLength:g}", True),
                       ((dv.XMin, py0), (dv.XMin, py0 + par("PassWidth")), (-120, 0), f"pass {par('PassWidth'):g}", True),
                       ((dv.XMax, py0 + par("PassWidth")), (dv.XMax, dv.YMax), (90, 0), f"{dv.YMax - py0 - par('PassWidth'):g}", True)],
                 title=f"top view, mm · divider {dv.YLength:g} long, pass {par('PassWidth'):g} wide × {par('PassHeight'):g} high")
        f(ax)
        scene(ax, View(-62, 50), ctx=BODY + BAF + GUIDE_LABELS, new=[(pid("Divider panel"), S("Divider panel"), (1, 1, 1), V(0, 0, 450))])
    page(pdf, step(), pid("Divider panel"), s13, side=hw_list(("text", "↓  floor"), ("text", "no screw, no glue")),
         note=f"The divider is held only by the slots and rests on the floor. The {par('PassWidth'):g} × {par('PassHeight'):g} notch at the bottom rear is the pass between the two nests.")

    # 14 floor liners
    def s14(ax):
        scene(ax, VIEW_TOP, ctx=BODY + BAF + DIV, new=[("", l.copy(), (0.9, 0.95, 0.9), V(0, 0, 260)) for l in LINERS])
    page(pdf, step(), "PP", s14, side=hw_list(("text", f"{LINER_W:g} × {LINER_D:g}  × 2"), ("text", "nests only")))

    # 15 flaps
    def s15(ax):
        scene(ax, VIEW, ctx=BODY + LEGS + LID + SCREEN,
              new=[("X02", CLAMP_F.copy(), FILL["extra"], V(0, -150, 0))] + [("", f.copy(), (0.88, 0.95, 0.97), V(0, -110, 0)) for f in FLAPS_F] +
                  [("X03", CLAMP_S.copy(), FILL["extra"], V(-150, 0, 0))] + [("", f.copy(), (0.88, 0.95, 0.97), V(-110, 0, 0)) for f in FLAPS_S] +
              screws_at([(V(FX - 30 + BAR_L * k, -19, EZ + EH + 20), V(0, 1, 0)) for k in (1 / 6, 1 / 2, 5 / 6)], 4, 40, 80, V(0, -150, 0)) +
              screws_at([(V(-19, SY - 30 + BAR_L * k, EZ + EH + 20), V(1, 0, 0)) for k in (1 / 6, 1 / 2, 5 / 6)], 4, 40, 80, V(-150, 0, 0)))
    page(pdf, step(), "X02 + X03", s15, side=hw_list(("text", f"{FLAP_W} × {FLAP_L}  × {2 * FLAP_N}"), ("text", f"X02, X03: {BAR_L:g} × 30"), ("screw", 40, 4, 6), ("text", "↕ 10")))

    # optional printed parts: entrance canopies over the clamp bars, leg feet
    CANOPY = Part.read(os.path.join(ROOT, "designs", "printed", "entrance-canopy", "canopy.step"))
    FOOT = Part.read(os.path.join(ROOT, "designs", "printed", "leg-foot", "leg_foot.step"))

    def canopy_at(front):
        c = CANOPY.copy()
        if front:
            c.rotate(V(0, 0, 0), V(0, 0, 1), 180)
            c.translate(V(FX + EW / 2, -19, EZ + EH + 5))
        else:
            c.rotate(V(0, 0, 0), V(0, 0, 1), 90)
            c.translate(V(-19, SY + EW / 2, EZ + EH + 5))
        return c

    def feet():
        out = []
        for l in LEGS:
            b = bb(l)
            f = FOOT.copy()
            f.translate(V(b.XMin - 3.6, b.YMin - 3.6, -6))
            out.append(f)
        return out

    def sopt(ax):
        scene(ax, VIEW, ctx=BODY + LEGS + LID + SCREEN + [("", CLAMP_F.copy()), ("", CLAMP_S.copy())] + [("", f.copy()) for f in FLAPS_F + FLAPS_S],
              new=[("canopy", canopy_at(True), (0.85, 0.9, 0.95), V(0, -160, 0)), ("canopy", canopy_at(False), (0.85, 0.9, 0.95), V(-160, 0, 0))] +
                  screws_at([(V(FX + EW / 2 + dx, -23, EZ + EH + 20), V(0, 1, 0)) for dx in (-80, 0, 80)], 4, 60, 90, V(0, -160, 0)) +
                  screws_at([(V(-23, SY + EW / 2 + dx, EZ + EH + 20), V(1, 0, 0)) for dx in (-80, 0, 80)], 4, 60, 90, V(-160, 0, 0)) +
                  [("foot" if i == 0 else "", f, (0.85, 0.9, 0.95), V(0, 0, -90)) for i, f in enumerate(feet())])
    page(pdf, step(), "optional · 3D printed", sopt,
         side=hw_list(("text", "canopy × 2\nPETG / ASA"), ("text", "X02, X03 screws\nreplaced by:"), ("screw", 60, 4, 6),
                      ("text", "foot × 4\nPETG / ASA"), ("screw", 20, 3.5, 8)),
         note="Optional. The canopy goes over the clamp bar, the same 3 holes, longer screws. A foot on each leg keeps the end grain off the wet ground. Files: designs/printed/.")

    # demount for transport: lid / body / floor + legs
    def wt(labels):
        dens = {"ply": 520, "xps": 33, "batten": 450, "post": 500}
        tot = 0.0
        ids = {i for l in labels for i in ids_by_label.get(l.split(" (")[0] if "insulation (" in l else l, [])}
        for r in cut:
            if r["id"] in ids:
                m = r["material"].lower()
                k = "xps" if m.startswith("xps") else "ply" if "plywood" in m else "post" if "post" in m else "batten"
                tot += float(r["thickness_mm"]) * float(r["length_mm"]) * float(r["width_mm"]) * 1e-9 * dens[k]
        return tot

    def sdm(ax):
        sh = []
        for labels, off, tag in ((LID + SCREEN, V(0, 0, 520), f"≈ {wt(LID + SCREEN):.0f} kg"),
                                 (RING, V(0, 0, 260), f"≈ {wt(RING):.0f} kg"),
                                 (FLOOR + LEGS, V(0, 0, 0), f"≈ {wt(FLOOR + LEGS):.0f} kg")):
            for i, l in enumerate(labels):
                sh.append((tag if i == 0 else "", S(l), FILL.get(role(l), (1, 1, 1)), off))
        scene(ax, VIEW, new=sh, arrows=False)
    page(pdf, step(), "⇅", sdm, side=hw_list(("text", "1  lid: chains off,\n   slide 40 ↔, lift"), ("text", "2  divider, baffles out"),
                                               ("text", "3  16 skirt screws out,\n   lift the body"), ("text", "2 people per part")),
         note="Transport: three parts, each carried by two people. Reassemble in reverse, same screw holes.")

    # 16 done
    def s16(ax):
        scene(ax, VIEW, ctx=[], new=BODY + LEGS + LID + SCREEN + DIV + BAF, labels=False, arrows=False)
    page(pdf, step(), "✓", s16, side=hw_list(("foam",), ("text", "checks.md")))

print("manual written:", os.path.join(OUT, "assembly-manual.pdf"))
