# Assembly guide

This guide builds the **standalone base v3** ([`case/base_v3/`](case/base_v3/README.md)): Navigator
core + adapter in one printed body with 4 Kailh Choc v1 keys, 116 × 47 × 17 mm, sized for the
130 × 55 mm ZSA pocket. The older bases are kept for reference: v2 has its own guide in
[case/base_v2/ASSEMBLY.md](case/base_v2/ASSEMBLY.md), and v1 is in `case/base_v1/`.
For the small adapter-only case, follow sections 3–4 and 8 only.

> [!IMPORTANT]
> Before you start, the firmware must be flashed and tested on the bare BlackPill
> ([instruction.md](instruction.md) steps 1–2). The TRRS pinout is confirmed: tip = VCC,
> ring 1 = SCL, ring 2 = SDA, sleeve = GND ([docs/WIRING.md](docs/WIRING.md)). Check with
> continuity which breakout pad goes to which plug contact before soldering.

```
 assembled, top view (ball nearest to you)

  ╭───╮ ┌────────┬──────────────────────────────────╮
 │ball│ │  plug  │ [B15] [B13]   breakout (floor)    │
 │    ► │  bay   │                                   │◄ USB-C
  ╰───╯ │ 13 mm  │ [B12] [B14]   BlackPill (floor)  KEY BOOT0 NRST LED
        └────────┴──────────────────────────────────╯

 side view (section)
          ╭─╮              ▄▄▄▄▄ ▄▄▄▄▄   keycaps ≈ 24.5 mm (ball crown 28.5)
         │core│  plug    ══╪═══╪═╪═══╪════════════  deck = switch plate, 17 mm
         │    │  bay     [jack]   ▭▭▭▭▭▭▭▭▭▭▭▭▭▭   breakout and BlackPill side by side
       ═══════════════════════════════════════════  on the floor
```

---

## 1. Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | Printed `case/base_v3/stl/base_bottom.stl` | open side up, no supports; PETG preferred (thin snap tabs) |
| 1 | Printed `case/base_v3/stl/base_lid.stl` | flat top on the bed |
| 1 | Printed `case/base_v3/stl/base_key_plunger.stl` | flange down (11.6 mm; the other plungers are for other cases) |
| 1 | ZSA Navigator core (trackball) | |
| 1 | WeAct BlackPill v3.1, **no pin headers** | flashed and tested |
| 1 | Adafruit 5764 TRRS breakout | |
| 1 | Short TRRS cable, 10–15 cm | **angled (90°) plugs at both ends**: both plugs share the 13 mm plug bay |
| 4 | Kailh Choc v1 switches (+ spares) | linear, tactile or clicky; rated about 50M presses |
| 4 | Choc v1 1u keycaps | e.g. MBK or Chocfox; MX keycaps don't fit |
| 2 | 150–220 Ω resistor | in series with SDA/SCL |
| 2 | 4.7 kΩ resistor | pull-ups to 3V3 (confirmed working) |
| 4 | Ø8 mm stick-on rubber feet | optional |
| — | Thin silicone wire (28–30 AWG), 5 colours if possible | red VCC, black GND, orange SCL, blue SDA, others for keys |
| — | Heat-shrink tubing, kapton tape | |

Tools: soldering iron, flush cutters, wire stripper, multimeter, tweezers, calipers.

## 2. Check the prints

1. Remove any stringing from the holes and the four switch cutouts.
2. **Core test fit:** drop the core into its pocket. It should go in with light
   pressure and not rattle.
   - Too tight → raise `core_clear` (e.g. 0.4) in `case/base_v3/navigator_base.py`, `make case`, reprint.
   - Too loose → lower it to 0.2, or add a strip of tape inside the pocket wall.
3. **Switch fit:** clip one Choc switch into a cutout from above. It should click in and
   not wobble.
   - Won't go in → raise `choc_cut` (13.8 → 14.0).
   - Falls out or wobbles → lower `choc_cut`; check the plate is 1.2 mm thick at the
     cutout (`choc_plate`).
4. **Lid test fit:** press the lid on. It should snap in by friction.
   - Too tight → raise `lid_fit`; too loose → lower it.
5. **Hole positions:** lay the BlackPill on its rails and put the lid on. Check that you
   can see the KEY, BOOT0, NRST and LED through their holes. If they're off, measure
   and fix `key_xy` / `boot0_xy` / `nrst_xy` / `led_xy` in `case/adapter_case.py`.
6. Take the core out again for now.

## 3. Prepare the wires

Both boards lie on the floor of the body, and the keys sit in the lid. Leave the key
wires long enough to set the lid down beside the body while it's open:

| Wire | From → to | Length |
|---|---|---|
| VCC (red) | breakout tip pad → BlackPill **3V3** | 6 cm |
| GND (black) | breakout sleeve pad → BlackPill **G** | 6 cm |
| SCL (orange) | breakout ring 1 pad → 150–220 Ω → **B6** | 6 cm |
| SDA (blue) | breakout ring 2 pad → 150–220 Ω → **B7** | 6 cm |
| 4× key | switch → **B15 / B12 / B13 / B14** | 12 cm each |
| 1× key GND | daisy-chained through all 4 switches → **G** | 15 cm |

Tin all wire ends.

## 4. Solder the electronics

Solder the wires from the **top** side of the BlackPill and clip the tails underneath
flush. The board sits only 2.5 mm above the floor.

1. **150–220 Ω resistors:** solder one in-line in the SCL wire and one in the SDA wire, and
   cover each with heat-shrink.
2. **BlackPill:** solder 3V3, G, B6 (SCL) and B7 (SDA). Leave the key wires for later.
3. **Breakout:** solder the four wires to the pads, matching the confirmed pinout
   (tip = VCC, ring 1 = SCL, ring 2 = SDA, sleeve = GND; see [docs/WIRING.md](docs/WIRING.md)).
