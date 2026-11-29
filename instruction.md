# What to do: step by step

Work through the steps in order; each one ends with a check.

Current state (2026-11-29): steps 1–6 are done. The Navigator works with the `default`
firmware: the adapter enumerates as `feed:4e41`, the default rotation is right, and the
pointer speed is set in KDE. Still to check: the KEY click. Next: step 7 (print base v3).

---

## 0. What you need

- [ ] WeAct BlackPill v3.1 (STM32F411) + USB-C data cable
- [ ] Adafruit 5764 TRRS breakout
- [ ] ZSA Navigator + one of its TRRS cables
- [ ] Multimeter, soldering iron, thin wire
- [ ] Prototyping extras: 2× 150–220 Ω resistors (series), 2× 4.7 kΩ resistors (pull-ups, required)
- [ ] Optional: switches for left / right / middle click and drag-scroll. Base v3 uses
      4× Kailh Choc v1 + Choc v1 keycaps (≈50M presses); generic 6×6 tact switches last
      only 30k–1M presses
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

## 3. TRRS pinout ✅ done

Measured on 2026-11-28 with a diode test on the unpowered Navigator, then confirmed with
`i2c_scan`. Details: [docs/findings.md](docs/findings.md) ([PL](docs/ustalenia.md)).

| Plug contact (from the tip) | Signal |
|---|---|
| A, tip | **VCC 3.3 V** |
| B, ring 1 | **SCL** |
| C, ring 2 | **SDA** |
| D, sleeve | **GND** |

Before soldering a new breakout, check with continuity which pad goes to which plug contact.

## 4. Wire the adapter

Follow [docs/wiring.svg](docs/wiring.svg). **USB unplugged while soldering and while plugging in the TRRS.**

| Breakout pad | → | BlackPill |
|---|---|---|
| A, tip (VCC) | → | **3V3** (never 5V), no resistor |
| D, sleeve (GND) | → | **G** |
| B, ring 1 (SCL) | → 150–220 Ω → | **B6** |
| C, ring 2 (SDA) | → 150–220 Ω → | **B7** |
| — | 4.7 kΩ | **B6 → 3V3** and **B7 → 3V3** |

- Don't solder pin headers. Solder wires straight into the holes and keep the tails under the board ≤ 2 mm (for the case).
- Optional buttons: switch between **B15 / B12 / B13 / B14** and **G** (left / right / middle / drag-scroll).
  On the standalone base v3 they are 4 Choc v1 keys in the deck behind the ball, about 4 mm below its crown.
- Fit the 4.7 kΩ pull-ups. They are confirmed to work; whether the Navigator has its own is untested.

✅ Check, before connecting the Navigator: USB on, measure the breakout pads. A ≈ 3.3 V, B/C ≈ 3.3 V (pull-ups), D = 0 V.

## 5. Test the wiring with the scan firmware ✅ done (0x28 OK, no swap needed)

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

## 6. Flash the real firmware ✅ done (2026-11-28)

```sh
make build flash        # or: qmk flash -kb handwired/navigator_adapter -km default
make monitor
```

✅ Check: rolling the ball moves the cursor; KEY or B15 = left click, B12 = right, B13 = middle, hold B14 + roll = scroll.

Tuning:
- Pointer speed: **in KDE**, System Settings → Mouse & Touchpad → "Navigator Adapter" →
  Pointer speed (done 2026-11-29). Raise the firmware CPI only if motion gets steppy.
- Scroll direction: KDE's "Invert scroll direction".
- Firmware options, in `firmware/navigator_adapter/config.h`, then rebuild and flash:
  - Wrong direction: `#define NAVIGATOR_TRACKBALL_ROTATION 90` (or 180 / 270). The default 0 is right on the tested unit.
  - Speed: `#define NAVIGATOR_TRACKBALL_CPI 40` (5–125)
  - Drag-scroll speed: `#define NAVIGATOR_SCROLL_DIVIDER 10` (lower = faster)

## 7. Print the case

Choose one:
- **Standalone base v3**: the Navigator core sits in the body, so it's a complete desk trackball.
  Folder [`case/base_v3/`](case/base_v3/README.md): `base_bottom.stl` + `base_lid.stl` + `base_key_plunger.stl`
  (116 × 47 × 17 mm; fits the 130 × 55 mm ZSA pocket). 4 Kailh Choc v1 keys in the deck.
  Needs a short TRRS cable (10–15 cm) with angled plugs at both ends: the plug bay is 13 mm long.
  Print a test strip of the core end first and check the core drops in (`core_clear`).
  (Base v2 in `case/base_v2/` is the older stacked version with tact switches.)
- **Small case**: just the adapter box. Files `case_bottom.stl` + `case_lid.stl`.

Details are in [case/README.md](case/README.md).

1. With calipers, measure on your boards the values listed in [case/README.md → "MEASURE"](case/README.md):
   the button and LED positions, the USB-C height and the jack position. Edit `P` in `case/adapter_case.py`.
   For base v3, also measure a Choc switch (`choc_cut`, `choc_below` in `case/base_v3/navigator_base.py`).
2. `make case` regenerates the STLs (`case/stl/` for the small case, `case/base_v3/stl/` for the base).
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
