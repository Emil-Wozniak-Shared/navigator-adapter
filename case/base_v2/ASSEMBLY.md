# Assembly guide — base v2 (superseded)

> [!NOTE]
> This guide is for **base v2** (stacked boards, 6×6 tact switches). The current base is
> [v3](../base_v3/README.md); its guide is [assemble.md](../../assemble.md).

This guide builds the **standalone base v2** ([`case/base_v2/`](README.md)): Navigator core +
adapter in one printed body. (The older v1 in `case/base_v1/` is kept for reference only.)
For the small adapter-only case, follow the same steps but skip the core and bay
parts (sections 5 and 7).

> [!IMPORTANT]
> Before you start, the firmware must be flashed and tested on the bare BlackPill
> ([instruction.md](../../instruction.md) steps 1–2). The TRRS pinout is confirmed: tip = VCC,
> ring 1 = SCL, ring 2 = SDA, sleeve = GND ([docs/WIRING.md](../../docs/WIRING.md)). Check with
> continuity which breakout pad goes to which plug contact before soldering.

```
 assembled, top view (ball nearest to you)

        ┌─────── lid (23.6 mm high) ───────╮
  ╭───╮ │ B15 ○  ○ B13                      ╲__________________________
 │ball│ │      cable bay          [jack]◄ TRRS cradle    KEY BOOT0 LED │◄ USB-C
  ╰───╯ │ B12 ○  ○ B14                      ╱‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
        └──────────────────────────────────╯
  core     buttons                      ▔▔▔▔▔▔ BlackPill on the floor ▔▔▔▔▔▔

 side view (section)
          ╭─╮      ══════════════════════════════════════ lid, buttons at 23.6 mm
         │core│         cable bay      ◄[jack]════        breakout clipped in the cradle
         │    │  ~~~~~ cable ~~~~~
         └────┘                   ╗▭▭▭▭▭▭▭▭▭▭▭▭▭▭▭▭▭▭▭╔   BlackPill: snap tabs in front,
       ═══════════════════════════════════════════════   ledges at the back (USB-C)
```
---

## 1. Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | Printed `stl/base_bottom.stl` | open side up, no supports; PETG preferred (thin snap tabs) |
| 1 | Printed `stl/base_lid.stl` | flat top on the bed |
| 1 | Printed `stl/base_key_plunger.stl` | flange down (the long one; `key_plunger.stl` is for the small case) |
| 1 | ZSA Navigator core (trackball) | |
| 1 | WeAct BlackPill v3.1, **no pin headers** | flashed and tested |
| 1 | Adafruit 5764 TRRS breakout | |
| 1 | Short TRRS cable, 10–15 cm | **angled (90°) plugs at both ends**, or a core-side plug sticking out ≤ 13 mm (the bay is only 24 mm long) |
| 4 | 6×6 mm tact switches | stem Ø ≤ 3.5 mm, body ≤ 3.5 mm tall |
| 2 | 150–220 Ω resistor | in series with SDA/SCL |
| 2 | 4.7 kΩ resistor | pull-ups to 3V3 (confirmed working) |
| 4 | Ø8 mm stick-on rubber feet | optional |
| — | Thin silicone wire (28–30 AWG), 5 colours if possible | red VCC, black GND, orange SCL, blue SDA, others for buttons |
| — | Heat-shrink tubing, kapton tape | |

Tools: soldering iron, flush cutters, wire stripper, multimeter, tweezers, calipers.

## 2. Check the prints

1. Remove any stringing from the holes. A 3.5 mm drill bit turned by hand cleans the button holes.
2. **Core test fit:** drop the core into its pocket. It should go in with light
   pressure and not rattle.
   - Too tight → raise `core_clear` (e.g. 0.4) in `navigator_base.py`, `make case`, reprint.
   - Too loose → lower it to 0.2, or add a strip of tape inside the pocket wall.
3. **Lid test fit:** press the lid on. It should snap in by friction.
   - Too tight → raise `lid_fit`; too loose → lower it.
