# C1 parametric CAD

Open [C1.FCStd](C1.FCStd) in FreeCAD. Edit the values in the **Parameters** spreadsheet and recompute. The native document contains the solid features and expressions. [C1.FCMacro](C1.FCMacro) regenerates it and runs the geometry checks.

| Parameter | Default |
| --- | --- |
| Clear floor | 600 × 450 mm |
| Interior height, front / rear | 380 / 460 mm |
| Body footprint | 728 × 578 mm |
| Clear exterior openings | 150 × 170 mm |
| `PanelEdge` | 30 mm of solid timber around wall, floor and lid insulation |
| `EntryReveal` | At least 22 mm of solid timber between each entrance and the insulation |
| `OpenAngle` | 180° for full maintenance access, 0° for closed |
| `MirrorSide` | 0 for left-side / front-right, 1 for right-side / front-left |

The front and side openings lead into different bays. Each exterior opening has four flexible PVC strips. The removable divider spans the depth at the center, with a low passage near the front. Hide **Center wind divider** or **PVC strip curtains** in the model tree to inspect the corresponding configuration.

The outer and inner skins cover the flat faces of the insulation. Solid timber rails close the panel edges at the corners, lower edges and roof seat. The floor and lid have solid perimeter frames, and both entrances have timber lining through the insulated layer. The frame and lining can be made from separate fitted pieces. Seal exposed wood edges and joints in the prototype, then verify water shedding at the roof and openings.

The insulated roof and ventilated screen rotate together about the rear hinge axis. At 180°, the lid swings behind the body so the entire interior is accessible from above. The hinge pins represent packaging envelopes. The design has no gas strut, stay, or integrated hold-open hardware. Allow room behind the shelter for the full sweep and choose a supported place for the open lid when cleaning.

FreeCAD verified the finished solids, closure of the insulated layer and entrance lining thickness for both mirrored entrance layouts. The nominal assembly was checked for roof-to-shell and roof-to-divider intersection at 5° intervals from 0° to 180°. Hinge leaves, fasteners, latches, seals, lifting effort, stability and site clearances remain prototype work. The model establishes geometry and service access ahead of fabrication drawings.
