# What to do: step by step

Work through the steps in order; each one ends with a check. Don't skip step 3: it's
the only thing standing between you and a damaged Navigator.

Current state: the firmware builds, the case model exists, and **the TRRS pinout is not measured yet**.

---

## 0. What you need

- [ ] WeAct BlackPill v3.1 (STM32F411) + USB-C data cable
- [ ] Adafruit 5764 TRRS breakout
- [ ] ZSA Navigator + one of its TRRS cables
- [ ] Your ErgoDox EZ ST, used only for measuring
- [ ] Multimeter, soldering iron, thin wire
- [ ] Prototyping extras: 2× 150 Ω resistors (series), 2× 4.7 kΩ resistors (pull-ups, maybe needed)
- [ ] Optional: 3× 6×6 mm tact switches (right click, middle click, drag-scroll)
- [ ] Optional: cheap USB logic analyser (makes debugging I2C much easier)

## 1. Prepare the software (once)

```sh
cd ~/dev/bin/navigator-adapter
make setup        # fetches ZSA's driver into ~/qmk_firmware, applies patches, links the keyboard
make build        # -> build/navigator_adapter_default.bin
```

✅ Check: the last line says `Firmware: …/build/navigator_adapter_default.bin`.

## 2. Flash the bare BlackPill (no Navigator connected)

1. Plug the BlackPill into the PC with USB-C.
2. Enter the bootloader: **hold BOOT0 → tap NRST → release BOOT0**.
3. Flash with either command (they do the same thing):

   ```sh
   make flash
   # or
   qmk flash -kb handwired/navigator_adapter -km default   # waits for the bootloader itself
   ```

4. Check it:

   ```sh
   lsusb | grep feed:4e41     # the adapter shows up
   make monitor               # press the KEY button on the board -> BTN_LEFT event
   ```

✅ Check: the KEY button clicks like a mouse button.
❌ No `0483:df11` in `lsusb` in step 2: hold BOOT0 longer, or replug USB while holding BOOT0.

## 3. Measure the TRRS pinout ⚠️ required

ZSA doesn't publish it, so measure it on your ErgoDox EZ ST. Full details are in
[docs/WIRING.md → "Finding the pinout"](docs/WIRING.md).

1. Unplug the cable between the ErgoDox halves. Connect the **left half** to USB.
2. Plug a TRRS cable into its jack and put the Adafruit breakout on the other end.
3. Multimeter in DC volts, black probe on GND (USB shield). Measure the T, R1, R2 and S pads:
   - **0 V** → GND
   - **~3.3 V** → VCC, SDA or SCL
4. On each ~3.3 V pad, put a **1 kΩ resistor to GND** and measure again:
   - stays ~3.3 V → **VCC**
   - drops below 1 V → **SDA or SCL** (which one doesn't matter yet)
5. Write it down:

   | Pad | Signal |
   |-----|--------|
   | T   |        |
   | R1  |        |
   | R2  |        |
   | S   |        |

✅ Check: exactly one GND, one VCC, and two "drops below 1 V" pads.
❗ If you measure **~5 V** anywhere, stop and tell Claude before going on.

→ Send the table to Claude, which will update `docs/WIRING.md` and the diagram.

## 4. Wire the adapter

Follow [docs/wiring.svg](docs/wiring.svg). **USB unplugged while soldering and while plugging in the TRRS.**

| Breakout pad | → | BlackPill |
|---|---|---|
| VCC pad (from step 3) | → | **3V3** (never 5V) |
| GND pad | → | **G** |
| one I2C pad | → 150 Ω → | **B6** (SCL) |
| other I2C pad | → 150 Ω → | **B7** (SDA) |

- Don't solder pin headers. Solder wires straight into the holes and keep the tails under the board ≤ 2 mm (for the case).
- Optional buttons: switch between **B15 / B12 / B13 / B14** and **G** (left / right / middle / drag-scroll).
  On the standalone base they sit in the lid right behind the ball, at the height of the core's crown.
- Don't fit pull-ups yet; step 5 tells you whether you need them.

✅ Check, before connecting the Navigator: USB on, measure the breakout pads. VCC ≈ 3.3 V, GND 0 V.

## 5. Test the wiring with the scan firmware

1. Plug the Navigator into the breakout, **with USB unplugged**.
2. Flash the test firmware (BOOT0 + NRST, or hold KEY while plugging in USB):

   ```sh
   KEYMAP=i2c_scan make build flash
   qmk console
   ```

3. Read the output (repeats every 2 s):

   | You see | Do |
   |---|---|
   | `Navigator bridge at 0x28: OK` (LED on) | 🎉 go to step 6 |
   | `pull-ups at boot: SCL NO, SDA NO` | fit 4.7 kΩ from B6→3V3 and B7→3V3, retry |
   | pull-ups `yes`, but `scan: nothing` | swap the B6 and B7 wires, retry |
   | still nothing | check VCC at the Navigator end, lower the I2C speed, ask Claude (bring logic analyser captures if you have them) |

## 6. Flash the real firmware

```sh
make build flash        # or: qmk flash -kb handwired/navigator_adapter -km default
make monitor
```

✅ Check: rolling the ball moves the cursor; KEY or B15 = left click, B12 = right, B13 = middle, hold B14 + roll = scroll.

Tuning, in `firmware/navigator_adapter/config.h`, then rebuild and flash:
- Wrong direction: `#define NAVIGATOR_TRACKBALL_ROTATION 90` (or 180 / 270)
- Speed: `#define NAVIGATOR_TRACKBALL_CPI 40` (5–125)
- Scroll speed: `#define NAVIGATOR_SCROLL_DIVIDER 10` (lower = faster)

## 7. Print the case

Choose one:
- **Standalone base**: the Navigator core sits in the body, so it's a complete desk trackball.
  Folder [`case/base_v2/`](case/base_v2/README.md): `base_bottom.stl` + `base_lid.stl` + `base_key_plunger.stl` (118 mm long; 49.5 mm wide at the ball, 36 mm at the bay, 25.6 mm at the back). Needs a short TRRS cable (10–15 cm) with angled plugs: the cable bay is only 24 mm long.
  Print a test strip of the core end first and check the core drops in (`core_clear`).
- **Small case**: just the adapter box. Files `case_bottom.stl` + `case_lid.stl`.

Details are in [case/README.md](case/README.md).

1. With calipers, measure on your boards the values listed in [case/README.md → "MEASURE"](case/README.md):
   the button and LED positions, the USB-C height and the jack position. Edit `P` in `case/adapter_case.py`.
2. `make case` regenerates the STLs (`case/stl/` for the small case, `case/base_v2/stl/` for the base).
3. Print the **lid first** as a test fit, then the bottom and the KEY plunger
   (`base_key_plunger.stl` for the base, `key_plunger.stl` for the small case)
   (PLA/PETG, 0.2 mm, no supports).
4. Assemble: follow [assemble.md](assemble.md).

---

## Quick reference

| Task | Command |
|---|---|
| Build | `make build` |
| Flash | `make flash` or `qmk flash -kb handwired/navigator_adapter -km default` |
| Test firmware | `KEYMAP=i2c_scan make build flash` then `qmk console` |
| Watch events | `make monitor` |
| Bootloader | hold BOOT0 → tap NRST → release (or hold KEY while plugging in) |
| Case | `make case` |
| Undo setup in ~/qmk_firmware | `make distclean` |

Stuck? See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md), or tell Claude which step you're on and what you see.
