# Standalone base (Navigator core + adapter) — v3 (current)

Low layout with **4 Kailh Choc v1 keys**: the BlackPill and the TRRS breakout lie side by
side on the floor, and the lid is the switch plate. It fits the **130 × 55 mm ZSA pocket**.
v2 (stacked boards, tact switches) is kept in [../base_v2](../base_v2/README.md); v3
reuses its ZSA core loader.

![Base sections](base_preview.png)

```sh
uv run case/base_v3/navigator_base.py        # -> stl/base_bottom.stl, base_lid.stl, base_key_plunger.stl
uv run case/base_v3/render_base_preview.py   # -> base_preview.png
```

Size: **116 × 47 mm** (43.6 mm wide behind the core), 17 mm tall behind the core. The keycaps sit at about **24.5 mm**,
4 mm below the ball's crown (28.5 mm); v2's tact buttons were at 23.6 mm.

### Why Choc and why this layout

Generic 6 × 6 tact switches are rated for 30k–1M presses. Choc v1 is rated for about 50M.
MX switches would put the keycaps above the ball. Choc is low enough to sit over the
boards if the boards aren't stacked, so v3 lays them side by side. That drops the box
from 23.6 to 17 mm, and the breakout's jack now faces the core at 6.8 mm, so the cable
stays low and short. The boards sit 1.5 mm apart with a divider rib between them, so the
box behind the core is only as wide as the two boards plus walls.

### Layout

* **Plug bay**: 13 mm between the core's flat face and the boards, with no keys above it.
* **BlackPill** along the right wall (seen with the ball nearest to you), USB-C out the
  back. BOOT0/NRST holes, LED window and the KEY plunger are in the deck behind the keys.
* **TRRS breakout** along the left wall, jack facing the core. A 1 mm divider rib
  between the two boards guides both.
* **Wiring** runs over the boards, under the keys: there are about 4 mm between the
  tallest parts and the switch housings.
* **Keys** in a 2 × 2 grid on the deck, 17 × 18 mm spacing:

| Position | Pin | Action |
| --- | --- | --- |
| front-left  | B15 | left click |
| front-right | B12 | right click |
| back-left   | B13 | middle click |
| back-right  | B14 | hold = drag-scroll |

The keymap and wiring are the same as v2: each switch connects its pin to GND, and no
firmware change is needed.

### How things are held

