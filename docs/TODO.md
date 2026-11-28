# TODO

Legend: `[x]` done · `[ ]` open · **(blocker)** must be done before the Navigator is powered.

## 0. Project scaffold

- [x] Locate the driver: it is **not upstream**. It's in [zsa/qmk_modules](https://github.com/zsa/qmk_modules)
      (`navigator_trackball`, which needs `busdev` and `defaults`).
- [x] QMK keyboard definition on `blackpill_f411` with I2C1, pointing device, deferred_exec
- [x] Compatibility with upstream QMK: `bool` driver init patch, `keycode_aliases.h` shim
- [x] Scripts: setup / build / flash / monitor / clean + Makefile
- [x] Firmware compiles (`make build` → `build/navigator_adapter_default.bin`, ~35 KB code)
- [x] `git init` (branch `main`, scaffold staged)
- [x] First commit

## 1. Electrical interface (research)

- [x] ZSA's Navigator design specs bundle: it is **mechanical only** (STL/Parasolid). There is no pinout,
      so the pinout has to be measured.
- [x] Topology: the Navigator sits on the keyboard's half-to-half TRRS I2C link (VCC/GND/SDA/SCL).
- [x] Supply voltage: **3.3 V**. SC18IS606 max is 3.6 V, PAW3805EK max is 3.3 V, and ZSA supports only STM32 hosts.
- [x] Logic levels: 3.3 V bus, driven directly by the STM32. No level shifter.
- [ ] **(blocker)** Measure the TRRS pinout on the ErgoDox EZ ST using the procedure in `docs/WIRING.md`
      ("Finding the pinout"). Only VCC/GND must be right; an SDA/SCL swap is harmless.
- [ ] Pull-ups: measure VCC→SDA on the unpowered Navigator, or read the `i2c_scan` boot report.
      Fit 4.7 kΩ to 3V3 if missing.
- [x] Bring-up firmware: `i2c_scan` keymap (pull-up check, bus scan, LED at 0x28) builds.

## 2. Hardware build

- [ ] Wire the TRRS breakout to the BlackPill according to the confirmed table (series resistors while prototyping)
- [ ] Pull-ups (if needed)
- [ ] External buttons on B15/B12/B13/B14 (left/right/middle/drag-scroll; optional, A0 KEY works alone)
- [ ] Bench test without the Navigator: SCL/SDA idle high at 3.3 V, VCC pin at the expected voltage

## 3. Bring-up

- [ ] Flash `i2c_scan` (`KEYMAP=i2c_scan make build flash`), run `qmk console`, and check for `0x28: OK`
      (swap SDA/SCL if not)
- [ ] Flash the default firmware (`make build flash`). Check `lsusb` shows `feed:4e41` and the KEY button clicks.
- [ ] Connect the Navigator (unpowered), power on, check the cursor moves (`make monitor`)
- [ ] If it doesn't: enable the console and use a logic analyser. Check the ACK at 0x28 and sensor ID 0x31.
- [ ] Hot-plug test: unplug and replug the TRRS while running. Do this only if the pinout makes it safe; see WIRING.md.

## 4. Tuning

- [ ] `NAVIGATOR_TRACKBALL_ROTATION` for natural orientation
- [ ] CPI default; consider buttons for `NV_CPIU`/`NV_CPID`
- [ ] Try `I2C1_CLOCK_SPEED 400000`
- [ ] Scroll feel: `NAVIGATOR_SCROLL_DIVIDER`, acceleration, invert flags

## 5. Polish

- [x] Parametric case model (`case/`, `make case`): tray + press-fit lid + KEY plunger
- [ ] Measure button/LED/USB/jack positions on the real boards; update `case/adapter_case.py` (see `case/README.md`)
- [ ] Test-print the lid, then the tray; adjust `lid_fit`
- [x] Standalone base with the Navigator core pocket (v1, inline: `case/base_v1/`)
- [x] Base v2 (`case/base_v2/`; v1 kept alongside): BlackPill lengthwise on the floor (USB-C at the back), TRRS breakout
      clipped under the lid above it, 24 × 36 mm cable bay with the buttons in a 2 × 2 grid, slim 25.6 mm box at
      the back, buttons at 23.6 mm
      (171 → 118 mm long); every board is held by clips/ledges, nothing loose
- [ ] Print-test the snap fits: BlackPill front tabs + back ledges, TRRS cradle hooks
      (check `trrs_jack_h`, `hook`, `snap_t`); check the angled plug clears the BlackPill
- [ ] Test-fit the core in a printed pocket (print just the core end first); adjust `core_clear`
- [ ] Find the jack positions on the core's flat face; check the cable fits in the 24 mm bay (`bay_l`)
- [ ] Persist CPI in EEPROM (wear-leveling on F411 flash), if wanted
- [ ] Upstream-friendly: report the `bool` init mismatch and the `keyboards/zsa/common` path to ZSA
- [ ] Revisit the ErgoDox EZ build once the cause is confirmed (see TROUBLESHOOTING.md)