4. **Pull-ups:** put 4.7 kΩ from B6 to 3V3 and from B7 to 3V3, on the BlackPill side.
5. **Check, without the Navigator connected:** plug in USB and measure at the breakout pads:
   VCC ≈ 3.3 V, GND 0 V, SCL/SDA ≈ 3.3 V (pull-ups). **Never 5 V.**

## 5. Mount the keys in the lid

1. Clip each Choc switch into its cutout **from the top** of the lid until it clicks.
2. Turn the lid over and solder two wires to each switch's two pins: **one to the key
   wire, one to the shared GND wire**. Positions are with the ball nearest to you:

   | Position | Pin | Action |
   |---|---|---|
   | front-left | **B15** | left click |
   | front-right | **B12** | right click |
   | back-left | **B13** | middle click |
   | back-right | **B14** | hold = drag-scroll |

3. **Trim the pins to about 1.5 mm** after soldering. Untrimmed pins end only about
   1.2 mm above the breakout's jack and the BlackPill's tallest parts.
4. Press the keycaps on.

## 6. Install the electronics

Both boards clip onto the floor; no glue or tape needed. Seen with the ball nearest to
you, the **BlackPill** goes along the right wall and the **breakout** along the left
wall. A 1 mm rib between them guides both.

1. **BlackPill:** components up, USB-C toward the back wall.
   1. Tilt it front-end up and push the USB-C end into the back wall, so the USB-C
      sits in the opening and the PCB's back corners slide under the two **ledges**.
   2. Press the front end down. The two thin **snap tabs** in front of it bend forward
      and click over the PCB's front edge.
   - To remove it, bend both snap tabs forward with a flat screwdriver and lift the front.
2. **Breakout:** jack toward the core (the plug bay), components up. Push it back
   against the **back stop**, then press the front down until its two snap tabs click
   over the PCB's front corners, beside the jack.
   - The back stop takes the force of plugging the cable in; the tabs keep it from
     lifting when you pull the plug out.
3. The snap tabs are thin (1 mm): print in PETG if you can, and don't bend them far.
4. **Key wires:** solder them to **B15, B12, B13, B14** and **G** on the BlackPill. Route
   them flat over the boards: there are about 4 mm between the tallest parts and the
   switch housings.

## 7. Core and cable

1. Plug one angled end of the short TRRS cable into one of the jacks on the core's
   **flat face**. Either jack should work, since the Navigator sits on the bus between
   the two keyboard halves. If one doesn't respond in step 8, try the other.
2. Plug the other angled end into the breakout's jack across the plug bay.
3. Lower the core into its pocket with the flat face toward the bay. It goes past the
   low stop bar on the floor and drops in.
4. Lay the slack in the plug bay (13 mm long, about 40 mm wide, about 13 mm tall).
   - The breakout's plug sits about 11 mm left of the centreline, so it should clear
     the core's plug. If they touch, raise `plug_bay` and reprint the bottom: each mm
     adds 1 mm of length, and the pocket has 12 mm to spare.

## 8. Test before closing

1. With the lid off, plug USB into the PC.
2. Flash or verify the scan firmware if you haven't yet:
   `KEYMAP=i2c_scan make build flash`, then `qmk console`. Look for `Navigator bridge at 0x28: OK`.
3. Flash the real firmware: `make build flash`, then `make monitor`.
4. Check each of these:
   - [ ] rolling the ball moves the cursor in the right directions (default rotation 0 is
         correct on the tested unit; else set `NAVIGATOR_TRACKBALL_ROTATION`)
   - [ ] B15 = left, B12 = right, B13 = middle
   - [ ] holding B14 while rolling = scroll
   - [ ] onboard KEY = left click
5. Unplug USB.

## 9. Close it

1. Push the **KEY plunger** up into the guide tube under the lid, flange down. Hold it
   there with a finger while you turn the lid over, so it lands on the KEY button.
2. Press the lid on, starting at the back. The lid's lip goes inside the walls.
   Check that no wire is pinched along the edges and that no wire sits under a switch.
3. Optional: stick the rubber feet into the four recesses underneath.
4. Plug in and repeat the checks from step 8.4 with the lid on. The keys should click
   cleanly and the plunger should press KEY.
5. Pointer speed: set it in **KDE System Settings → Mouse & Touchpad → "Navigator
   Adapter" → Pointer speed** (the firmware CPI stays at the default 40).

---

## Later: re-flashing

- **Easiest:** hold the KEY plunger (just behind the back-right key) while plugging in
  USB, then run `make flash`.
- **If that fails:** press BOOT0 and NRST through the two small holes in the deck with a
  paper clip: hold BOOT0, tap NRST, release BOOT0.

## Troubleshooting

| Problem | Fix |
|---|---|
| Cursor doesn't move | Check the cable is fully seated at both ends, then `i2c_scan` again; see [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) |
| One key doesn't work | Check that switch's pins with the multimeter in continuity mode while pressing, then its wire to the BlackPill. |
| A key is stuck pressed | A wire or untrimmed pin pushes against something under the switch; trim the pins and re-route the wire. |
| A switch is loose in the lid | `choc_cut` is too big for your printer, or the plate around it is thicker than 1.2 mm: adjust and reprint the lid. |
| Lid won't close | Wires or the cable coil are in the way. Re-route them flat over the boards. |
| The deck flexes when you press keys | Set `deck_post_d` (e.g. 4) to add a post down to the floor between the keys; check it misses the wiring. |
| A board rattles | Snap tab broke, or the board's size differs: measure it and fix `pill_w`/`pill_l` or `trrs_w`/`trrs_l`. |
| Core wobbles | Lower `core_clear`, or add tape inside the pocket. |
