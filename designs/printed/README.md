# Printed parts (optional)

Small 3D-printed accessories for C1 r2. **All optional** (MNT-03): the shelter is complete and works without them.

| Part | Qty | File to print | Source | What it does |
| --- | ---: | --- | --- | --- |
| Entrance canopy | 2 | [entrance-canopy/canopy.stl](entrance-canopy/canopy.stl) | [canopy.py](entrance-canopy/canopy.py), [.step](entrance-canopy/canopy.step) | Small roof over each entrance: keeps rain off the flaps and the threshold. 216 × 100 mm, reaches 100 mm out, 15° slope, drip lip, side cheeks. |
| Leg foot | 4 | [leg-foot/leg_foot.stl](leg-foot/leg_foot.stl) | [leg_foot.py](leg-foot/leg_foot.py), [.step](leg-foot/leg_foot.step) | Cap on the bottom of each 70 × 70 leg: the end grain rests on ribs 6 mm above the ground, drain holes and slots let water out, so it does not wick up into the leg. |

## Print

- **PETG or ASA** (outdoor, UV resistant). Not PLA: it creeps in the sun and becomes brittle.
- 0.2 mm layers, 4 walls, 30–40 % infill, no support. The STL files are already in print position.
- Canopy: 216 × 70 × 100 mm on the bed (fits a 220 mm bed), about 150 g. Leg foot: 77 × 77 × 31 mm, about 50 g each.

## Fit

- **Canopy:** it hangs on the flap clamp bar (X02 / X03). Lay its back plate on the bar's front face, holes on the bar's 3 holes, and replace the bar's 4 × 40 screws with **4 × 60**: they go through canopy, bar, PVC strips and outer skin into the head batten of the opening frame (wood only). Same part for the front and the side entrance.
- **Leg foot:** push it onto the leg end before standing the floor up (step 5). One stainless screw 3.5 × 20 through each of its two side holes into the leg. The shelter stands 6 mm higher.

## Change them

Edit the parameters at the top of the `.py` file and run it from the repository root with FreeCAD 26.3:

```sh
freecadcmd -c "exec(open('designs/printed/entrance-canopy/canopy.py').read())"
freecadcmd -c "exec(open('designs/printed/leg-foot/leg_foot.py').read())"
```

For another post size, change `LEG` in `leg_foot.py`; measure your post first and adjust `PLAY` if the fit is too tight or loose.