4. **Hole positions:** lay the BlackPill on its rails and put the lid on. Check that you
   can see the KEY, BOOT0, NRST and LED through their holes. If they're off, measure
   and fix `key_xy` / `boot0_xy` / `nrst_xy` / `led_xy` in `../adapter_case.py`.
5. Take the core out again for now.

## 3. Prepare the wires

Cut and strip these (lengths for the base; for the small case, 2–3 cm is enough). The
breakout and buttons live in the lid, so leave enough slack to set the lid down beside
the body while it's open:

| Wire | From → to | Length |
|---|---|---|
| VCC (red) | breakout tip pad → BlackPill **3V3** | 10 cm |
| GND (black) | breakout sleeve pad → BlackPill **G** | 10 cm |
| SCL (orange) | breakout ring 1 pad → 150–220 Ω → **B6** | 10 cm |
| SDA (blue) | breakout ring 2 pad → 150–220 Ω → **B7** | 10 cm |
| 4× button | switch → **B15 / B12 / B13 / B14** | 15 cm each |
| 1× button GND | daisy-chained through all 4 switches → **G** | 20 cm |

Tin all wire ends.

## 4. Solder the electronics

Solder the wires from the **top** side of the BlackPill and clip the tails underneath
flush. The board sits only 2.5 mm above the floor.

1. **150–220 Ω resistors:** solder one in-line in the SCL wire and one in the SDA wire, and
   cover each with heat-shrink.
2. **BlackPill:** solder 3V3, G, B6 (SCL) and B7 (SDA). Leave the button wires for later.
3. **Breakout:** solder the four wires to the pads, matching the confirmed pinout
   (tip = VCC, ring 1 = SCL, ring 2 = SDA, sleeve = GND; see [docs/WIRING.md](../../docs/WIRING.md)).
4. **Pull-ups:** put 4.7 kΩ from B6 to 3V3 and from B7 to 3V3, on the BlackPill side.
5. **Check, without the Navigator connected:** plug in USB and measure at the breakout pads:
   VCC ≈ 3.3 V, GND 0 V, SCL/SDA ≈ 3.3 V (pull-ups). **Never 5 V.**

## 5. Mount the buttons in the lid

1. Turn the lid upside down. Press a tact switch into each of the four sockets so the
   stem comes out of the top. The sockets hold them by friction; add a dot of glue if loose.
2. Bend the switch legs flat, or trim them to about 1 mm.
3. Each switch has two pairs of legs that are connected internally. Use one leg from
   each pair: **one to the button wire, one to the shared GND wire.**
4. Wire the switches. Positions are with the ball nearest to you:

   | Socket | Pin | Action |
   |---|---|---|
   | front-left | **B15** | left click |
   | front-right | **B12** | right click |
   | back-left | **B13** | middle click |
   | back-right | **B14** | hold = drag-scroll |

5. Bundle the five wires along the underside of the lid toward the back.

## 6. Install the electronics

Both boards clip in; no glue or tape needed.

1. **Breakout (in the lid):** turn the lid upside down. The **cradle** is the open box at
   the back. Hold the breakout **jack first** (jack toward the lid, PCB on top, solder
   side facing you), with the jack opening toward the cradle wall that has the round
   hole. Press it straight in: the two side walls flex outward and the hooks click under
   the PCB edges. The jack is now clamped between the hooks and the pads under the lid.
   - To remove it, push both hook tabs outward with a fingernail and lift.
   - If it won't click in, check `trrs_jack_h` (jack height above the PCB) with
     calipers and fix it in `navigator_base.py`. If it rattles, raise `trrs_jack_h` by 0.2.
