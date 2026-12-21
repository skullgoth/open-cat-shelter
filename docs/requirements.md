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
| ENV-01 | Insulated floor, walls and roof; durable inner liner covers insulation. | Inspect assembly and cross sections; check moisture after exposure. |
| ENV-02 | Raised base with stable feet and no contact with persistent ground moisture. | Check stability and clearance on representative substrate. |
| ENV-03 | Monopitch water-shedding roof with protected ventilation, overhangs, drip control and drainage away from openings, shed and fence. | Hose/rain test while unoccupied; inspect interior and supports. |
| ENV-04 | Passive summer ventilation, shade and a ventilated secondary roof or equivalent solar protection; no requirement for powered cooling. | Compare internal temperature and humidity with ambient conditions in an unloaded prototype. |
| ENV-05 | Dry loose straw is the default winter bedding; easy removal, drying and replacement; no bedding blocking exits. | Inspect access and change bedding. |
| MNT-01 | Fully accessible interior via mechanically secured opening panel/roof, removable floor liner or equivalent, and simple access to both entrances. | Demonstrate cleaning and safe hold-open/reclosing. |
| MNT-02 | Worn flaps, seals, liners and accessories are individually replaceable. | Demonstrate removal without destroying structural parts. |
| MNT-03 | Entire base can be made with common hand/power tools and locally obtainable stock. Printing is strictly optional; every printable accessory has a non-printed alternative or can be omitted. | Review complete BOM and assembly without printed parts. |
| DOC-01 | English editable design sources, metric dimensioned drawings, stock/cut lists, assembly steps, maintenance guide and versioned BOM. Use millimetres internally, °C and SI units. | Review published files for missing dimensions and inconsistencies. |
| DOC-02 | Future US customary variant may be added but must account for actual local stock dimensions, hardware and tolerances, not round a metric cut list. | Separate BOM and fit/assembly validation when developed. |
| DOC-03 | For every shelter concept, show all four combinations of the optional camera (present or absent) and removable internal wind baffle (present or absent). Show the base layout and clearly label concept images vs CAD renders. | Inspect the four views for consistent geometry, clear exits and correct option combinations. |

## Acceptance criteria — draft r0

Gate: **D** = design review (CAD/docs), **P** = unoccupied prototype test. No live animal is a test instrument. This is a shelter for community cats, not a house: criteria are practical checks, not building-code thresholds.

| ID | Gate | Pass criteria |
| --- | --- | --- |
| WEL-01 | D, P | Both openings keep about 150 × 170 mm clear passage, in both mirror variants, with PVC strips, divider and straw fitted. Nothing on either opening can latch or lock. No dead-end vestibule. |
| WEL-02 | P | Hand check: no sharp edges, screw tips, exposed insulation or cables reachable by the cat. |
| WEL-03 | P | With accessories removed or unplugged, the shelter works as before. |
| WEL-04 | D, P | Divider lifts in and out by hand. Pass-through near the front is open. Each half reaches its own exit. |
| ENV-01 | D, P | Floor, walls and lower roof insulated. **Insulation is never exposed, inside or outside**: every face, edge, joint and opening of the 3-layer sandwich is closed by solid material through the panel joinery, not by tape or sealant alone. After rain exposure the insulation is dry. |
| ENV-02 | P | Floor about 200 mm off the ground. Does not tip when pushed by hand, roof open or closed. Feet don't sit in standing water. |
| ENV-03 | P | Hose test: no water reaches the bedding. Runoff falls away from both openings and the fence/shed. |
| ENV-04 | P | In shade during warm weather, inside is not noticeably hotter than outside, and no persistent condensation. Log temperature/RH if a sensor is available. |
| ENV-05 | P | Straw can be changed easily by one person. Straw stays clear of both openings. |
| MNT-01 | D, P | Roof opens wide enough to clean and stays open on a mechanical stop, not friction alone. Floor liner lifts out. Latch holds the roof closed in wind. |
| MNT-02 | P | Flaps, seals, liner, divider and solar screen can be replaced with basic tools without breaking anything. |
| MNT-03 | D | Buildable from DIY-store stock with common hand/power tools, no printed parts. |
| DOC-01 | D | Repo has editable source, STEP, dimensioned drawings in mm, cut list, BOM, assembly and maintenance notes. |
| DOC-02 | D | Out of scope for r0. Criterion when started: separate BOM from US actual stock sizes plus a fit check, no converted metric list. |
| DOC-03 | D | Four configuration views (camera ±, baffle ±) rendered from the same CAD model, labeled "CAD render" vs "concept image", base layout shown, both exits visible. |


Optional modules (HEAT, MON, PRINT) follow [testing.md](testing.md); numeric thresholds are deferred until a product is chosen.

## CAD source format

**FreeCAD native `.FCStd`, parametric via a Spreadsheet of named parameters, current stable FreeCAD 26.3 (Dec 2026); record the exact version in the repo.**

Publish alongside each revision: STEP (`.step`) for interoperability, PDF + DXF drawings (TechDraw), Excel (.xlsx) cut list/BOM.

Why:
- Open source, free, cross-platform: matches CERN-OHL-S "preferred form for modification".
- Parametric: mirror variant, panel thickness, insulation thickness driven from one sheet.
- Produces dimensioned 2D drawings natively (DOC-01), which OpenSCAD/CadQuery do not.

Rejected:
- Onshape/Fusion: proprietary, account-bound source.
- OpenSCAD / CadQuery / build123d: diff-friendly text, but no proper drawings, and higher barrier for woodworker contributors. Could be reconsidered if Git diffing matters more than drawings.

Mitigations for FreeCAD's binary format: one file per assembly level, parameters also exported as an Excel table (.xlsx), readable without FreeCAD, STEP committed for each revision.

## Provisional dimensions (not released for fabrication)

| Parameter | Target |
| --- | ---: |
| Clear internal width | 600 mm |
| Clear internal depth | 450 mm |
| Clear internal height, low/high | 380 / 460 mm |
| Insulation, initial design assumption | 40 mm |
| Ground clearance, initial target | 200 mm |
| Nominal opening, clear passage | 150 × 170 mm |
| Approximate body footprint, excluding roof overhangs | 730 × 580 mm |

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
- Final wall/floor/roof stack, roof geometry, thermal bridging and moisture management.
- Safe holding mechanism and weather seal for the maintenance opening.
- Clear opening sizes, mirror layout, optional baffle and seasonal vent details.
- Material availability and verified retail stock.
- Heating module choice and manufacturer-specific requirements; acceptance thresholds for thermal monitoring.
