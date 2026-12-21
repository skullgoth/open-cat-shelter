# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Build the parametric C1 model (method 1: sealed sandwich panels).

Run:  freecadcmd -c "exec(open('designs/cad/build_c1.py').read())"
Writes designs/cad/C1.FCStd. Every solid is driven by expressions that point to the
`Parameters` spreadsheet: edit a value in FreeCAD, recompute, the model follows.

Wall / floor / lid build-up, outside to inside:
  outer skin (plywood) | perimeter batten frame, thickness = Core | insulation core | inner skin
Every edge and every opening is framed by battens, so a cut or a joint only ever
meets solid wood. Corners are lapped (rabbet formed by the panels themselves):
front and rear outer skins cover the side-wall edges, side-wall cores butt against
the front/rear outer skins, the floor nests between the wall inner skins.
"""

import os
import re

import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "designs", "cad")
OUT = os.path.join(HERE, "C1.FCStd")

# (alias, value, meaning). [guess] = assumption to confirm.
PARAMETERS = (
    ("NestWidth", "470 mm", "Room width; >= CornerOffset + EntryWidth + BaffleGap + margin so the front opening never faces the baffle gap (rev r2)"),
    ("NestDepth", "330 mm", "Nest depth per room, behind the baffle (rev r2: side opening moved to the corner, baffle moved forward)"),
    ("EntryDepth", "250 mm", "Entrance zone depth in front of the baffles; holds the side opening and clears the baffle guides (rev r2)"),
    ("BaffleThk", "15 mm", "Baffle (wind-break wall) plywood"),
    ("BaffleHeight", "250 mm", "Baffle height above the floor"),
    ("BaffleGap", "180 mm", "Passage between baffle end and divider, entrance zone to nest (= opening width)"),
    ("FrontHeight", "400 mm", "Inside height at front wall inner face (r2: +20 so the 200 mm front opening head fits under the top batten)"),
    ("RearHeight", "480 mm", "Inside height at rear wall inner face (r2)"),
    ("OuterSkin", "15 mm", "Outer plywood, exterior grade (concept)"),
    ("Core", "44 mm", "Core thickness = batten thickness; 44 mm = standard French planed batten 44x44 (rev r1.1)"),
    ("Insulation", "40 mm", "Insulation board inside the core (XPS 40 mm); a core thicker than the board leaves a closed air gap"),
    ("InnerSkin", "10 mm", "Inner plywood liner; 10 mm = standard okoume/exterior thickness in France (rev r1.1)"),
    ("Batten", "44 mm", "Batten face width; battens are Core x Batten (planed 44x44)"),
    ("GroundClearance", "200 mm", "Floor underside above ground (ENV-02)"),
    ("Leg", "70 mm", "Square leg section [guess]"),
    ("EntryWidth", "180 mm", "Clear opening width (r2, owner decision 180 x 200)"),
    ("EntryHeight", "200 mm", "Clear opening height (r2, owner decision)"),
    ("EntrySill", "88 mm", "Opening bottom above finished floor; r2 = 2 x Batten so the sill batten sits on the wall bottom batten (keeps straw in)"),
    ("CornerOffset", "88 mm", "Front opening: inside corner to opening edge; min 2 x Batten so jamb studs clear the corner battens"),
    ("FrontOverhang", "40 mm", "Lid overhang at front [guess]"),
    ("RearOverhang", "15 mm", "Lid overhang at rear [guess]"),
    ("SideOverhang", "25 mm", "Lid overhang each side [guess]"),
    ("SealGap", "3 mm", "Gasket gap between wall tops and lid [guess]"),
    ("RoofGap", "27 mm", "Ventilated gap between lid and screen = spacer thickness (planed 27x44)"),
    ("Spacer", "44 mm", "Width of screen spacer battens (planed 27x44)"),
    ("Screen", "10 mm", "Solar/rain screen sheet thickness (same sheet as inner skins)"),
    ("DividerThk", "15 mm", "Removable divider plywood (15 mm offcut)"),
    ("DividerGap", "5 mm", "Divider clearance to walls and lid [guess]"),
    ("PassWidth", "180 mm", "Divider pass-through width (= opening width)"),
    ("PassHeight", "200 mm", "Divider pass-through height (= opening height)"),
    ("PassOffset", "40 mm", "Divider rear leg: solid width kept behind the pass-through (pass is at the back, far from both openings), so the divider stands in its rear guides from the floor"),
    ("GuideW", "30 mm", "Divider guide strip width (15 mm plywood strips, two per wall, floor to top)"),
    ("GuideT", "15 mm", "Divider guide strip thickness = slot depth"),
    ("SlotPlay", "1.5 mm", "Clearance each side of the divider in its slot"),
    ("OpenAngle", "0 deg", "Roof opening angle, 0 = closed, checked to 110 deg"),
    ("MirrorSide", "0", "0 = side opening left + front opening right; 1 = mirrored"),
    # derived
    ("Wall", "=OuterSkin + Core + InnerSkin", "Panel thickness"),
    ("ClearWidth", "=2 * NestWidth + DividerThk", "Inside width: two nests + divider"),
    ("ClearDepth", "=EntryDepth + BaffleThk + NestDepth", "Inside depth: entrance zone + baffle + nest"),
    ("Width", "=ClearWidth + 2 * Wall", "Body outside width"),
    ("Depth", "=ClearDepth + 2 * Wall", "Body outside depth"),
    ("FloorTop", "=GroundClearance + Wall", "Finished floor elevation"),
    ("Slope", "=(RearHeight - FrontHeight) / ClearDepth", "Roof rise per unit depth"),
    ("Pitch", "=atan(Slope)", "Roof pitch"),
    ("TopBand", "=Batten / cos(Pitch)", "Vertical height of a sloped top batten"),
    ("RoofZ0", "=FloorTop + FrontHeight - Slope * Wall", "Lid underside plane height at y = 0 (without gasket)"),
    ("FrontTopBot", "=RoofZ0 + Slope * OuterSkin - Batten", "Underside of front wall top batten"),
    ("RearTopBot", "=RoofZ0 + Slope * (Depth - OuterSkin - Core) - Batten", "Underside of rear wall top batten"),
    ("FrontEntryX", "=Wall + CornerOffset + (1 - MirrorSide) * (ClearWidth - 2 * CornerOffset - EntryWidth)", "Front opening, clear start x"),
    ("SideCornerOffset", "=OuterSkin + 2 * Batten - Wall", "Side opening: inside front corner to opening edge; the jamb stud then butts on the corner batten (no insulation sliver)"),
    ("SideEntryY", "=Wall + SideCornerOffset", "Side opening, clear start y"),
    ("SideWallX", "=MirrorSide * (Width - Wall)", "Outside x of the wall with the side opening"),
    ("SideCoreX", "=MirrorSide * (Width - OuterSkin - Core) + (1 - MirrorSide) * OuterSkin", "Core x of the wall with the side opening"),
    ("EntryZ", "=FloorTop + EntrySill", "Opening bottom elevation"),
    ("LidY0", "=-FrontOverhang", "Lid front edge y"),
    ("LidZ0", "=RoofZ0 + Slope * LidY0 + SealGap", "Lid underside at front edge"),
    ("LidWidth", "=Width + 2 * SideOverhang", "Lid width"),
    ("LidLength", "=(Depth + FrontOverhang + RearOverhang) / cos(Pitch)", "Lid length along slope"),
    ("HingeY", "=LidY0 + LidLength * cos(Pitch) - Wall * sin(Pitch)", "Hinge axis y (lid top rear edge)"),
    ("HingeZ", "=LidZ0 + LidLength * sin(Pitch) + Wall * cos(Pitch)", "Hinge axis z"),
)

COLORS = {
    "outer": (0.80, 0.60, 0.38), "inner": (0.93, 0.84, 0.66), "batten": (0.66, 0.46, 0.27),
    "insulation": (0.62, 0.80, 0.92), "leg": (0.45, 0.32, 0.20), "screen": (0.85, 0.85, 0.82),
    "divider": (0.88, 0.76, 0.55),
}
# BOM category per role: (material, stock)
STOCK = {
    "outer": ("Plywood exterior (CTBX) 15 mm", "sheet 2500x1220x15"),
    "inner": ("Plywood exterior (CTBX) 10 mm", "sheet 2500x1220x10"),
    "batten": ("Softwood batten planed 44x44", "batten 2400 mm"),
    "insulation": ("XPS board 40 mm (in 44 mm core)", "board 1250x600x40"),
    "leg": ("Post 70x70, treated class 4", "post 2400 mm"),
    "screen": ("Plywood exterior (CTBX) 10 mm, painted light colour", "sheet 2500x1220x10"),
    "spacer": ("Softwood batten planed 27x44", "batten 2400 mm"),
    "divider": ("Plywood exterior (CTBX) 15 mm", "sheet 2500x1220x15"),
}

doc = App.newDocument("C1")
doc.Label = "OpenCatShelter C1 - sealed sandwich panels (method 1)"
sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
for c, t in zip("ABC", ("Parameter", "Value", "Meaning")):
    sheet.set(f"{c}1", t)
ALIASES = {}
for row, (name, value, note) in enumerate(PARAMETERS, 2):
    sheet.set(f"A{row}", name)
    sheet.set(f"B{row}", value)
    sheet.setAlias(f"B{row}", name)
    sheet.set(f"C{row}", note)
    ALIASES[name] = f"B{row}"
sheet.setColumnWidth("A", 150)
sheet.setColumnWidth("B", 110)
sheet.setColumnWidth("C", 520)
doc.recompute()


def ex(formula):
    formula = str(formula)
    # Cell addresses, not aliases: FreeCAD 26.3 does not propagate alias references
    # to other objects after a document is reopened (cell references work).
    return re.sub(r"\b[A-Z][A-Za-z0-9]*\b",
                  lambda m: "Parameters." + ALIASES[m[0]] if m[0] in ALIASES else m[0], formula)


def grp(name, label, parent=None):
    g = doc.addObject("App::DocumentObjectGroup", name)
    g.Label = label
    if parent is not None:
        parent.addObject(g)
    return g


ROOT = grp("C1", "C1 shelter")
BUILD = grp("Construction", "Construction (cutters, raw boxes)")


def styled(obj, role):
    if obj.ViewObject is not None and role in COLORS:
        obj.ViewObject.ShapeColor = COLORS[role]
        if role == "insulation":
            obj.ViewObject.Transparency = 0
    return obj


def bom(obj, role, panel):
    for prop, val in (("BomRole", role), ("BomMaterial", STOCK[role][0]),
                      ("BomStock", STOCK[role][1]), ("BomPanel", panel)):
        obj.addProperty("App::PropertyString", prop, "BOM")
        setattr(obj, prop, val)


def box(name, x, y, z, L, W, H, place_extra=None, hidden=False, parent=None):
    """Axis-aligned box from (x, y, z) with sizes (L, W, H), all expressions."""
    b = doc.addObject("Part::Box", name)
    b.setExpression("Length", ex(L))
    b.setExpression("Width", ex(W))
    b.setExpression("Height", ex(H))
    pl = f"placement(vector({ex(x)}; {ex(y)}; {ex(z)}); rotation(vector(1; 0; 0); 0 deg))"
    if place_extra:
        pl = f"{ex(place_extra)} * {pl}"
    b.setExpression("Placement", pl)
    if hidden:
        b.Visibility = False
        BUILD.addObject(b)
    elif parent is not None:
        parent.addObject(b)
    return b


def cut(name, base, tool, parent=None, hidden=False):
    c = doc.addObject("Part::Cut", name)
    c.Base, c.Tool = base, tool
    base.Visibility = False
    tool.Visibility = False
    if base not in BUILD.Group:
        for g in base.InList:
            if g.isDerivedFrom("App::DocumentObjectGroup"):
                g.removeObject(base)
        BUILD.addObject(base)
    if hidden:
        c.Visibility = False
        BUILD.addObject(c)
    elif parent is not None:
        parent.addObject(c)
    return c


def fuse(name, shapes):
    f = doc.addObject("Part::MultiFuse", name)
    f.Shapes = shapes
    f.Refine = False
    f.Visibility = False
    BUILD.addObject(f)
    return f


BIG = "3000 mm"
# Cutter half-spaces bounded by the sloping lid-underside plane z = RoofZ0 + Slope*y - d
def _slanted(name, d, up):
    b = doc.addObject("Part::Box", name)
    for k in ("Length", "Width", "Height"):
        b.setExpression(k, BIG)
    zoff = "0 mm" if up else f"-{BIG}"
    b.setExpression("Placement", ex(
        f"placement(vector(-1000 mm; -1000 mm; RoofZ0 - Slope * 1000 mm - ({d})); rotation(vector(1; 0; 0); Pitch))"
        f" * placement(vector(0 mm; 0 mm; {zoff}); rotation(vector(1; 0; 0); 0 deg))"))
    b.Visibility = False
    BUILD.addObject(b)
    return b


ABOVE0 = _slanted("CutAboveRoof", "0 mm", True)
ABOVE_TB = _slanted("CutAboveTopBand", "TopBand", True)
BELOW_TB = _slanted("CutBelowTopBand", "TopBand", False)
ABOVE_DIV = _slanted("CutAboveDivider", "DividerGap", True)
ABOVE_GUIDE = _slanted("CutAboveGuide", "DividerGap + 20 mm", True)

FRONT_OPEN = box("OpeningFront", "FrontEntryX", "-10 mm", "EntryZ", "EntryWidth", "Wall + 20 mm", "EntryHeight", hidden=True)
SIDE_OPEN = box("OpeningSide", "SideWallX - 10 mm", "SideEntryY", "EntryZ", "Wall + 20 mm", "EntryWidth", "EntryHeight", hidden=True)


def part(obj, role, panel, label, parent):
    obj.Label = label
    styled(obj, role)
    bom(obj, role, panel)
    if obj not in parent.Group:
        for g in obj.InList:
            if g.isDerivedFrom("App::DocumentObjectGroup"):
                g.removeObject(obj)
        parent.addObject(obj)
    obj.Visibility = True
    return obj


G = "GroundClearance"
B = "Batten"
TALL = "2000 mm"

# ---------------------------------------------------------------- front / rear walls
def end_wall(key, label, y_outer, y_core, y_inner, top_bot, opening):
    g = grp(key, label, ROOT)
    n = key
    os_ = box(f"{n}OuterRaw", "0 mm", y_outer, G, "Width", "OuterSkin", TALL, hidden=True)
    os_ = cut(f"{n}OuterTop", os_, ABOVE0, hidden=True)
    if opening:
        os_ = cut(f"{n}Outer", os_, FRONT_OPEN)
    part(os_, "outer", label, f"{label} - outer skin", g)
    is_ = box(f"{n}InnerRaw", "Wall", y_inner, "FloorTop", "ClearWidth", "InnerSkin", TALL, hidden=True)
    is_ = cut(f"{n}InnerTop", is_, ABOVE0, hidden=True)
    if opening:
        is_ = cut(f"{n}Inner", is_, FRONT_OPEN)
    part(is_, "inner", label, f"{label} - inner skin", g)
    bats = []
    b = box(f"{n}BattenBottom", "Wall", y_core, "FloorTop", "ClearWidth", "Core", B, parent=g)
    bats.append(part(b, "batten", label, f"{label} - batten bottom", g))
    raw = box(f"{n}BattenTopRaw", "Wall", y_core, top_bot, "ClearWidth", "Core", "200 mm", hidden=True)
    bats.append(part(cut(f"{n}BattenTop", raw, ABOVE0), "batten", label, f"{label} - batten top (bevelled)", g))
    h = f"{top_bot} - FloorTop - {B}"
    for side, x in (("L", "Wall"), ("R", f"Width - Wall - {B}")):
        b = box(f"{n}BattenEnd{side}", x, y_core, f"FloorTop + {B}", B, "Core", h)
        bats.append(part(b, "batten", label, f"{label} - batten end {side}", g))
    if opening:
        for side, x in (("A", f"FrontEntryX - {B}"), ("B", "FrontEntryX + EntryWidth")):
            b = box(f"{n}Stud{side}", x, y_core, f"FloorTop + {B}", B, "Core", h)
            bats.append(part(b, "batten", label, f"{label} - opening stud {side}", g))
        b = box(f"{n}Sill", "FrontEntryX", y_core, f"EntryZ - {B}", "EntryWidth", "Core", B)
        bats.append(part(b, "batten", label, f"{label} - opening sill", g))
        b = box(f"{n}Head", "FrontEntryX", y_core, "EntryZ + EntryHeight", "EntryWidth", "Core", B)
        bats.append(part(b, "batten", label, f"{label} - opening head", g))
    env = box(f"{n}CoreEnv", "Wall", y_core, "FloorTop", "ClearWidth", "Core", f"{top_bot} - FloorTop", hidden=True)
    tools = bats + ([FRONT_OPEN] if opening else [])
    ins = cut(f"{n}Insulation", env, fuse(f"{n}Frame", tools))
    part(ins, "insulation", label, f"{label} - insulation", g)


end_wall("FrontWall", "Front wall", "0 mm", "OuterSkin", "OuterSkin + Core", "FrontTopBot", True)
end_wall("RearWall", "Rear wall", "Depth - OuterSkin", "Depth - OuterSkin - Core", "Depth - Wall", "RearTopBot", False)

# ---------------------------------------------------------------- side walls
def side_wall(key, label, x_outer, x_core, x_inner, right):
    g = grp(key, label, ROOT)
    n = key
    os_ = cut(f"{n}OuterTop", box(f"{n}OuterRaw", x_outer, "OuterSkin", G, "OuterSkin", "Depth - 2 * OuterSkin", TALL, hidden=True), ABOVE0, hidden=True)
    os_ = cut(f"{n}Outer", os_, SIDE_OPEN)
    part(os_, "outer", label, f"{label} - outer skin", g)
    is_ = cut(f"{n}InnerTop", box(f"{n}InnerRaw", x_inner, "OuterSkin", "FloorTop", "InnerSkin", "Depth - 2 * OuterSkin", TALL, hidden=True), ABOVE0, hidden=True)
    is_ = cut(f"{n}Inner", is_, SIDE_OPEN)
    part(is_, "inner", label, f"{label} - inner skin", g)
    L = "Depth - 2 * OuterSkin"
    bats = []
    b = box(f"{n}BattenBottom", x_core, "OuterSkin", "FloorTop", "Core", L, B)
    bats.append(part(b, "batten", label, f"{label} - batten bottom", g))
    raw = cut(f"{n}BattenTopA", box(f"{n}BattenTopRaw", x_core, "OuterSkin", "FloorTop", "Core", L, TALL, hidden=True), ABOVE0, hidden=True)
    bats.append(part(cut(f"{n}BattenTop", raw, BELOW_TB), "batten", label, f"{label} - batten top (sloped)", g))
    for end, y in (("F", "OuterSkin"), ("R", f"Depth - OuterSkin - {B}")):
        raw = box(f"{n}BattenEnd{end}Raw", x_core, y, f"FloorTop + {B}", "Core", B, TALL, hidden=True)
        bats.append(part(cut(f"{n}BattenEnd{end}", raw, ABOVE_TB), "batten", label, f"{label} - batten end {end}", g))
    env = cut(f"{n}CoreEnvTop", box(f"{n}CoreEnvRaw", x_core, "OuterSkin", "FloorTop", "Core", L, TALL, hidden=True), ABOVE_TB, hidden=True)
    return g, bats, env


def side_entry_frame(g_left, g_right):
    """Opening framing in the core of the wall that carries the side opening."""
    bats = []
    label = "Side opening framing"
    g = grp("SideEntryFrame", "Side opening framing (moves with MirrorSide)", ROOT)
    for s, y in (("A", f"SideEntryY - {B}"), ("B", "SideEntryY + EntryWidth")):
        raw = box(f"SideStud{s}Raw", "SideCoreX", y, f"FloorTop + {B}", "Core", B, TALL, hidden=True)
        bats.append(part(cut(f"SideStud{s}", raw, ABOVE_TB), "batten", label, f"Side opening stud {s}", g))
    bats.append(part(box("SideSill", "SideCoreX", "SideEntryY", f"EntryZ - {B}", "Core", "EntryWidth", B), "batten", label, "Side opening sill", g))
    bats.append(part(box("SideHead", "SideCoreX", "SideEntryY", "EntryZ + EntryHeight", "Core", "EntryWidth", B), "batten", label, "Side opening head", g))
    return bats


gl, bl, el = side_wall("LeftWall", "Left wall", "0 mm", "OuterSkin", "OuterSkin + Core", False)
gr, br, er = side_wall("RightWall", "Right wall", "Width - OuterSkin", "Width - OuterSkin - Core", "Width - Wall", True)
sb = side_entry_frame(gl, gr)
part(cut("LeftWallInsulation", el, fuse("LeftWallFrame", bl + sb + [SIDE_OPEN])), "insulation", "Left wall", "Left wall - insulation", gl)
part(cut("RightWallInsulation", er, fuse("RightWallFrame", br + sb + [SIDE_OPEN])), "insulation", "Right wall", "Right wall - insulation", gr)

# ---------------------------------------------------------------- floor
# r2: the floor is its own sealed panel, as wide as the body inside the outer skins.
# The walls (core + inner skin) stand on it; their outer skins run down over its edge
# (skirt) and are screwed into its edge battens, so the body lifts off for transport.
g = grp("Floor", "Floor (stays on the legs when the body is lifted off)", ROOT)
lab = "Floor"
FW, FD = "Width - 2 * OuterSkin", "Depth - 2 * OuterSkin"
part(box("FloorOuter", "OuterSkin", "OuterSkin", G, FW, FD, "OuterSkin"), "outer", lab, "Floor - outer skin (underside)", g)
part(box("FloorInner", "OuterSkin", "OuterSkin", f"{G} + OuterSkin + Core", FW, FD, "InnerSkin"), "inner", lab, "Floor - inner skin", g)
zc = f"{G} + OuterSkin"
part(box("FloorBattenFront", "OuterSkin", "OuterSkin", zc, FW, B, "Core"), "batten", lab, "Floor - batten front", g)
part(box("FloorBattenRear", "OuterSkin", f"Depth - OuterSkin - {B}", zc, FW, B, "Core"), "batten", lab, "Floor - batten rear", g)
part(box("FloorBattenL", "OuterSkin", f"OuterSkin + {B}", zc, B, f"{FD} - 2 * {B}", "Core"), "batten", lab, "Floor - batten left", g)
part(box("FloorBattenR", f"Width - OuterSkin - {B}", f"OuterSkin + {B}", zc, B, f"{FD} - 2 * {B}", "Core"), "batten", lab, "Floor - batten right", g)
part(box("FloorInsulation", f"OuterSkin + {B}", f"OuterSkin + {B}", zc, f"{FW} - 2 * {B}", f"{FD} - 2 * {B}", "Core"), "insulation", lab, "Floor - insulation", g)

# ---------------------------------------------------------------- legs
g = grp("Legs", "Legs", ROOT)
for n, x, y in (("FL", "0 mm", "0 mm"), ("FR", "Width - Leg", "0 mm"), ("RL", "0 mm", "Depth - Leg"), ("RR", "Width - Leg", "Depth - Leg")):
    part(box(f"Leg{n}", x, y, "0 mm", "Leg", "Leg", G), "leg", "Legs", f"Leg {n}", g)

# ---------------------------------------------------------------- divider
# Removable divider standing on the floor between two pairs of guide strips
# (front and rear wall inner faces, floor to near the roof). The pass-through is
# an opening at the back, far from both openings; a solid rear leg stays in the rear guides.
g = grp("Divider", "Removable divider (optional) and its guides", ROOT)
raw = box("DividerRaw", "Width / 2 - DividerThk / 2", "Wall + DividerGap", "FloorTop", "DividerThk", "ClearDepth - 2 * DividerGap", TALL, hidden=True)
raw = cut("DividerTop", raw, ABOVE_DIV, hidden=True)
pas = box("DividerPass", "Width / 2 - DividerThk", "Depth - Wall - DividerGap - PassOffset - PassWidth", "FloorTop - 1 mm", "2 * DividerThk", "PassWidth", "PassHeight + 1 mm", hidden=True)
part(cut("DividerPanel", raw, pas), "divider", "Divider", "Divider panel", g)
for end, y in (("front", "Wall"), ("rear", "Depth - Wall - GuideT")):
    for side, x in (("L", "Width / 2 - DividerThk / 2 - SlotPlay - GuideW"), ("R", "Width / 2 + DividerThk / 2 + SlotPlay")):
        graw = box(f"Guide{end}{side}Raw", x, y, "FloorTop", "GuideW", "GuideT", TALL, hidden=True)
        part(cut(f"Guide{end.capitalize()}{side}", graw, ABOVE_GUIDE), "divider", "Divider", f"Divider guide {end} {side}", g)

# ---------------------------------------------------------------- baffles (r2)
# One wind-break wall per room between the entrance zone and the nest. It slides
# down between two guide strips on the side wall and two rails on the floor; the
# cat goes round its free end, beside the divider.
g = grp("Baffles", "Baffles (wind-break walls) and their guides", ROOT)
YB = "Wall + EntryDepth"
BL = "NestWidth - BaffleGap - DividerGap"
for side, x0, xw, xg in (("L", "Wall + DividerGap", "Wall", "Wall"),
                         ("R", "Width - Wall - DividerGap - (NestWidth - BaffleGap - DividerGap)", "Width - Wall - GuideT", "Width - Wall - GuideT")):
    part(box(f"Baffle{side}", x0, YB, "FloorTop", BL, "BaffleThk", "BaffleHeight"), "divider", "Baffles", f"Baffle {side}", g)
    for k, y in (("F", f"{YB} - SlotPlay - GuideW"), ("R", f"{YB} + BaffleThk + SlotPlay")):
        part(box(f"BaffleGuide{side}{k}", xg, y, "FloorTop", "GuideT", "GuideW", "BaffleHeight"), "divider", "Baffles", f"Baffle guide {side} {k}", g)
        rx = f"{x0} + 20 mm" if side == "L" else x0
        part(box(f"BaffleRail{side}{k}", rx, y, "FloorTop", f"{BL} - 20 mm", "GuideW", "GuideT"),
             "divider", "Baffles", f"Baffle floor rail {side} {k}", g)

# ---------------------------------------------------------------- lid (sandwich) + screen, hinged
HINGE = ("placement(vector(0 mm; HingeY; HingeZ); rotation(vector(1; 0; 0); -OpenAngle))"
         " * placement(vector(0 mm; -HingeY; -HingeZ); rotation(vector(1; 0; 0); 0 deg))"
         " * placement(vector(-SideOverhang; LidY0; LidZ0); rotation(vector(1; 0; 0); Pitch))")
g = grp("Roof", "Roof (lid + screen, opens about rear hinge)", ROOT)
lab = "Roof lid"
part(box("LidInner", "0 mm", "0 mm", "0 mm", "LidWidth", "LidLength", "InnerSkin", HINGE), "inner", lab, "Lid - inner skin (underside)", g)
part(box("LidOuter", "0 mm", "0 mm", "InnerSkin + Core", "LidWidth", "LidLength", "OuterSkin", HINGE), "outer", lab, "Lid - outer skin", g)
zc = "InnerSkin"
part(box("LidBattenL", "0 mm", "0 mm", zc, B, "LidLength", "Core", HINGE), "batten", lab, "Lid - batten left", g)
part(box("LidBattenR", f"LidWidth - {B}", "0 mm", zc, B, "LidLength", "Core", HINGE), "batten", lab, "Lid - batten right", g)
part(box("LidBattenF", B, "0 mm", zc, f"LidWidth - 2 * {B}", B, "Core", HINGE), "batten", lab, "Lid - batten front", g)
part(box("LidBattenRr", B, f"LidLength - {B}", zc, f"LidWidth - 2 * {B}", B, "Core", HINGE), "batten", lab, "Lid - batten rear", g)
part(box("LidInsulation", B, B, zc, f"LidWidth - 2 * {B}", f"LidLength - 2 * {B}", "Core", HINGE), "insulation", lab, "Lid - insulation", g)
lab = "Roof screen"
for n, x in (("L", "0 mm"), ("M", "LidWidth / 2 - Spacer / 2"), ("R", "LidWidth - Spacer")):
    part(box(f"ScreenSpacer{n}", x, "0 mm", "Wall", "Spacer", "LidLength", "RoofGap", HINGE), "spacer", lab, f"Screen spacer {n}", g)
part(box("ScreenSheet", "0 mm", "0 mm", "Wall + RoofGap", "LidWidth", "LidLength", "Screen", HINGE), "screen", lab, "Screen sheet", g)

for o in BUILD.Group:
    o.Visibility = False
doc.recompute()
bad = [o.Name for o in doc.Objects if hasattr(o, "Shape") and o.isDerivedFrom("Part::Feature") and (o.Shape.isNull() or not o.Shape.isValid())]
print("invalid:", bad)
doc.saveAs(OUT)
print("saved", OUT, len(doc.Objects), "objects")
