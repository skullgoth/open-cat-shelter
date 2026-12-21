# Design requirements — concept revision 0

Status: proposed design targets, not a fabrication specification. Requirements are numbered so that design decisions and verification results can be traced.

## Scope

Build a compact, independent shelter for a visiting adult community cat in a temperate climate with occasional frost, persistent rain and heat waves. The reference installation is beside a garden shed and fence in the Paris region (France), not a restriction on future climates. A dry, quiet, shaded location and two accessible escape routes are prerequisites.

## Mandatory requirements

| ID | Requirement | Verification intent |
| --- | --- | --- |
| WEL-01 | Two independent, permanently usable openings on front and free side. No locks, check valves, narrow dead-end vestibules or other trapping mechanisms. Mirror layout for left/right siting. | Inspect both paths, including with flaps and bedding in place. |
| WEL-02 | Rounded, smooth surfaces; no exposed sharp fasteners, insulation, accessible electrical cables or entanglement hazards. | Visual and tactile inspection before animal access. |
| WEL-03 | No dependency on electricity or electronics for safe exit, weather protection, or normal use. | Disconnect all accessories and verify normal passive functions. |
| WEL-04 | Compact sleeping space for an adult cat, out of direct drafts, with an optional full-depth removable center divider and a low pass-through near the front. Both exits remain independently usable. | Verify the pass-through and both exit routes with PVC strips and bedding fitted. |
| ENV-01 | Use single-sheet exterior-use plywood panels for the walls, floor and lid. Keep the entrance cutouts and panel joints free of exposed insulation. Smooth and seal cut wood edges before assembly. | Build with a saw and drill, inspect corners and openings, and inspect cut edges and bedding after the rain test. |
| ENV-02 | Raised base with stable feet and no contact with persistent ground moisture. | Check stability and clearance on representative substrate. |
| ENV-03 | Monopitch water-shedding roof with protected ventilation, overhangs, drip control and drainage away from openings, shed and fence. | Hose/rain test while unoccupied; inspect interior and supports. |
| ENV-04 | Passive summer ventilation, shade and a ventilated secondary roof or equivalent solar protection; no requirement for powered cooling. | Compare internal temperature and humidity with ambient conditions in an unloaded prototype. |
| ENV-05 | Dry loose straw is the default winter bedding. Keep both exits and the divider passage clear. Assess cold-weather suitability of the shell and bedding together. | Change the bedding during the cleaning trial and log temperature and moisture in an unoccupied cold-weather prototype. |
| MNT-01 | The rear-hinged roof opens to 180° without a built-in hold-open device. The open roof clears the top for access to the floor liner and both entrances. | Measure lifting effort and reach, check the installed sweep and lid resting position, and demonstrate cleaning and reclosing. |
| MNT-02 | Worn flaps, seals, liners and accessories are individually replaceable. | Demonstrate removal without destroying structural parts. |
| MNT-03 | Entire base can be made with common hand/power tools and locally obtainable stock. Printing is strictly optional; every printable accessory has a non-printed alternative or can be omitted. | Review complete BOM and assembly without printed parts. |
| DOC-01 | English editable design sources, metric dimensioned drawings, stock/cut lists, assembly steps, maintenance guide and versioned BOM. Use millimetres internally, °C and SI units. | Review published files for missing dimensions and inconsistencies. |
| DOC-02 | Future US customary variant may be added but must account for actual local stock dimensions, hardware and tolerances, not round a metric cut list. | Separate BOM and fit/assembly validation when developed. |
| DOC-03 | For every shelter concept, show all four combinations of the optional camera (present or absent) and removable internal wind baffle (present or absent). Show the base layout and clearly label concept images vs CAD renders. | Inspect the four views for consistent geometry, clear exits and correct option combinations. |

## Provisional dimensions (not released for fabrication)

| Parameter | Target |
| --- | ---: |
| Clear internal width | 600 mm |
| Clear internal depth | 450 mm |
| Clear internal height, low/high | 380 / 460 mm |
| Exterior-use plywood, initial design assumption | 18 mm |
| Ground clearance, initial target | 200 mm |
| Nominal opening, clear passage | 150 × 170 mm |
| Body footprint, excluding roof overhangs | 636 × 486 mm |

These are starting points for the compact single-module concept, not established feline welfare standards. Actual clear passage depends on liners, flaps, thresholds, body size and site. External dimensions, roof thickness, pitch, final clearances, stock thicknesses and fastener lengths must be resolved together in CAD. Do not buy or cut from this table.

## Optional modules

### Heated floor (HEAT)

A passive shelter is the default and remains usable without the heating module. Evaluate a commercially manufactured heating product explicitly rated for the intended animal/outdoor installation. The chosen design must address water ingress, accessible temperatures, independent thermal protection, cable shielding, manufacturer-approved placement and the cat's ability to move away from the warmed region. Do not construct DIY mains heating, bury a heating pad in insulation, stack bedding over it without manufacturer approval, or use unverified heater assemblies.

No heater rating, thermostat setpoint, bedding configuration or wiring method has been approved. Prototype testing without animals and review of manufacturer instructions are required before animal access.

### Monitoring (MON)

Candidate: Tapo C120, infrared mode without visible light, indicators or sound disturbing the animals. Verify focus at actual distance, condensation, Wi-Fi coverage, mount retention and power constraints. Protect low-voltage cable routes and keep adapters in an appropriate dry location. Camera and sensor placement must not reduce either exit or required maintenance access. Optional local processing and integration with Home Assistant/Frigate. Avoid filming neighbouring property or people.

### Optional fabrication (PRINT)

Candidate accessories: camera bracket, removable ventilation grille, cable guide, sensor holder and trim. Validate dimensions, material UV/temperature suitability, cleaning resistance, animal-safe finish and retention. Printed components must not be required for structural, electrical, or exit safety. Provide conventional fastener/bracket alternatives.

## Open design questions

- Exact available installation area, access side, wind and drainage orientation.
- Exterior-use sheet stock, edge sealing, roof weather cover and moisture management.
- Hinge selection, rear sweep clearance, open-lid resting position and weather seal.
- Clear opening sizes, mirror layout, optional baffle and seasonal vent details.
- Material availability and verified retail stock for the parametric FreeCAD model.
- Heating module choice and manufacturer-specific requirements; acceptance thresholds for thermal monitoring.
