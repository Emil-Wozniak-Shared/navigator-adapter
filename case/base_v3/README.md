# Standalone base (Navigator core + adapter) — v3 (current)

Low layout with **4 Kailh Choc v1 keys**: the BlackPill and the TRRS breakout lie side by
side on the floor, and the lid is the switch plate. It fits the **130 × 55 mm ZSA pocket**.
v2 (stacked boards, tact switches) is kept in [../base_v2](../base_v2/README.md); v3
reuses its ZSA core loader.

![Base sections](base_preview.png)

```sh
uv run case/base_v3/navigator_base.py        # -> stl/base_bottom.stl, base_lid.stl
uv run case/base_v3/render_base_preview.py   # -> base_preview.png
```

Size: **116 × 47 mm** (43.8 mm wide behind the core), 17 mm tall behind the core. The keycaps sit at about **24.5 mm**,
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
  back. The BOOT0/NRST paper-clip holes are in the deck behind the keys. The onboard KEY
  and the LEDs end up under the front-right key, so v3 has no KEY plunger or LED window:
  re-flash with BOOT0 + NRST.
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
| TRRS breakout | 2 **pegs** through its mounting holes (on pads), 2 narrow strips under its back corners (outside the pad row), the divider rib, a **back stop**. Heat-stake the peg tips if it lifts. |
| Keys | Choc v1 clips in the 1.2 mm plate (the lid is recessed from below around each cutout) |
| Lid | press-fit lip; the deck spans only 40 mm between the walls. If it flexes under key presses, set `deck_post_d` (a post down between the keys; it lands near the boards' edges, so check the wiring) |

The snap tabs are 1 mm thick: PETG is safer than PLA.

| File | Print | Notes |
| --- | --- | --- |
| `base_bottom.stl` | open side up | core pocket, plug bay, board mounts, USB-C opening, 4 recesses for Ø8 rubber feet |
| `base_lid.stl` | flat top on the bed | 4 Choc cutouts, BOOT0/NRST holes |
| `base_assembly_preview.stl` | **don't print** | for viewing |

### Assembly

1. Wire as in [docs/WIRING.md](../../docs/WIRING.md). Solder wires to both switch pins:
   one to B12/B13/B14/B15, the other to GND. **Trim the pins to about 1.5 mm** after
   soldering. Untrimmed pins end 0.9 mm above the breakout's jack.
2. Press the BlackPill USB end first under the back ledges, then push its front down
   until the tabs click.
3. Lower the breakout onto its two pegs (through the mounting holes), against the back stop.
4. Plug the TRRS cable into the breakout, then into the core, and drop the core in.
5. Clip the switches into the lid from above and press the lid on.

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
| `trrs_l`, `trrs_w`, `trrs_overhang` | breakout PCB (along the jack, across), jack collar past its edge | 17.3 / 17.8 / 2.1 |
| `trrs_mh`, `trrs_mh_d`, `trrs_peg_d` | mounting holes (from the front edge, ± from the centreline), hole Ø (**MEASURE**), peg Ø | 2.3, 6.35 / 2.5 / 2.1 |
| `trrs_standoff` | breakout height above the floor (room for solder tails) | 1.5 |
| `key_access` | KEY plunger + LED window (only if KEY isn't under a key) | False |
| `plug_head` | angled plug head size used in the clearance check (≈) | 11 × 10 |
| `choc_cut` | plate cutout (Kailh drawing: 13.8; raise to 14.0 if the print is tight) | 13.8 |
| `choc_plate` | plate thickness the clips expect | 1.2 |
| `choc_recess` | recess under the plate around each cutout | 1.6 |
| `choc_below`, `choc_pin` | housing / pins below the plate (Kailh drawing) | 2.2 / 3.0 |
| `choc_cap`, `choc_cap_h` | keycap size and top above the plate (≈) | 16.5 × 17.5 / 7.5 |
| `keys` | pin, action, x from the core face, y from the centreline | see above |
| `deck_post_d` | post under the deck (0 = none) | 0 |

The script prints the checks: footprint against the pocket, clearances between the
switches and the boards, and overlaps between the core, body, lid, boards and keys.

### Measured sizes and sources (2026-11-29)

| Part | Values used | Source |
| --- | --- | --- |
| BlackPill v3.1 | PCB 52.81 × 20.78 × 1.49; USB-C top 3.25 above the PCB; buttons 2.51; BOOT0/NRST at 15.2 mm from the USB edge, ±2.35 from the centreline; KEY at 41.0 / −1.9; two 0.55 mm parts underneath, between the rails | WeAct's `MiniF4x1Cx_V31_3D.step` (WeActStudio.MiniSTM32F4x1 on GitHub) |
| Adafruit 5764 | PCB 0.70 × 0.68 in (17.8 × 17.3); jack centred, collar 2.1 past the front edge; mounting holes 0.09 in from the front edge, ±6.35; pad row along the back edge; 6.5 mm overall height | Adafruit fab print and product page |
| Kailh Choc v1 | cutout 13.8; top housing 15.0; clip gap 1.3; 2.2 below the plate; pins 3.0; travel 3.0; 50M cycles | Kailh drawing CPG135001D02-1 |
| Choc keycaps (MBK) | 17.5 × 16.5, about 4 mm tall | retailer listings |
| Angled TRRS plug | head about 11 × 10 mm (assumed for the check) | no drawing; measure your cable |

The script checks the footprint against the pocket, overlaps between the core, body, lid,
boards, keys and both plug heads, the clearances under the switches, and that the
BOOT0/NRST holes aren't under a keycap. All pass.

**Still to measure:** the breakout's mounting hole diameter (`trrs_mh_d`), your TRRS
cable's angled plug heads, and where the core's jacks sit on its flat face. Use the
core jack on the **BlackPill side** (your right) so the two plugs sit apart.
