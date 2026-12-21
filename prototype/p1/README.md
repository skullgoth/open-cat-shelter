# Prototype P1 — first passive build of C1 r1

Status: build pack for the **first unoccupied test prototype** (roadmap Phase 2). Not a build-ready release. No cat uses P1 before the tests in [test-protocol.md](test-protocol.md) pass.

P1 is the C1 r1 CAD model ([designs/cad](../../designs/cad/README.md)), method 1 sealed sandwich panels, built with ordinary tools and DIY-store stock. Its purpose is to find what the CAD does not show yet: hardware, fit, rain, cleaning, condensation.

## Files

| File | Use |
| --- | --- |
| [shopping-list.md](shopping-list.md) / [.csv](shopping-list.csv) | What to buy, generic (keys, quantities, acceptable substitutes). Local products by country: [sourcing/](../../sourcing/README.md) |
| [cut-plan.pdf](cut-plan.pdf) / [.csv](cut-plan.csv) | Where every part comes from on each sheet, board and batten |
| [cut_plan.py](cut_plan.py) | Regenerates the cut plan from `designs/cad/exports/cutlist.csv` and checks it |
| [build-guide.md](build-guide.md) | Step by step build, 10 stages |
| [test-protocol.md](test-protocol.md) | Unoccupied tests T1–T10 with pass conditions |
| [test-log.csv](test-log.csv) | Blank log to fill during tests |

Part ids (P01–P64) are the CAD cut list ids, shown on the drawing sheets of [C1-drawings.pdf](../../designs/cad/exports/C1-drawings.pdf). X01–X07 are small prototype additions cut from offcuts.

## Prototype choices that differ from the CAD r1

Each one is to be confirmed by the tests, then fed back into the CAD (r2).

| # | P1 choice | CAD r1 | Why |
| --- | --- | --- | --- |
| D1 | Lid hinged on 3 stainless butt hinges at the lid's **lower** rear edge, on a 15 mm packer strip (X01) screwed to the rear wall | Hinge axis drawn at the lid's top rear edge, no hardware | Nothing fixed exists at the top rear edge to carry a hinge. The packer brings the rear wall face flush with the lid's 15 mm rear overhang. |
| D2 | Lid opens to about 110° (just past vertical) and is held by 2 stop chains outside the side walls | "Positive stay", not selected | Mechanical stop, nothing inside the cat space. |
| D3 | Front and rear wall top battens (P05, P18) are plain 40 × 40, **not bevelled**. Their top touches the roof line on one edge and sits up to 7 mm below it on the other. | Bevelled, 47 mm high | A 47 mm piece cannot come from 40 × 40 stock. The insulation stays fully closed. |
| D4 | Gasket on the outer skin top edges of the four walls, compressed by the lid | Not modelled | Outer skin edges are the only continuous ring at roof level after D3. |
| D5 | Divider 15 mm, from the 15 mm sheet offcut | 12 mm | Avoids buying a 12 mm sheet for one part. Guides set an 18 mm slot. |
| D6 | Rain screen cut from the 9 mm sheet (one 9 mm sheet total) | BOM lists a separate 9 mm sheet | Fits on the inner-skin sheet. |
| D7 | Rear wall insulation piece P11 in two halves | One piece | Saves a third XPS board. Joints inside a closed core are fine. |
| D8 | Legs fixed with 2 stainless angle brackets each, under the floor | Not modelled | Screws reach floor battens only, no screw tip inside. |

Not changed: all panel sizes, openings, positions and the insulation enclosure rule (ENV-01).
