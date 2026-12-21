# Reference concept — C1

Status: selected architecture for concept exploration; not a fabrication specification. Dimensions and material stacks remain provisional until parametric CAD, assembly review and prototype tests are complete.

## Decisions

- A standard, site-independent single-cat module; mirror the side opening and its complementary front position to suit the installation.
- Passive four-season shell with an insulated monopitch roof and a separate ventilated solar/rain screen. The **entire roof assembly opens as one unit**.
- A mechanically secured hold-open mechanism for service. Maintenance must not depend only on gas springs or friction.
- No fixed budget ceiling at concept stage. Record estimated cost and alternatives so that builders can choose suitable local materials.
- No electricity or 3D printing is required to build or operate the base shelter. Heating, camera, sensors and printed accessories are optional.

A fixed double roof plus a full-width front service door was considered. It offers easier access beside a wall and independent roof weight, but introduces a large vertical weather seal, complicates the front entrance and can obstruct the approach during service. A hinged roof is preferred for unobstructed access from above, provided the rear hinge sweep and safe hold-open design are validated.

## Concept render

![C1 shelter, closed and open](../designs/renders/c1-concept.png)

AI-generated concept illustration, not CAD, not to scale and not a manufacturing guide. It communicates the intended access, roof geometry and optional camera. Opening proportions, actual hinges and stay, feet, fasteners, finishes, tray, seals, vent details, and clearances are not engineering specifications. Clear flexible PVC strips are shown at both exterior entrances. Detailed drip control is omitted.

## Configuration comparison

![Four optional configurations of C1](../designs/renders/c1-configurations.png)

| Position | Camera | Interior wind baffle |
| --- | --- | --- |
| Top left | No | No |
| Top right | Yes | No |
| Bottom left | No | Yes |
| Bottom right | Yes | Yes |

All four configurations share the same passive enclosure, roof, insulation and two escape routes. The optional camera and baffle are independent; either can be fitted or removed without changing the base structure. The removable baffle runs down the center from front to back and divides the floor into left and right sleeping areas. A low pass-through near the front end connects the two areas. The left area offers shelter from a front draft, and the right area offers shelter from a draft entering the left-side opening. Check the pass-through and both exits with bedding installed, along with camera coverage, divider attachment and cleaning access. Final geometry will be resolved in CAD.

The AI-generated images are concept illustrations; minor differences in finishes, opening proportions, and depicted roof hardware are not meaningful specifications.

## Geometry

Use the following as a starting envelope, not cut dimensions.

| Parameter | Nominal target |
| --- | ---: |
| Clear interior width | 600 mm |
| Clear interior depth | 450 mm |
| Clear interior height, front/rear | 380 / 460 mm |
| Floor underside above ground | 200 mm |
| Shell wall assembly, provisional | 15 + 44 + 10 = 69 mm (XPS 40 mm in a 44 mm batten frame) |
| Approximate body footprint | 738 × 588 mm |
| Clear passage at both entrances | 150 × 170 mm |
| Interior entrance sill, provisional | 50–80 mm |
| Ventilated secondary roof gap, provisional | 25–40 mm |
| Approximate overall height | 730–820 mm, pending roof and support geometry |

Body footprint assumes the side and front/rear wall stacks have the same thickness; the roof overhang, drip edge and hinge clearance add to the envelope. The interior height difference corresponds to a slope of about 10° along the inside depth. Final roof pitch must satisfy the selected roofing membrane and drainage details.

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

## Shell and thermal concept

From outside to inside, an initial wall stack is exterior-grade plywood, a framed rigid insulating core and a smooth sealed liner. Candidate thicknesses are 15 / 44 (XPS 40) / 10 mm, matching common European stock. Enclose insulation on every face, including opening cutouts. Avoid exposed foam, sharp edges, accessible screw tips, persistent moisture and chemical finishes not suited to the application. Actual stock, timber durability, fasteners, finishes, vapour/moisture strategy and panel joinery require review.

The floor is insulated beneath the accessible sleeping surface; a shallow removable washable liner or tray facilitates bedding replacement. In winter, use dry straw in the unheated version and leave both exits clear. In summer, reduce or remove insulating bedding, provide shade and maintain passive airflow. The design is not intended to cool below ambient temperature or provide guaranteed protection in severe heat.

### Roof

The lower roof is the insulated weather enclosure, with a continuous seal at the wall rim. The upper roof is a removable light-coloured weather/solar screen, separated by an open, ventilated gap. Air in the gap is not indoor air: do not directly vent sleeping-space moisture into a concealed, undrainable roof cavity.

The high rear edge contains hinges; the roof slopes towards the front. Overhangs and drip control must route runoff away from both entrances, and roof-edge/hinge details must not trap water against a wall or fence. A closed latch resists wind uplift. The open lid must be secured by a positive mechanical stop or equivalent safe retaining hardware. The hinge sweep needs a clear installation margin; CAD will specify it. The roof assembly should be removable or repairable with ordinary tools. Verify load, wind exposure and lifting force before selecting hinges or supports.

### Seasonal ventilation

Two openings provide passive air exchange. Evaluate small protected high-level vents with removable seasonal baffles for summer without allowing rain in or creating unpleasant direct drafts in winter. Do not make the shelter airtight or allow a shutter to block an exit. The reference location requires shade; passive ventilation is not a substitute for shade, fresh water or monitoring heat extremes.

## Optional modules

- **Heated floor:** leave space and non-destructive routing for a removable, animal-rated heating product; never make heated flooring integral to the passive structural stack. Preserve an unheated area to move away from the heater. Product instructions, installation environment, safety ratings, bedding compatibility and thermal protection determine the design. Validate on a separate unoccupied prototype.
- **Monitoring:** reserve a replaceable, accessible mounting point above the sleeping area for a small camera such as Tapo C120. Verify focus, illumination, field of view, cable routing and avoidance of IR reflections before fixing it. Optional temperature and humidity sensors. External power adapters stay in a location appropriate to the manufacturer instructions.
- **3D printing:** optional non-structural brackets, sensor clips, removable vent covers and protected cable guides. Conventional brackets, screws, or omission must remain sufficient. Use material and finish appropriate to exposure; do not rely on printed parts for load-bearing, electrical insulation, roof retention, or safe exit.

## Before fabrication

- Review the concept image and resolve the indicated differences before CAD.
- Resolve mounting details, support stability, roof swing, runoff, cross-section and cleaning procedure.
- Select editable CAD format and parametrized stock sizes; design exact panel joints and openings.
- Check every critical clearance in the left and right variants.
- Publish dimensioned drawings, BOM, cut lists, assembly order and test criteria together. Do not order or cut materials based on this concept.
