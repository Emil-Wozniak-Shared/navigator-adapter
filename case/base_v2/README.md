# Standalone base (Navigator core + adapter) — v2 (superseded by [v3](../base_v3/README.md))

Assembly guide: [ASSEMBLY.md](ASSEMBLY.md).

Stacked layout: BlackPill lengthwise on the floor, TRRS breakout clipped under the lid
above it, buttons at 23.6 mm. The earlier inline design is kept in [../base_v1](../base_v1/README.md).
Shared code (`adapter_case.py`, `render_preview.py`) and the downloaded ZSA bundle
(`case/vendor/`) live one folder up.

![Base sections](base_preview.png)

```sh
uv run case/base_v2/navigator_base.py        # -> stl/base_bottom.stl, base_lid.stl, base_key_plunger.stl
uv run case/base_v2/render_base_preview.py   # -> base_preview.png
```

The first run downloads ZSA's Navigator design bundle (STL/Parasolid, from
<https://www.zsa.io/navigator>) to `case/vendor/` (git-ignored). The core pocket is
cut from the core's **real outline** with 0.3 mm clearance (`core_clear`). The script
checks that the core, body and lid don't collide.

Size: **118 mm long**; **49.5 mm** wide around the ball, **36 mm** across the cable bay
and buttons, tapering to a **25.6 mm** box at the back. Around the core the body is 10.4 mm tall; behind it everything is
23.6 mm (lid top), and the core stands 28.5 mm above the desk.

### Layout

* **BlackPill** lies **lengthwise** on the floor of the slim box, USB-C out the **back
  wall**. Its front 9 mm reach under the back of the cable bay.
* **TRRS breakout** clips into a **cradle under the lid**, right above the BlackPill:
  jack up against the lid, PCB below it. The jack faces the cable bay at 17.9 mm above
  the desk, so the cable from the core runs almost straight.
* **Buttons** are in the same lid, so they sit at 23.6 mm, about 5 mm below the core's
  crown.

### How things are held (nothing is glued or loose)

| Part | Held by |
| --- | --- |
| BlackPill | 2 floor rails underneath; USB-C in the back-wall opening; 2 **ledges** over its back corners (beside the USB-C); 2 thin **snap tabs** over its front edge; side guides. Insert USB end first, then press the front down until the tabs click. |
| TRRS breakout | **Cradle** under the lid: 2 flexing side tabs with **hooks** under the PCB edges press the jack against 2 pads under the lid. Press in jack first until it clicks. |
| Buttons | 6×6 tact switches pressed into the lid sockets |
| KEY plunger | guide tube under the lid |
| Lid | press-fit lip |

The snap tabs are 1 mm thick and bend 0.6 mm: PETG is safer than PLA. The hooks
assume `trrs_jack_h` = 5.2 mm (jack height above the breakout PCB): **measure it**.

| File | Print | Notes |
| --- | --- | --- |
| `base_bottom.stl` | open side up | core pocket, cable bay, BlackPill mount (rails, ledges, snap tabs, guides), USB-C opening, 4 recesses for Ø8 rubber feet |
| `base_lid.stl` | flat top on the bed | 4 button sockets, TRRS cradle with hooks, BOOT0/NRST/LED holes, KEY plunger guide tube |
| `base_key_plunger.stl` | flange down | 18 mm long; the small case's `key_plunger.stl` is too short here |
| `base_assembly_preview.stl` | **don't print** | for viewing |

### How the core sits

* It drops into the pocket from above, the same way it sits in ZSA's shells. Friction
  and the pocket walls (8.8 mm deep) hold it. A 1.5 mm bar on the floor in front of
  the flat face stops it sliding toward the bay.
* The core's **flat face** (where its TRRS jacks are) opens straight into the cable bay.
  The simplified ZSA model has no jack holes, so the bay is left fully open on that side.

### Buttons

The four button sockets sit in the lid **right behind the ball**, in a 2 × 2 grid
(10.5 mm apart front to back, 21 mm side to side). The 12.8 mm strip between them stays
free for the core's TRRS plug. Seen with the ball nearest to you:

| Position | Pin | Action |
| --- | --- | --- |
| front-left  | B15 | left click |
| front-right | B12 | right click |
| back-left   | B13 | middle click |
| back-right  | B14 | hold = drag-scroll |

Change positions in `base_buttons`, or actions in `keymaps/default/keymap.c`. The
onboard KEY (left click, bootmagic) is still reachable through the long plunger.

### Cable

The bay is short: **24 mm** from the core's face to the breakout's jack, 36 mm wide,
about 20 mm tall. The two plugs fit because they sit at different heights: the
breakout's jack is high (17.9 mm), the core's is low. Above the BlackPill's front there
are about 6 mm of room; in front of it the floor is clear for **~13 mm** from the core.

* Use a **short TRRS cable (10–15 cm) with an angled (90°) plug at both ends**, or one
  whose plug at the core sticks out **≤ 13 mm** from the core's face.
* Point the plug in the breakout sideways (not down), and lay the slack across the bay.
* If your plugs don't fit, raise `bay_l` (each mm makes the body 1 mm longer; the
  original 36 mm fits two long straight plugs).

### Parameters (in addition to the small case's)

| Parameter | What | Default |
| --- | --- | --- |
| `core_clear` | gap around the core (raise if it's too tight) | 0.3 |
| `core_wall` | wall around the core pocket | 2.0 |
| `bay_l` | cable bay length: core face → front of the TRRS cradle | 24 |
| `taper_l` | length of the taper from the bay to the slim box | 8 |
| `rear_h` | height behind the core (lid underside); buttons sit at `rear_h + lid_t` | 22 |
| `button_zone` | full-width part of the bay (holds the buttons) before it tapers | 22 |
| `bay_w` | outer width of the bay; the script warns if a button socket no longer fits | 36 |
| `trrs_jack_h` | jack height above the breakout PCB (**MEASURE**; the hooks depend on it) | 5.2 |
| `jack_pad_h` | pads under the lid the jack presses against | 1.5 |
| `hook`, `hook_ramp`, `hook_w` | cradle hook overlap / lead-in / tab width | 0.6 / 1.5 / 6 |
| `ledge`, `ledge_v` | back ledges: overlap onto the BlackPill, span from its centreline | 1.0 / 5.5–8 |
| `snap_v`, `snap_t`, `snap_w` | front snap tabs: offset from centreline, thickness, width | 7 / 1.0 / 5 |
| `stop_h` | height of the bar in front of the core face | 1.5 |
| `feet` | recesses for rubber feet | True |

The MEASURE values from the [small case](../README.md#before-printing-measure) (button/LED/USB/jack positions) apply here too.