| Part | Held by |
| --- | --- |
| BlackPill | as v2: floor rails, the divider rib, 2 **ledges** over its back corners, USB-C in the back wall, 2 **snap tabs** over its front edge |
| TRRS breakout | 4 corner pads, the divider rib, a **back stop** (takes the plug force), 2 **snap tabs** over its front corners beside the jack |
| Keys | Choc v1 clips in the 1.2 mm plate (the lid is recessed from below around each cutout) |
| Lid | press-fit lip; the deck spans only 40 mm between the walls. If it flexes under key presses, set `deck_post_d` (a post down between the keys; it lands near the boards' edges, so check the wiring) |
| KEY plunger | guide tube under the deck |

The snap tabs are 1 mm thick: PETG is safer than PLA.

| File | Print | Notes |
| --- | --- | --- |
| `base_bottom.stl` | open side up | core pocket, plug bay, board mounts, USB-C opening, 4 recesses for Ø8 rubber feet |
| `base_lid.stl` | flat top on the bed | 4 Choc cutouts, BOOT0/NRST/LED holes, KEY guide tube |
| `base_key_plunger.stl` | flange down | 11.6 mm long |
| `base_assembly_preview.stl` | **don't print** | for viewing |

### Assembly

1. Wire as in [docs/WIRING.md](../../docs/WIRING.md). Solder wires to both switch pins:
   one to B12/B13/B14/B15, the other to GND. **Trim the pins to about 1.5 mm** after
   soldering. Untrimmed pins end 1.2 mm above the breakout's jack and 1.3 mm above the
   BlackPill's tallest part.
2. Press the BlackPill USB end first under the back ledges, then push its front down
   until the tabs click.
3. Push the breakout against its back stop and press its front down until the tabs click.
4. Plug the TRRS cable into the breakout, then into the core, and drop the core in.
5. Clip the switches into the lid from above, put the KEY plunger in its tube from
   below, and press the lid on.

### Cable

Both plugs sit in the 13 mm plug bay, so use a **short cable (10–15 cm) with an angled
(90°) plug at both ends**. The breakout's plug sits about 11 mm left of the centreline,
which keeps it beside the core's plug as long as the core's jack is near the middle of
its face. If the plugs don't fit, raise `plug_bay`: each mm makes the body 1 mm longer,
and there are 12 mm to spare in the pocket.

### Shopping list

* 4 × Kailh Choc v1 (plus spares): linear (Red), tactile (Brown) or clicky (White)
* 4 × Choc v1 1u keycaps (e.g. MBK or Chocfox). MX keycaps don't fit Choc v1 stems.
* TRRS cable, 10–15 cm, angled plugs
* PETG, Ø8 rubber feet

### Parameters (in addition to the small case's)

| Parameter | What | Default |
| --- | --- | --- |
| `core_clear`, `core_wall` | gap around the core / wall around the pocket | 0.3 / 2.0 |
| `plug_bay` | core face → front of the boards | 13 |
| `deck_top` | top of the deck (switch plate) | 17 |
| `board_front` | room in front of the boards for their snap tabs | 2 |
| `board_rib` | divider rib between the boards (sets the width behind the core) | 1.0 |
| `trrs_snap_v`, `trrs_snap_w` | breakout snap tabs: offset from its centreline, width | 6.6 / 3 |
| `choc_cut` | plate cutout (**MEASURE**: 13.8–14.0) | 13.8 |
| `choc_plate` | plate thickness the clips expect | 1.2 |
| `choc_recess` | recess under the plate around each cutout | 1.6 |
| `choc_below`, `choc_pin` | housing / pins below the plate (**MEASURE**) | 2.2 / 3.0 |
| `choc_cap`, `choc_cap_h` | keycap size and top above the plate (≈) | 16.5 × 17.5 / 7.5 |
| `keys` | pin, action, x from the core face, y from the centreline | see above |
| `deck_post_d` | post under the deck (0 = none) | 0 |

The script prints the checks: footprint against the pocket, clearances between the
switches and the boards, and overlaps between the core, body, lid, boards and keys.

**Before printing, measure:** a Choc switch (`choc_cut`, `choc_below`), the jack height
on the breakout, and the KEY/BOOT0/NRST/LED positions on the BlackPill (see the
[small case](../README.md#before-printing-measure)). The KEY plunger is 3 mm behind the
back-right keycap; if the real KEY position differs, the script warns when they clash.

## Riser with adjustable feet (for a tented keyboard)

Next to a tented ErgoDox the ball sits too low. `navigator_riser.py` makes a block that the
unchanged body drops into, standing on 4 M4 levelling feet. Turn a foot's cap to raise or
lower that corner. Setting the feet differently tilts the base. Everything stays inside the
130 × 55 mm pocket footprint.

![Riser sections](riser_preview.png)

```sh
uv run case/base_v3/navigator_riser.py         # -> stl/riser.stl, riser_cap.stl, riser_assembly_preview.stl
uv run case/base_v3/render_riser_preview.py    # -> riser_preview.png
```

With the defaults: **lift 22.5–29.9 mm**, so the ball crown is at **51.0–58.4 mm** (28.5 without
the riser) and the keycaps at 47.0–54.4 mm. One mm of difference between the front and back
feet tilts the base 0.64°; between left and right, 1.47°.

### How it works

* Each foot is an **M4 hex bolt** whose head is pressed into a printed knurled **cap**.
  The bolt screws into an **M4 heat-set insert** pushed into the riser from below.
* Above each insert a blind **tube** gives the bolt room to travel up. That travel is the
  adjustment range (7.4 mm). Because the tube must fit inside the block, the riser can't be
  thinner than about 17 mm, which sets the minimum lift.
* On top of the riser, a 3 mm **lip** (open at the USB-C end) and 4 low **pegs** hold the body.
  The pegs fit the body's rubber-foot recesses.

| File | Print | Notes |
| --- | --- | --- |
| `riser.stl` | insert holes down on the bed | 15 % infill is fine; use ≥ 3 walls so the inserts have material around them |
| `riser_cap.stl` | × 4, flat side down | hex pocket for the bolt head on top, Ø8 rubber-foot recess below |
| `riser_assembly_preview.stl` | **don't print** | caps, riser and body at mid travel |

### Assembly

1. Melt the 4 inserts into the riser from below with a soldering iron (use an insert tip if you have one).
2. Press an M4 × 16 hex bolt head-first into each cap. Use a drop of CA glue if it's loose, or
   the caps fall off when you lift the base.
3. Stick a Ø8 rubber foot under each cap and screw the feet in about halfway.
4. Drop the body into the riser and adjust each foot until the base doesn't rock.
5. If a foot creeps, add an M4 nut on the bolt as a jam nut against the riser. That needs at
   least 3.2 mm of exposed bolt, so it raises the lowest setting.

### Shopping list

* 4 × M4 heat-set inserts (common size: 8.1 mm long, Ø5.6 hole). **Measure** the ones you buy.
* 4 × M4 × 16 hex bolts (ISO 4017 / DIN 933, fully threaded)
* 4 × Ø8 rubber feet (in addition to the body's own)

### Parameters

| Parameter | What | Default |
| --- | --- | --- |
| `riser_h` | block height (body sits on top) | 17 |
| `riser_fit`, `riser_wall`, `riser_lip` | body-to-lip gap, lip wall, lip height | 0.3 / 2.0 / 3.0 |
| `lip_open` | lip left out at the USB-C end | 15 |
| `insert_d`, `insert_l` | insert hole Ø and insert length (**MEASURE**) | 5.6 / 8.1 |
| `tube_d`, `tube_top` | bolt clearance tube, material left above it | 4.6 / 1.5 |
| `min_engage` | how far the bolt must reach into the riser | 8.1 (through the insert) |
| `bolt_af`, `bolt_head_h`, `hex_fit` | hex head and pocket fit | 7.0 / 2.8 / 0.1 |
| `cap_d`, `cap_h` | cap size | 16 / 5 |
| `foot_inset` | foot centre to the riser's edge | 5 |
| `bolt_lengths` | stock lengths; the script picks the one with the most travel | 12–30 |

The script prints the bolt to buy, the lift and crown range, the tip ratio (crown height
over half the stance width; today's base is 1.15, the riser is 1.85–2.12, so push the
ball gently sideways to check it doesn't tip), and the tilt per mm.

**Too tall?** The lowest setting is fixed by `riser_h` ≈ insert + travel. If your thumb
keys are below about 50 mm, shorter inserts (`insert_l`) or a smaller travel lower it.
Otherwise move the feet onto ears outside the footprint so the bolts can pass through.
