# C1 parametric CAD

Open [C1.FCStd](C1.FCStd) in FreeCAD. Edit the values in the **Parameters** spreadsheet and recompute. The native document contains the solid features and expressions. [C1.FCMacro](C1.FCMacro) regenerates it and runs the geometry checks.

| Parameter | Default |
| --- | --- |
| Clear floor | 600 × 450 mm |
| Interior height, front / rear | 380 / 460 mm |
| Body footprint | 636 × 486 mm |
| Clear exterior openings | 150 × 170 mm |
| `Panel` | 18 mm exterior-use plywood for the body, lid and divider |
| `OpenAngle` | 180° for full maintenance access, 0° for closed |
| `MirrorSide` | 0 for left-side / front-right, 1 for right-side / front-left |

The front and side openings lead into different bays. Each exterior opening has four flexible PVC strips. The divider spans nearly the full depth at the center, with small fitting gaps at its ends and a low passage near the front. It lifts out of four screw-on guides. Hide **Center wind divider** or **PVC strip curtains** in the model tree to inspect the corresponding configuration.

## Prototype assembly

The shell uses one thickness of exterior-use plywood, square wood stock and ordinary fasteners. The parts fit on one 2440 × 1220 mm sheet at the default dimensions. The table gives rounded-up blank sizes for checking the stock layout. Work from the model for the finished profiles.

| Sheet row | Parts and approximate blanks in mm |
| --- | --- |
| First | Lid 686 × 547, floor 636 × 486, two sides 450 × 460 each |
| Second | Front 636 × 377, rear 636 × 460, divider 446 × 456 |

1. Cut the blanks with a straightedge and saw. Mark the sloping top on both side panels and on the divider. Cut square through the sheet thickness.
2. Drill starter holes and use a jigsaw for both entrances and the divider passage while the parts are flat. Smooth the openings and seal all cut wood edges before assembly. Each opening cuts through just one piece of plywood.
3. Use four square corner cleats to join the walls with pilot holes and screws. Fit the floor and legs, then fit the divider between four screwed-on guides. Use screws sized to finish inside the cleats.
4. Fit the plywood lid and the external rain screen on four spacers. The gasket, hinges and closed latch need to be selected and tested on the prototype. Size the gasket for the varying rim gap caused by the square-cut end walls.

The lid and screen rotate together about the rear hinge axis. At 180°, they swing behind the body and leave the top open for cleaning. The model shows hinge pin envelopes. Plan an open-lid resting position and rear sweep clearance at the site.

Dry straw is replaceable bedding inside the finished shell. Cold-weather suitability, rain resistance, lift effort and actual hardware remain prototype checks. FreeCAD verified both entrance layouts, the divider passage and roof clearance at 5° intervals from 0° to 180°.
