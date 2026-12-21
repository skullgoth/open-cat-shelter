# Reference concept — C1

Status: selected architecture with a [parametric FreeCAD model](../designs/cad/README.md). Dimensions and material stacks remain provisional until assembly review and prototype testing.

## Decisions

- A standard, site-independent single-cat module; mirror the side opening and its complementary front position to suit the installation.
- A single-sheet plywood shell designed for a saw and drill. The sloped plywood lid and its ventilated rain screen open as one unit.
- The rear-hinged roof opens to 180° for access from above, with no integrated gas strut, stay or hold-open device.
- No fixed budget ceiling at concept stage. Record estimated cost and alternatives so that builders can choose suitable local materials.
- No electricity or 3D printing is required to build or operate the base shelter. Heating, camera, sensors and printed accessories are optional.

A fixed double roof plus a full-width front service door was considered. It offers easier access beside a wall and independent roof weight, but introduces a large vertical weather seal, complicates the front entrance and can obstruct the approach during service. A hinged roof provides access from above. The installation needs rear clearance for the full sweep and a supported place for the open lid to rest during cleaning.

## Concept render

![C1 shelter, closed and open](../designs/renders/c1-concept.png)

AI-generated concept illustration of the entrance layout, double roof and optional camera. The illustrated stay predates the current 180° hinge design. Use the linked CAD model for provisional dimensions and the current roof layout. Clear flexible PVC strips are shown at both exterior entrances.

## Configuration comparison

![Four optional configurations of C1](../designs/renders/c1-configurations.png)

| Position | Camera | Interior wind baffle |
| --- | --- | --- |
| Top left | No | No |
| Top right | Yes | No |
| Bottom left | No | Yes |
| Bottom right | Yes | Yes |

All four configurations share the same passive enclosure, roof and two escape routes. The optional camera and baffle are independent; either can be fitted or removed without changing the base structure. The divider lifts out of screwed-on guides. It divides the floor into left and right sleeping areas linked by a low passage near the front. The left area offers shelter from a front draft, and the right area offers shelter from a draft entering the left-side opening. Check the passage and both exits with bedding installed, along with camera coverage and cleaning access.

The AI-generated images are concept illustrations; minor differences in finishes, opening proportions, and depicted roof hardware are not meaningful specifications.

## Geometry

Use the following as a starting envelope, not cut dimensions.

| Parameter | Nominal target |
| --- | ---: |
| Clear interior width | 600 mm |
| Clear interior depth | 450 mm |
| Clear interior height, front/rear | 380 / 460 mm |
| Floor underside above ground | 200 mm |
| Exterior-use plywood, provisional | 18 mm |
| Body footprint | 636 × 486 mm |
| Clear passage at both entrances | 150 × 170 mm |
| Interior entrance sill, provisional | 50–80 mm |
| Ventilated secondary roof gap, provisional | 25–40 mm |
| Approximate overall height, closed | 731 mm, pending weather cover and hardware |

The roof overhang, drip edge and hinge clearance add to the body footprint. The interior height difference gives a slope of about 10° along the inside depth. Check that the selected weather cover suits that pitch.

## Layout

Left-exit variant without the removable divider, top view (not to scale). Mirror it for a right-exit module.

```text
             REAR — CLOSED
        +--------------------------+
        | optional monitoring      |
        | mount                    |
        |                          |  CLOSED
        |      sleeping area       |  SIDE
 SIDE   :                          |
 EXIT <-:                          |
        +-------------------+   +--+
                            ^   ^
                           FRONT ENTRY
```

The front entrance stays on the right, and the opening on the left side wall sits toward the front corner. The two entrances lead into opposite sides of the module when the divider is fitted. Clear flexible PVC strips hang at both exterior openings. Both exits remain usable with the strips fitted or removed, and without power. The exterior approach to both openings must remain clear even when placed next to a fence or shed. A removable, stable broad landing/step may be useful for less agile cats; it must not obstruct either escape route.

## Shell and seasonal comfort

Each wall, the floor and the lid are single pieces of exterior-use plywood. The side walls are trapezoids cut square through the sheet. The front and rear overlap the ends of the sides and screw into square corner cleats, with no routed joints or built-up panels. Cut the entrances while the panels are flat, then smooth and seal their edges and the remaining cut edges before assembly. The openings expose only the edge of the exterior-use sheet.

The raised floor takes replaceable dry straw as winter bedding. A shallow lift-out tray is optional if it clears both exits and the divider passage. The divider and PVC strips limit direct drafts. Straw protects the resting area locally. Cold-weather suitability of the single-skin shell still needs temperature and moisture measurements on the unoccupied prototype. Provide shade and maintain passive airflow in warm weather. [Alley Cat Allies bedding guidance](https://www.alleycat.org/community-cat-care/straw-not-hay-for-outdoor-cat-shelters/)

### Roof

The lower roof is a single plywood lid. A compressible gasket at the wall rim must span the variable gap over the square-cut end walls. The light-coloured upper weather screen mounts on screw-on spacers over an open, ventilated gap. Route runoff and keep that gap open to the outdoors.

The high rear edge contains hinges; the roof slopes towards the front. Overhangs and drip control must route runoff away from both entrances, and roof-edge/hinge details must not trap water against a wall or fence. A closed latch resists wind uplift. The roof folds back to 180° for maintenance. The roof assembly should be removable or repairable with ordinary tools. Verify the installed open-lid resting position, lifting effort, wind exposure and hinge loads on the prototype.

### Seasonal ventilation

Two openings provide passive air exchange. Evaluate small protected high-level vents with removable seasonal baffles for summer without allowing rain in or creating unpleasant direct drafts in winter. Do not make the shelter airtight or allow a shutter to block an exit. The reference location requires shade; passive ventilation is not a substitute for shade, fresh water or monitoring heat extremes.

## Optional modules

- **Heated floor:** leave space and non-destructive routing for a removable, animal-rated heating product; never make heated flooring integral to the passive structural stack. Preserve an unheated area to move away from the heater. Product instructions, installation environment, safety ratings, bedding compatibility and thermal protection determine the design. Validate on a separate unoccupied prototype.
- **Monitoring:** reserve a replaceable, accessible mounting point above the sleeping area for a small camera such as Tapo C120. Verify focus, illumination, field of view, cable routing and avoidance of IR reflections before fixing it. Optional temperature and humidity sensors. External power adapters stay in a location appropriate to the manufacturer instructions.
- **3D printing:** optional non-structural brackets, sensor clips, removable vent covers and protected cable guides. Conventional brackets, screws, or omission must remain sufficient. Use material and finish appropriate to exposure; do not rely on printed parts for load-bearing, electrical insulation, roof retention, or safe exit.

## Before fabrication

- Review the parametric model before releasing fabrication drawings.
- Resolve mounting details, support stability, roof swing, runoff, cross-section and cleaning procedure.
- Verify common stock sizes, fastener lengths, the lid gasket, weather screen and hardware.
- Check every critical clearance in the left and right variants.
- Publish dimensioned drawings, BOM, cut lists, assembly order and test criteria together. Do not order or cut materials based on this concept.
