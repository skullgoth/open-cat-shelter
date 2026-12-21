# Prototype P1 — first passive build of C1 r2

Status: build pack for the **first prototype** (roadmap Phase 2). Not a build-ready release. Before the first cat, tick the short [checks](checks.md).

P1 is the C1 r2 CAD model ([designs/cad](../../designs/cad/README.md)), method 1 sealed sandwich panels, built with ordinary tools and DIY-store stock. Its purpose is to find what the CAD does not show yet: hardware, fit, rain, cleaning, condensation.

## What C1 r2 is

- Module 1093 × 733 mm, about 790 mm high on 120 mm legs, about 75 kg in total.
- Two rooms. Each room has a **nest** 470 × 330 mm at the back, out of the wind, and an **entrance zone** at the front. A removable **baffle** (250 mm high) separates the two.
- Two entrances, 180 × 200 mm, **flush with the floor**: one in the front wall, one in a side wall, at the far corners. The cat goes in and turns past its baffle into its nest.
- A 180 × 200 mm **pass** at the back of the removable divider joins the two nests.
- **Comes apart for transport** into three parts, each carried by two people: lid (≈ 22 kg), body (≈ 34 kg), floor with legs (≈ 15 kg).

## Files

| File | Use |
| --- | --- |
| [shopping-list.pdf](shopping-list.pdf) / [.xlsx](shopping-list.xlsx) / [.md](shopping-list.md) | What to buy, generic (keys, quantities, acceptable substitutes). Local products by country: [sourcing/](../../sourcing/README.md) |
| [cut-plan.pdf](cut-plan.pdf) / [.xlsx](cut-plan.xlsx) | Where every part comes from on each sheet, board and batten |
| [cut_plan.py](cut_plan.py) | Regenerates the cut plan from `designs/cad/exports/cutlist.xlsx` and checks it |
| [manual/assembly-manual.pdf](manual/assembly-manual.pdf) | **Picture assembly manual**, 36 steps (each of the six panels built step by step), top views with dimensions in mm for the inside parts, almost no text (drawn from the CAD by [make_manual.py](manual/make_manual.py)) |
| [build-guide.md](build-guide.md) | Same build in words, with every measurement and check |
| [checks.md](checks.md) | Common-sense checks before the first cat |
| [designs/printed](../../designs/printed/README.md) | **Optional** 3D-printed parts: entrance canopies (rain) and leg feet (ground water) |

Part ids (P01–P75) are the CAD cut list ids, shown on the drawing sheets of [C1-drawings.pdf](../../designs/cad/exports/C1-drawings.pdf). X01–X03 are small prototype additions cut from offcuts.

## Prototype choices that differ from the CAD r2

Each one is to be confirmed in use, then fed back into the CAD.

| # | P1 choice | CAD r2 | Why |
| --- | --- | --- | --- |
| D1 | Lid on 3 stainless **lift-off hinges** (paumelles) at the lid's **lower** rear edge, on a 15 mm packer strip (X01) screwed to the rear wall. All pins point the same way, so the lid slides off them. | Hinge axis drawn at the lid's top rear edge, no hardware | Nothing fixed exists at the top rear edge to carry a hinge. The packer brings the rear wall face flush with the lid's 15 mm rear overhang. Lift-off hinges let the lid come off for transport. |
| D2 | Lid opens to about 110° (just past vertical) and is held by 2 stop chains outside the side walls, closed by quick links | "Positive stay", not selected | Mechanical stop, nothing inside the cat space. The quick links open for transport. |
| D3 | Front and rear wall top battens (P06, P17) are plain 44 × 44, **not bevelled**. Their top touches the roof line on one edge and sits up to 6 mm below it on the other. | Bevelled, 50 mm high | A 50 mm piece cannot come from 44 × 44 stock. The insulation stays fully closed. |
| D4 | Gasket on the outer skin top edges of the four walls, compressed by the lid | Not modelled | Outer skin edges are the only continuous ring at roof level after D3. |
| D5 | Legs fixed with 2 stainless angle brackets each, under the floor | Not modelled | Screws reach floor battens only, no screw tip inside. |
| D6 | Body screwed to the floor by 16 **skirt screws** 5 × 50 through the wall outer skins into the floor battens | Not modelled | Removable from outside, wood only, no screw tip inside. |

Not changed: all panel sizes, openings, positions and the insulation enclosure rule (ENV-01).

## Flush entrances

The entrances start at the floor (no step), so a cat walks straight in. Wind-driven rain can wet the floor of the entrance zone: keep straw in the nests only, behind the baffles. The flaps (stage 8) reduce it.

## Stock sizes

C1 uses what French/European DIY stores stock: planed battens 44 × 44 and 27 × 44, plywood 15 and 10 mm, XPS 40 mm, posts 70 × 70. The 40 mm XPS sits in a 44 mm frame: the 4 mm closed air gap is intended. r2 needs two sheets of each plywood and four XPS boards.
