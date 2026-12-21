# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Geometry checks for C1.FCStd. Run: freecadcmd -c "exec(open('designs/cad/verify_c1.py').read())"
Exit report lists PASS/FAIL per check. Both mirror variants and roof sweep 0..110 deg are checked."""
import os, math, itertools
import FreeCAD as App, Part

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "designs", "cad")
doc = App.openDocument(os.path.join(HERE, "C1.FCStd"))
P = doc.getObject("Parameters")
results = []


def rec(name, ok, detail):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ": " + detail)


def parts():
    return [o for o in doc.Objects if hasattr(o, "BomRole")]


def v(alias):
    q = P.get(alias)
    return float(q.Value) if hasattr(q, "Value") else float(q)


def check_variant(tag):
    doc.recompute()
    ps = parts()
    body = [o for o in ps if o.BomPanel not in ("Roof lid", "Roof screen")]
    roof = [o for o in ps if o.BomPanel in ("Roof lid", "Roof screen")]
    # 1 overlaps
    worst = 0.0; pair = None
    for a, b in itertools.combinations(ps, 2):
        if not a.Shape.BoundBox.intersect(b.Shape.BoundBox):
            continue
        vol = a.Shape.common(b.Shape).Volume
        if vol > worst:
            worst, pair = vol, (a.Label, b.Label)
    rec(f"[{tag}] no interpenetrating parts", worst < 1.0, f"max common volume {worst:.2f} mm3 {pair or ''}")
    # 2 ENV-01: insulation never touches air
    solids = [o.Shape for o in ps]
    allbb = Part.makeCompound(solids).BoundBox
    big = Part.makeBox(allbb.XLength + 200, allbb.YLength + 200, allbb.ZLength + 200,
                       App.Vector(allbb.XMin - 100, allbb.YMin - 100, allbb.ZMin - 100))
    air = big.cut(solids)
    mind = 1e9; who = ""
    for o in ps:
        if o.BomRole != "insulation":
            continue
        d = o.Shape.distToShape(air)[0]
        if d < mind:
            mind, who = d, o.Label
    rec(f"[{tag}] ENV-01 insulation enclosed (min wood cover to any air)", mind > 1.0, f"{mind:.1f} mm ({who})")
    # 3 openings clear + gauge
    W, D, T = v("Width"), v("Depth"), v("Wall")
    ew, eh, ez = v("EntryWidth"), v("EntryHeight"), v("EntryZ")
    fx, sy, sx = v("FrontEntryX"), v("SideEntryY"), v("SideWallX")
    gauge_r = 75.0
    fr = Part.makeBox(ew - 0.2, T + 2, eh - 0.2, App.Vector(fx + 0.1, -1, ez + 0.1))
    sd = Part.makeBox(T + 2, ew - 0.2, eh - 0.2, App.Vector(sx - 1, sy + 0.1, ez + 0.1))
    front_len = T + v("EntryDepth") - v("GuideW") - v("SlotPlay") - 1  # up to the baffle rail: the front opening faces the baffle by design
    cf = Part.makeCylinder(gauge_r - 0.1, front_len, App.Vector(fx + ew / 2, -1, ez + gauge_r), App.Vector(0, 1, 0))
    dirx = 1 if sx < W / 2 else -1
    cs = Part.makeCylinder(gauge_r - 0.1, 300, App.Vector(sx + (T if dirx < 0 else 0) - dirx, sy + ew / 2, ez + gauge_r), App.Vector(dirx, 0, 0))
    for nm, tool in (("front opening clear 150x170 through wall", fr), ("side opening clear 150x170 through wall", sd),
                     (f"front gauge D150 passes to the baffle ({front_len:.0f} mm, WEL-01)", cf), ("side gauge D150x300 passes (WEL-01)", cs)):
        hit = [o.Label for o in body if o.Shape.common(tool).Volume > 0.5]
        rec(f"[{tag}] {nm}", not hit, ", ".join(hit) or "clear")
    # opening reveals are wood: faces of the clear opening box touch only wood (implied by ENV-01) - report reveal cover
    # 4 roof sweep
    worst = 0.0; at = None
    for ang in range(0, 111, 10):
        P.set("OpenAngle", f"{ang} deg"); doc.recompute()
        for r in roof:
            for b in body:
                if r.Shape.BoundBox.intersect(b.Shape.BoundBox):
                    vol = r.Shape.common(b.Shape).Volume
                    if vol > worst:
                        worst, at = vol, (ang, r.Label, b.Label)
    P.set("OpenAngle", "0 deg"); doc.recompute()
    rec(f"[{tag}] roof sweep 0-110 deg without collision", worst < 1.0, f"max {worst:.1f} mm3 {at or ''}")
    # r2: the front opening must not look straight into the baffle gap (wind onto the nest)
    xm = W / 2; half = v("DividerThk") / 2; gap = v("BaffleGap")
    gaps = [(xm - half - gap, xm - half), (xm + half, xm + half + gap)]
    ov = max(max(0.0, min(fx + ew, b) - max(fx, a)) for a, b in gaps)
    rec(f"[{tag}] front opening does not face the baffle gap", ov <= 0.0, f"overlap {ov:.0f} mm, stagger {min(abs(fx - b) if fx >= b else abs(a - fx - ew) for a, b in gaps):.0f} mm")
    # 5 demountable (r2): lid, body and floor + legs come apart, each still keeps its insulation enclosed
    WALLS = ("Front wall", "Rear wall", "Left wall", "Right wall", "Side opening framing")
    loose = lambda o: o.Label.startswith(("Divider panel", "Baffle L", "Baffle R"))
    groups = {"lid": [o for o in ps if o.BomPanel in ("Roof lid", "Roof screen")],
              "body": [o for o in ps if o.BomPanel in WALLS or (o.BomPanel in ("Divider", "Baffles") and "guide" in o.Label)],
              "floor + legs": [o for o in ps if o.BomPanel in ("Floor", "Legs") or "rail" in o.Label]}
    for gname, objs in groups.items():
        shapes = [o.Shape for o in objs]
        bb = Part.makeCompound(shapes).BoundBox
        air = Part.makeBox(bb.XLength + 200, bb.YLength + 200, bb.ZLength + 200,
                           App.Vector(bb.XMin - 100, bb.YMin - 100, bb.ZMin - 100)).cut(shapes)
        ds = [o.Shape.distToShape(air)[0] for o in objs if o.BomRole == "insulation"]
        rec(f"[{tag}] demounted {gname}: insulation enclosed", min(ds) > 1.0, f"min cover {min(ds):.1f} mm")
    worst = 0.0; at = None
    base = groups["floor + legs"]
    for dz in range(5, 401, 15):
        for b in groups["body"]:
            sh = b.Shape.copy(); sh.translate(App.Vector(0, 0, dz))
            for f in base:
                if sh.BoundBox.intersect(f.Shape.BoundBox):
                    vol = sh.common(f.Shape).Volume
                    if vol > worst:
                        worst, at = vol, (dz, b.Label, f.Label)
    rec(f"[{tag}] body lifts straight off the floor (divider and baffles out)", worst < 1.0, f"max {worst:.1f} mm3 {at or ''}")
    return ps


check_variant("left exit")
P.set("MirrorSide", "1")
check_variant("right exit (mirrored)")
P.set("MirrorSide", "0"); doc.recompute()

# U-value estimate (1D parallel path, walls) -- [guess] lambdas
lam = {"ply": 0.13, "pine": 0.13, "xps": 0.034}
Rs = 0.13 + 0.04
O, F, I = v("OuterSkin") / 1000, v("Core") / 1000, v("InnerSkin") / 1000
X = v("Insulation") / 1000
r_ins = Rs + (O + I) / lam["ply"] + X / lam["xps"] + (0.09 if F > X + 1e-6 else 0)  # thin closed air gap ~0.09 m2K/W
r_wood = Rs + (O + I) / lam["ply"] + F / lam["pine"]
ps = parts()
ins_area = sum(o.Shape.Volume for o in ps if o.BomRole == "insulation") / v("Core")
bat_area = sum(o.Shape.Volume for o in ps if o.BomRole == "batten") / v("Core")
fw = bat_area / (ins_area + bat_area)
U = fw / r_wood + (1 - fw) / r_ins
rec("ENV-01 wall U-value estimate (info; 40 mm XPS kept by decision 2026-12-21)", True, f"U = {U:.2f} W/m2K (wood fraction {fw*100:.0f} %, insulated path {1/r_ins:.2f}, batten path {1/r_wood:.2f})")

fails = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fails)}/{len(results)} checks passed")
with open(os.path.join(HERE, "exports", "verification.txt"), "w") as f:
    for n, ok, d in results:
        f.write(("PASS " if ok else "FAIL ") + n + ": " + d + "\n")
