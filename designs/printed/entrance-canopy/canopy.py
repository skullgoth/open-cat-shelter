# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Entrance rain canopy for C1 r2 (optional, 3D printed).

A small roof over an entrance. It hangs on the flap clamp bar (X02 / X03): its back plate
lies on the bar's front face and the bar's 3 screws go through both, into the head batten
of the opening frame (wood only). One part per entrance, the same part for the front and
the side entrance.

Run from the repository root (FreeCAD 26.3):
    freecadcmd -c "exec(open('designs/printed/entrance-canopy/canopy.py').read())"
Writes canopy.stl (print file), canopy.step and canopy.FCStd next to this script.

Print: PETG or ASA (outdoor, UV), 0.2 mm layers, 4 walls, 30 % infill, no support.
Lay the back plate flat on the bed (the STL is already in that position).
"""
import math
import os

import FreeCAD as App
import Part
import Mesh

V = App.Vector
HERE = os.path.join(os.getcwd(), "designs", "printed", "entrance-canopy")

# ---------------------------------------------------------------- parameters (mm)
OPENING_W = 180.0     # entrance width (C1 r2 EntryWidth)
WIDTH = 216.0         # canopy width: opening + 18 each side; fits a 220 mm print bed
PLATE_H = 70.0        # back plate height; its lower 30 mm lies on the clamp bar
PLATE_T = 4.0         # back plate thickness
BAR_H = 30.0          # clamp bar height (X02 / X03)
PROJECTION = 100.0    # how far the roof reaches out from the wall
SLOPE_DEG = 15.0      # roof slope, falling away from the wall
ROOF_T = 3.0          # roof thickness
CHEEK_T = 3.0         # side cheek thickness
DRIP = 6.0            # drip lip under the roof edge
RIB_T = 3.0           # stiffening ribs under the roof
SCREW_X = (-80.0, 0.0, 80.0)  # screw positions from the canopy centre = clamp bar screws
SCREW_D = 4.5         # clearance hole for 4 mm screws
CSK_D = 9.0           # countersink diameter

# Model axes (fitted on the front wall): x along the wall, y out of the wall (positive = outside),
# z up. Origin: canopy centre, back plate bottom edge, on the bar's front face.
drop = PROJECTION * math.tan(math.radians(SLOPE_DEG))
x0 = -WIDTH / 2


def prism_yz(pts, x, thick):
    """Extrude a polygon drawn in the y-z plane along +x."""
    w = Part.makePolygon([V(x, y, z) for y, z in pts] + [V(x, pts[0][0], pts[0][1])])
    return Part.Face(w).extrude(V(thick, 0, 0))


plate = Part.makeBox(WIDTH, PLATE_T, PLATE_H, V(x0, 0, 0))

# roof: from the plate top, sloping down and out
zt = PLATE_H
roof_pts = [(0, zt), (PROJECTION, zt - drop), (PROJECTION, zt - drop - ROOF_T), (0, zt - ROOF_T / math.cos(math.radians(SLOPE_DEG)))]
roof = prism_yz(roof_pts, x0, WIDTH)
lip = prism_yz([(PROJECTION - ROOF_T, zt - drop), (PROJECTION, zt - drop), (PROJECTION, zt - drop - DRIP - ROOF_T),
                (PROJECTION - ROOF_T, zt - drop - DRIP - ROOF_T)], x0, WIDTH)

# cheeks: triangles under the roof at each end (wind from the side)
cheek_bottom = BAR_H  # stays above the clamp bar zone, so the flaps hang free
cheek_pts = [(0, zt), (PROJECTION, zt - drop), (PROJECTION, zt - drop - DRIP - ROOF_T), (0, cheek_bottom)]
cheeks = [prism_yz(cheek_pts, x0, CHEEK_T), prism_yz(cheek_pts, -x0 - CHEEK_T, CHEEK_T)]

# ribs under the roof, between the screws
rib_pts = [(0, zt), (PROJECTION * 0.6, zt - drop * 0.6), (0, zt - PROJECTION * 0.45)]
ribs = [prism_yz(rib_pts, x - RIB_T / 2, RIB_T) for x in (-40.0, 40.0)]

body = plate.fuse([roof, lip] + cheeks + ribs).removeSplitter()

# countersunk screw holes through the plate, at the clamp bar's mid-height
zc = BAR_H / 2
for sx in SCREW_X:
    body = body.cut(Part.makeCylinder(SCREW_D / 2, PLATE_T + 2, V(sx, -1, zc), V(0, 1, 0)))
    body = body.cut(Part.makeCone(SCREW_D / 2, CSK_D / 2, (CSK_D - SCREW_D) / 2, V(sx, PLATE_T - (CSK_D - SCREW_D) / 2, zc), V(0, 1, 0)))

assert body.isValid() and len(body.Solids) == 1

doc = App.newDocument("canopy")
Part.show(body, "EntranceCanopy")
doc.saveAs(os.path.join(HERE, "canopy.FCStd"))
body.exportStep(os.path.join(HERE, "canopy.step"))

# print position: back plate on the bed (y = 0 face down -> z = 0)
pr = body.copy()
pr.rotate(V(0, 0, 0), V(1, 0, 0), 90)  # y -> z
bb = pr.BoundBox
pr.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
mesh = Mesh.Mesh(pr.tessellate(0.05))
mesh.write(os.path.join(HERE, "canopy.stl"))
bb = pr.BoundBox
print(f"canopy: {bb.XLength:.0f} x {bb.YLength:.0f} x {bb.ZLength:.0f} mm on the bed, "
      f"volume {body.Volume / 1000:.0f} cm3, about {body.Volume / 1000 * 1.27:.0f} g PETG solid (less with infill)")
