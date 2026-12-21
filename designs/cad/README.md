# C1 parametric CAD — method 1, sealed sandwich panels

Status: draft r1 for design review (gate D). Not a fabrication release.

Open [C1.FCStd](C1.FCStd) in FreeCAD 26.3 or later. Edit values in the **Parameters** spreadsheet and recompute (Ctrl+R). Every solid follows the spreadsheet.

## Construction principle (ENV-01)

Each wall, the floor and the lid are built as a sealed panel before assembly:

| Layer (outside → inside) | Default |
| --- | --- |
| Outer skin, exterior plywood | 15 mm |
| Perimeter batten frame, thickness = core | 40 × 40 mm |
| Insulation core, inside the frame | 40 mm |
| Inner skin, plywood liner | 9 mm |
| **Panel** | **64 mm** |

- Every panel edge is a batten. Every opening is framed by two studs, a sill and a head. A cut edge or an opening reveal therefore shows only solid wood.
- Corners are lapped (the rebate is formed by the panels themselves, no bevel cut): front and rear outer skins cover the side-wall edges; side cores butt against the front/rear outer skins; the floor nests between the wall inner skins. No 45° mitre on a 64 mm panel, which most DIY circular saws cannot cut in one pass.
- Joints are screwed through wood only: through the side wall end-batten zone into the end battens of the front/rear core, and through the wall bottom battens into the floor battens.
- Lid is the same sandwich, hinged at the top rear edge. The solar/rain screen sits on three spacer battens (ventilated gap).

## Files

| File | Role |
| --- | --- |
| `build_c1.py` | Generates `C1.FCStd` from the default parameters |
| `verify_c1.py` | Geometry checks, both mirror variants → `exports/verification.txt` |
| `export_c1.py` | STEP, BOM, cut list, PDF drawings, DXF panel layouts → `exports/` |
| `exports/C1.step` | Neutral 3D model, closed roof |
| `exports/C1-drawings.pdf` | General arrangement, sections, cut list, one sheet per panel |
| `exports/dxf/*.dxf` | Panel layouts at 1:1 mm (layers outer, inner, batten, insulation, ids) |
| `exports/bom.csv`, `exports/cutlist.csv`, `exports/parameters.csv` | Bill of materials, every part with its size, parameters |

Regenerate (FreeCAD 26.3, `matplotlib` and `ezdxf` in its Python):

```sh
freecadcmd -c "exec(open('designs/cad/build_c1.py').read())"
freecadcmd -c "exec(open('designs/cad/verify_c1.py').read())"
freecadcmd -c "exec(open('designs/cad/export_c1.py').read())"
```

Expressions use spreadsheet cell addresses (`Parameters.B5`), not aliases: in FreeCAD 26.3 alias references stop propagating after the file is reopened.

## Checks (verify_c1.py)

| Check | Result |
| --- | --- |
| No interpenetrating parts, left and right variants | pass |
| ENV-01: insulation touches no air anywhere (outside, inside, openings, gasket gap) | pass, min. 9 mm wood cover |
| Both openings 150 × 170 mm clear, D150 × 300 mm gauge passes (WEL-01) | pass |
| Roof sweep 0–110° without collision | pass |
| Wall U-value, information only | ≈ 0.93 W/m²K (battens are 32 % of panel area). 40 mm core kept by decision; a 60 mm core would give ≈ 0.7. |

## Not modelled yet

Hinges, stay and latch, gasket, PVC strip curtains, divider guides, vents, drip edges, leg fixings, edge radii (WEL-02, apply at fabrication). Material choices marked [guess] in `parameters.csv` and `bom.csv` need confirmation.
