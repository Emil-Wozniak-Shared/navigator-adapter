# Adapter case

There are two variants:

* **Standalone base** (`navigator_base.py`): one body that holds the **Navigator core**,
  a cable bay and the electronics. This makes a complete desk trackball. See below.
* **Small case** (`adapter_case.py`): just the adapter box. The Navigator plugs in by cable.

Parametric, 3D-printable case for the BlackPill + TRRS breakout. The source is
`adapter_case.py` (Python + [manifold3d](https://github.com/elalish/manifold)); `uv`
fetches the dependencies, so nothing needs installing.

```sh
make case                          # = uv run case/adapter_case.py && uv run case/render_preview.py
uv run case/adapter_case.py --list # all parameters + derived sizes
```

![Case sections](../docs/case_preview.png)

Outer size: **83.7 × 24.5 × 12.0 mm** (tray 10.4 mm + lid 1.6 mm).

## Parts (`stl/`)

| File | Print | Notes |
| --- | --- | --- |
| `case_bottom.stl` | open side up | USB-C opening at one end, Ø6.6 jack hole at the other |
| `case_lid.stl` | already flipped: flat top on the bed | press-fit lip; holes for LED, BOOT0, NRST, KEY plunger, 3 button stems |
| `key_plunger.stl` | flange down | drop it into the KEY hole from inside before closing |
| `assembly_preview.stl` | **don't print** | tray + lid together, for viewing |

PLA or PETG, 0.2 mm layers, 3 walls, no supports.

## Before printing: MEASURE

Some positions aren't in any spec sheet. Check them with calipers, edit `P` in
`adapter_case.py`, and regenerate. Printing the lid alone first is a cheap test fit.

| Parameter | What | Default |
| --- | --- | --- |
| `boot0_xy`, `nrst_xy`, `key_xy`, `led_xy` | Button and LED centres on the BlackPill: x from the USB-C PCB edge, y from the PCB centreline | placeholders |
| `usb_z` | USB-C receptacle centre above the PCB top | 1.65 |
| `trrs_l` / `trrs_w` | Which breakout side faces the jack opening (the board is 19.0 × 17.6) | 19.0 / 17.6 |
| `trrs_jack_z`, `trrs_jack_y` | Jack hole centre above the breakout PCB, and its sideways offset | 2.6 / 0 |
| `trrs_hole_d` | Must clear the plug collar of your TRRS cable | 6.6 |
| `lid_fit` | Lid lip clearance. Raise it if the lid is too tight. | 0.15 |

Set `ext_buttons=False` if you don't want the three external buttons.

## Assembly

1. Wire everything as in [docs/WIRING.md](../docs/WIRING.md). Solder wires to the
   BlackPill's holes without pin headers, and keep the tails under the board short
   (≤ 2 mm; the rails give 2.5 mm).
2. Push the BlackPill's USB-C into its opening and lay the board on the two centre
   rails. The end stop keeps it there; a strip of double-sided tape on the rails holds it.
3. Push the breakout's jack into the end hole, on its four corner pads. The stop behind
   it takes the force of plugging in the cable.
4. External buttons: press 6×6 mm tact switches (stem Ø ≤ 3.5 mm, body ≤ 3.5 mm tall)
   into the lid sockets from below. Bend the legs flat or trim them, and solder wires:
   B12 / B13 / B14 to one side, GND to the other. (The small case has three sockets;
   B15 is used on the standalone base.)
5. Put the KEY plunger into its hole from below, then press the lid on.

Flash first (BOOT0 + NRST, see [docs/BUILD.md](../docs/BUILD.md)). Afterwards a
paper clip through the BOOT0/NRST holes works, or hold KEY while plugging in
(bootmagic).

---

# Standalone base (Navigator core + adapter)

![Base sections](../docs/base_preview.png)

```sh
uv run case/navigator_base.py           # -> stl/base_bottom.stl, stl/base_lid.stl
uv run case/render_base_preview.py      # -> docs/base_preview.png
```

The first run downloads ZSA's Navigator design bundle (STL/Parasolid, from
<https://www.zsa.io/navigator>) to `case/vendor/` (git-ignored). The core pocket is
cut from the core's **real outline** with 0.3 mm clearance (`core_clear`). The script
checks that the core doesn't collide with the body.

Size: **171 × 49.5 mm**. The body is 12 mm tall; the core stands 28.5 mm above the desk.

| File | Print | Notes |
| --- | --- | --- |
| `base_bottom.stl` | open side up | core pocket, cable bay, electronics tray, 4 recesses for Ø8 rubber feet |
| `base_lid.stl` | flat top on the bed | covers bay + electronics; same holes and button sockets as the small lid |
| `key_plunger.stl` | flange down | same part as for the small case |
| `base_assembly_preview.stl` | **don't print** | for viewing |

### How the core sits

* It drops into the pocket from above, the same way it sits in ZSA's shells. Friction
  and the pocket walls (8.8 mm deep) hold it. A 1.5 mm bar on the floor in front of
  the flat face stops it sliding toward the bay.
* The core's **flat face** (where its TRRS jacks are) opens straight into the cable bay.
  The simplified ZSA model has no jack holes, so the bay is left fully open on that side.

### Buttons

The four button sockets sit on the bay lid, **right behind the ball** (about 30 mm from
its centre), two on each side. The centre strip stays free for the core's TRRS plug.
Seen with the ball nearest to you:

| Position | Pin | Action |
| --- | --- | --- |
| front-left  | B15 | left click |
| front-right | B12 | right click |
| back-left   | B13 | middle click |
| back-right  | B14 | hold = drag-scroll |

Change positions in `base_buttons`, or actions in `keymaps/default/keymap.c`. The wires go
through the notch in the top of the partition (`wire_notch`) to the BlackPill. The
onboard KEY (left click, bootmagic) is still reachable through the plunger at the back.

### Cable

You need a **short TRRS cable**, 10–15 cm. The best is ZSA's short Navigator cable:
plug its **straight end into the core** and its **angled end into the adapter's
jack**, then coil the slack in the bay (40 × ~45 mm, 8.8 mm tall). If the plugs
don't fit, raise `bay_l`.

### Parameters (in addition to the small case's)

| Parameter | What | Default |
| --- | --- | --- |
| `core_clear` | gap around the core (raise if it's too tight) | 0.3 |
| `core_wall` | wall around the core pocket | 2.0 |
| `bay_l` | cable bay length | 40 |
| `stop_h` | height of the bar in front of the core face | 1.5 |
| `feet` | recesses for rubber feet | True |

The MEASURE values from the small case (button/LED/USB/jack positions) apply here too.
