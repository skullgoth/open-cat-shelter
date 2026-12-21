# C1 parametric CAD — method 1, sealed sandwich panels

Status: draft r2 for the first prototype (gate D). Not a fabrication release.

r2 (2026-12-21): two rooms, each with a nest 470 × 330 mm out of the wind behind a removable baffle, and an entrance zone. Entrances and the pass between nests 180 × 200 mm; entrances flush with the floor (front wall and one side wall, at the far corners); pass at the back of the divider. Module 1093 × 733 mm, legs 120 mm, about 790 mm high. Demountable for transport: lid / body (four walls) / floor with legs.

r1.1 (2026-12-21): stock sizes aligned with what DIY stores actually sell in France and most of Europe: planed battens 44 × 44 (core 44 mm, XPS 40 mm inside), inner plywood 10 mm, screen spacers 27 × 44, divider 15 mm. Geometry rules unchanged.

Open [C1.FCStd](C1.FCStd) in FreeCAD 26.3 or later. Edit values in the **Parameters** spreadsheet and recompute (Ctrl+R). Every solid follows the spreadsheet.

## Construction principle (ENV-01)

Each wall, the floor and the lid are built as a sealed panel before assembly:

| Layer (outside → inside) | Default |
| --- | --- |
| Outer skin, exterior plywood | 15 mm |
| Perimeter batten frame, thickness = core | 44 × 44 mm (planed) |
| Insulation inside the frame | XPS 40 mm (4 mm closed air gap) |
| Inner skin, plywood liner | 10 mm |
| **Panel** | **69 mm** |

- Every panel edge is a batten. Every opening is framed by two studs, a sill and a head. A cut edge or an opening reveal therefore shows only solid wood.
- Corners are lapped (the rebate is formed by the panels themselves, no bevel cut): front and rear outer skins cover the side-wall edges; side cores butt against the front/rear outer skins; the floor nests between the wall inner skins. No 45° mitre on a 69 mm panel, which most DIY circular saws cannot cut in one pass.
- Joints are screwed through wood only: through the side wall end-batten zone into the end battens of the front/rear core. The walls stand on the floor; their outer skins hang 69 mm lower as a skirt over the floor edge and are screwed into the floor battens (removable).
- An entrance starts at the floor: the wall bottom batten is cut at the opening, no sill.
- Lid is the same sandwich, hinged at the rear edge, lifts off. The solar/rain screen sits on three spacer battens (ventilated gap).

## Files

| File | Role |
| --- | --- |
| `build_c1.py` | Generates `C1.FCStd` from the default parameters |
| `verify_c1.py` | Geometry checks, both mirror variants → `exports/verification.txt` |
| `export_c1.py` | STEP, BOM, cut list, PDF drawings, DXF panel layouts → `exports/` |
| `exports/C1.step` | Neutral 3D model, closed roof |
| `exports/C1-drawings.pdf` | General arrangement, sections, cut list, one sheet per panel |
| `exports/dxf/*.dxf` | Panel layouts at 1:1 mm (layers outer, inner, batten, insulation, ids) |
| `exports/bom.xlsx`, `exports/cutlist.xlsx`, `exports/parameters.xlsx` | Bill of materials, every part with its size, parameters |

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
| ENV-01: insulation touches no air anywhere (outside, inside, openings, gasket gap) | pass, min. 10 mm wood cover |
| Both entrances 180 × 200 mm clear, D150 gauge passes (side: 300 mm; front: up to the baffle, 286 mm) (WEL-01) | pass |
| Front entrance faces the baffle, not the gap into the nest | pass |
| Lid, body and floor + legs each keep their insulation enclosed when apart; the body lifts straight off the floor | pass |
| Roof sweep 0–110° without collision | pass |
| Wall U-value, information only | ≈ 0.82 W/m²K (battens are 26 % of panel area). 40 mm XPS kept by decision. |

## Not modelled yet

Hinges, stay and latch, gasket, PVC strip curtains, skirt screws, vents, drip edges, leg fixings, edge radii (WEL-02, apply at fabrication). Material choices marked [guess] in `parameters.xlsx` and `bom.xlsx` need confirmation.