2. **BlackPill (in the body):** it lies on the floor of the slim box, components up,
   USB-C toward the back wall.
   1. Tilt it front-end up and push the USB-C end into the back wall, so the USB-C
      sits in the opening and the PCB's back corners slide under the two **ledges**.
   2. Press the front end down. The two thin **snap tabs** in front of it bend forward
      and click over the PCB's front edge. The side guides keep it centred.
   - To remove it, bend both snap tabs forward with a flat screwdriver and lift the front.
   - The snap tabs are thin (1 mm): print in PETG if you can, and don't bend them far.
3. **Button wires:** solder them to **B15, B12, B13, B14** and **G** on the BlackPill.
4. Keep the wires flat beside the BlackPill. The cradle hangs about 2.9 mm above
   the BlackPill's parts, so nothing should stand up higher.

## 7. Core and cable

1. Plug one end of the short TRRS cable into one of the jacks on the core's
   **flat face**. Either jack should work, since the Navigator sits on the bus between
   the two keyboard halves. If one doesn't respond in step 8, try the other.
   If it's an angled plug, point it sideways or up, not along the floor toward the BlackPill.
2. Lower the core into its pocket with the flat face toward the bay. It goes past the
   low stop bar on the floor and drops in.
3. Hold the lid upright next to the body and plug the **other end** into the breakout's
   jack through the cradle's front hole. Point the angled plug **sideways**, not down:
   the front 9 mm of the BlackPill lies under the back of the bay.
4. Lay the slack across the bay (24 mm long, 36 mm wide, ~20 mm tall). Keep it below the button sockets
   and off the BlackPill.
   - If the plugs don't fit, raise `bay_l` (bay length; 36 fits long straight plugs) and reprint.
   - If a plug hits B13/B14, move them in `base_buttons` and reprint the lid.

## 8. Test before closing

1. With the lid off, plug USB into the PC.
2. Flash or verify the scan firmware if you haven't yet:
   `KEYMAP=i2c_scan make build flash`, then `qmk console`. Look for `Navigator bridge at 0x28: OK`.
3. Flash the real firmware: `make build flash`, then `make monitor`.
4. Check each of these:
   - [ ] rolling the ball moves the cursor, in the right directions (else set `NAVIGATOR_TRACKBALL_ROTATION`)
   - [ ] B15 = left, B12 = right, B13 = middle
   - [ ] holding B14 while rolling = scroll
   - [ ] onboard KEY = left click
5. Unplug USB.

## 9. Close it

1. Push the **long KEY plunger** up into the guide tube under the lid, flange down.
   Hold it there with a finger while you turn the lid over, so it lands on the KEY button.
2. Press the lid on, starting at the back. The lid's lip goes inside the walls.
   Check no wire is pinched along the edges, and that the cable coil isn't pushed into
   the button sockets.
3. Optional: stick the rubber feet into the four recesses underneath.
4. Plug in and repeat the checks from step 8.4 with the lid on. The buttons should
   click crisply and the plunger should press KEY.

---

## Later: re-flashing

- **Easiest:** hold the button over KEY (the plunger) while plugging in USB, then run `make flash`.
- **If that fails:** press BOOT0 and NRST through the two small lid holes with a paper clip:
  hold BOOT0, tap NRST, release BOOT0.

## Troubleshooting

| Problem | Fix |
|---|---|
| Cursor doesn't move | Check the cable is fully seated at both ends, then `i2c_scan` again; see [docs/TROUBLESHOOTING.md](../../docs/TROUBLESHOOTING.md) |
| One button doesn't work | Check that switch's two legs with the multimeter in continuity mode while pressing. You may have used two legs of the same internal pair. |
| A button is stuck pressed | The switch sits too deep, or its legs touch something. Trim the legs; check the socket. |
| Lid won't close | Wires under the breakout cradle, or the cable coil, are in the way. Re-route them flat; check that the switch legs are trimmed. |
| A board rattles | Snap tab or hook broke, or the board's size differs: measure it and fix `pill_w`/`pill_l` or `trrs_w`/`trrs_l`/`trrs_jack_h`. |
| Core wobbles | Lower `core_clear`, or add tape inside the pocket. |
