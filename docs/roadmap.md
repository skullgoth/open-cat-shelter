# Roadmap

The project is developed in revisions, with no build-ready label before verification.

## Phase 0 — Define

- [x] Name and public repository.
- [x] Choose strong reciprocity for the hardware design license.
- [x] Set English, metric-first and optional electronics/printing direction.
- [x] Select site-independent standard module; confirm site measurements and access before physical deployment.
- [x] Review numbered requirements.
- [x] Agree acceptance criteria and preferred CAD source format.

## Phase 1 — Design

- [x] Compare concept architectures and select a hinged double-roof reference.
- [x] Resolve mirrored entrance geometry, roof construction and safe maintenance mechanism: left/right-exit variants, sandwich panels (method 1), hinged lid with rain screen and stop chains.
- [x] Parametric metric CAD, dimensioned drawings, sections and exploded assembly: [designs/cad](../designs/cad/README.md) (FreeCAD, STEP, PDF, DXF), C1 r2; picture assembly manual.
- [x] Exact stock dimensions, BOM, cut lists, hardware and cut optimization: standard European stock (44 × 44 battens, 15/10 mm plywood, 40 mm XPS), cut plan on two sheets of each.
- [x] Room layout r2: a wind-sheltered nest per room behind a removable baffle, entrances and pass 180 × 200 mm, entrances flush with the floor, legs 120 mm, demountable (lid / body / floor + legs) for transport.
- [x] Review build access, clearances, tolerances, drainage, ventilation and animal safety on paper (`verify_c1.py`). To be confirmed on the prototype.

## Phase 2 — Build and verify

- [x] Build pack for the first prototype: [prototype/p1](../prototype/p1/README.md) (shopping list, cut plan, picture manual, build guide, checks).
- [ ] Construct one passive prototype with conventional methods.
- [ ] Tick the common-sense checks ([testing.md](testing.md)): insulation hidden, exits clear, nests reachable, nothing sharp, lid, comes apart, stability, dry after rain.
- [ ] Document issues and revise design.
- [ ] Validate separately any printed or heated accessories before use.
- [ ] Publish a tagged build-ready revision once the prototype passes the checks and its issues are fixed.

## Phase 3 — Community evolution

- [ ] Publish editable CAD source plus interoperable exports and printable optional parts. Started: [designs/printed](../designs/printed/README.md) (entrance canopy, leg foot).
- [ ] Add monitoring examples and anonymized prototype observations.
- [ ] Welcome regional BOMs and validated alternative materials. Framework and first list in place: [sourcing/](../sourcing/README.md) (fr-FR).
- [ ] Consider independent US customary variant, with actual stock sizes and verified fit.
