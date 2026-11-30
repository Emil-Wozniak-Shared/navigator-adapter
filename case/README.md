# Adapter case

There are two variants:

* **Standalone base**: one body that holds the **Navigator core**, a cable bay and the
  electronics. This makes a complete desk trackball. Two versions, each in its own folder:
  * [`base_v3/`](base_v3/README.md) **current**: 116 × 47 × 17 mm, fits the 130 × 55 mm ZSA
    pocket. Boards side by side on the floor, 4 Kailh Choc v1 keys on the deck. Optional
    riser on 4 adjustable M4 feet for use next to a tented keyboard.
  * [`base_v2/`](base_v2/README.md): 118 mm, stacked electronics, clip-in boards,
    tact buttons at 23.6 mm.
  * [`base_v1/`](base_v1/README.md) superseded: 171 mm inline layout, kept for reference.
* **Small case** (`adapter_case.py`): just the adapter box. The Navigator plugs in by cable.

Parametric, 3D-printable case for the BlackPill + TRRS breakout. The source is
`adapter_case.py` (Python + [manifold3d](https://github.com/elalish/manifold)); `uv`
fetches the dependencies, so nothing needs installing.

```sh
make case                          # small case + all bases (base_v1/, base_v2/, base_v3/)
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
