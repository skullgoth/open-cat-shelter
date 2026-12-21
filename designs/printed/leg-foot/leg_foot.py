# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Leg foot for C1 r2 (optional, 3D printed).

A cap pushed onto the bottom of each 70 x 70 leg. The leg's end grain rests on ribs,
6 mm above the ground, with air under it, so ground water cannot wick up into the leg.
Drain slots at the bottom let any water that gets in run out. Two small screws through
the sides hold it on the leg (wood only).

Run from the repository root (FreeCAD 26.3):
    freecadcmd -c "exec(open('designs/printed/leg-foot/leg_foot.py').read())"
Writes leg_foot.stl (print file), leg_foot.step and leg_foot.FCStd next to this script.

Print 4: PETG or ASA, 0.2 mm layers, 4 walls, 40 % infill, no support, open side up
(the STL is already in that position).
"""
import os

import FreeCAD as App
import Part
import Mesh

V = App.Vector
HERE = os.path.join(os.getcwd(), "designs", "printed", "leg-foot")

# ---------------------------------------------------------------- parameters (mm)
LEG = 70.0          # leg section (C1 r2 post 70 x 70)
PLAY = 0.6          # clearance each side (posts vary: measure yours)
WALL = 3.0          # side wall
BASE = 3.0          # sole thickness
RIB_H = 3.0         # ribs the end grain rests on (air gap under the wood)
RIB_W = 4.0
DEPTH = 25.0        # how far the cap goes up the leg, above the ribs
DRAIN_W = 8.0       # drain slot width, one at each corner
SCREW_D = 3.8       # clearance hole for 3.5 mm screws, one per opposite side
CSK_D = 7.5

inner = LEG + 2 * PLAY
outer = inner + 2 * WALL
H = BASE + RIB_H + DEPTH

cup = Part.makeBox(outer, outer, H).cut(Part.makeBox(inner, inner, H, V(WALL, WALL, BASE)))
ribs = []
for k in (0.2, 0.5, 0.8):  # cross ribs
    ribs.append(Part.makeBox(inner, RIB_W, RIB_H, V(WALL, WALL + k * inner - RIB_W / 2, BASE)))
    ribs.append(Part.makeBox(RIB_W, inner, RIB_H, V(WALL + k * inner - RIB_W / 2, WALL, BASE)))
foot = cup.fuse(ribs).removeSplitter()

# drain: a slot through each side wall at sole level, and holes through the sole between the ribs
for x, y, dx, dy in ((WALL + 0.35 * inner, -1, DRAIN_W, WALL + 2), (WALL + 0.35 * inner, outer - WALL - 1, DRAIN_W, WALL + 2),
                     (-1, WALL + 0.35 * inner, WALL + 2, DRAIN_W), (outer - WALL - 1, WALL + 0.35 * inner, WALL + 2, DRAIN_W)):
    foot = foot.cut(Part.makeBox(dx, dy, RIB_H, V(x - (DRAIN_W / 2 if dx == DRAIN_W else 0), y - (DRAIN_W / 2 if dy == DRAIN_W else 0), BASE)))
for kx in (0.35, 0.65):
    for ky in (0.35, 0.65):
        foot = foot.cut(Part.makeCylinder(4, BASE + 2, V(WALL + kx * inner, WALL + ky * inner, -1)))

# two countersunk screw holes, opposite sides, mid-height of the cap
zs = BASE + RIB_H + DEPTH / 2
for x0, d in ((-1, V(1, 0, 0)), (outer + 1, V(-1, 0, 0))):
    p = V(x0, outer / 2, zs)
    foot = foot.cut(Part.makeCylinder(SCREW_D / 2, WALL + 2, p, d))
    q = V(0 if d.x > 0 else outer, outer / 2, zs)
    foot = foot.cut(Part.makeCone(CSK_D / 2, SCREW_D / 2, (CSK_D - SCREW_D) / 2, q, d))

assert foot.isValid() and len(foot.Solids) == 1

doc = App.newDocument("leg_foot")
Part.show(foot, "LegFoot")
doc.saveAs(os.path.join(HERE, "leg_foot.FCStd"))
foot.exportStep(os.path.join(HERE, "leg_foot.step"))
Mesh.Mesh(foot.tessellate(0.05)).write(os.path.join(HERE, "leg_foot.stl"))
bb = foot.BoundBox
print(f"leg foot: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, volume {foot.Volume / 1000:.0f} cm3, "
      f"leg end grain {BASE + RIB_H:.0f} mm above the ground (the shelter stands {BASE + RIB_H:.0f} mm higher)")
