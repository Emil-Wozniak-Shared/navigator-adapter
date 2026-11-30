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
- [x] TRRS pinout (2026-11-28, diode test + `i2c_scan`): tip = VCC 3.3 V, ring 1 = SCL (PB6),
      ring 2 = SDA (PB7), sleeve = GND.
- [x] Pull-ups: 4.7 kΩ to 3V3 fitted on the adapter; `i2c_scan` reports `SCL yes, SDA yes`.
      Whether the Navigator has its own is untested, so keep them.
- [x] Bring-up firmware: `i2c_scan` keymap (pull-up check, bus scan, LED at 0x28) builds.

## 2. Hardware build

- [x] Wire the TRRS breakout to the BlackPill according to the confirmed table (220 Ω series resistors, breadboard)
- [x] Pull-ups (4.7 kΩ to 3V3)
- [ ] External buttons on B15/B12/B13/B14 (left/right/middle/drag-scroll; optional, A0 KEY works alone)
- [x] Bench test without the Navigator: A = 3.3 V, B/C = 3.3 V (pull-ups), D = 0 V

## 3. Bring-up

- [x] Flash `i2c_scan`, run `qmk console`: `scan: 0x28`, `Navigator bridge at 0x28: OK` (no swap needed)
- [x] Flash the default firmware (`make build flash`); `lsusb` shows `feed:4e41 navigator-adapter Navigator Adapter` (2026-11-29)
- [ ] Check the KEY button (A0) registers a click
- [x] Connect the Navigator, check the cursor moves (2026-11-28, `debug` keymap: busdev `state=4`,
      `id=0x31 orient=0x30`, `timeouts=0`, `move x=.. y=..` reports while the ball rolls)
- [x] Earlier all-timeout state (`ERR(-2)`) cleared by power-cycling USB-C; see TROUBLESHOOTING.md
      ("All transfers time out")
- [x] Flash the `default` keymap (no console): works (2026-11-28)
- [ ] If it stops working: enable the console and use a logic analyser. Check the ACK at 0x28 and sensor ID 0x31.
- [ ] Hot-plug test: unplug and replug the TRRS while running. The pinout is tip VCC / sleeve GND, so plugging slides the tip across every contact: keep doing it with USB unplugged.

## 4. Tuning

- [x] `NAVIGATOR_TRACKBALL_ROTATION` (2026-11-29): the default 0 gives the natural orientation, no change needed
- [x] Cursor speed (2026-11-29): firmware CPI left at the default 40; speed lowered in KDE
      (System Settings → Mouse & Touchpad → "Navigator Adapter" → Pointer speed). Raise CPI only if
      motion gets steppy; `NV_CPIU`/`NV_CPID` buttons not needed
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
- [x] Base v3 (`case/base_v3/`, 2026-11-29; v2 kept alongside): BlackPill and TRRS breakout side by side on the
      floor, deck = plate for 4 Kailh Choc v1 keys (keycaps ≈ 24.5 mm, 4 mm below the crown), 116 × 47 × 17 mm (43.6 wide behind the core),
      fits the 130 × 55 mm ZSA pocket. Replaces the 6×6 tact switches (30k–1M presses) with Choc v1 (≈50M)
- [ ] Buy for v3: 4+ Kailh Choc v1, 4 Choc v1 1u keycaps, 10–15 cm TRRS cable with angled plugs
- [ ] v3: measure a Choc switch (`choc_cut`, `choc_below`) and the KEY position; print-test the deck
      (switch clips in the 1.2 mm recess), the breakout tabs/back stop, and both plugs in the 13 mm `plug_bay`
- [x] v3 riser for the tented ErgoDox (`case/base_v3/navigator_riser.py`, 2026-11-30): 17 mm block on 4 M4
      levelling feet inside the pocket footprint, ball crown 51.0–58.4 mm, tilt by setting the feet differently
- [ ] Riser: measure the ErgoDox thumb-key height next to the base; if it is under ~50 mm this layout is too
      tall (min crown 51 mm), so switch to feet on ears outside the footprint or a fixed riser
- [ ] Riser: buy 4 M4 heat-set inserts (measure `insert_d`/`insert_l`), 4 M4 × 16 hex bolts (ISO 4017),
      4 Ø8 rubber feet; print-test one insert hole + cap; check the body doesn't tip when the ball is pushed
- [ ] (v2) Print-test the snap fits: BlackPill front tabs + back ledges, TRRS cradle hooks
      (check `trrs_jack_h`, `hook`, `snap_t`); check the angled plug clears the BlackPill
- [ ] Test-fit the core in a printed pocket (print just the core end first); adjust `core_clear`
- [ ] Find the jack positions on the core's flat face; check both angled plugs fit the plug bay
      (v3: 13 mm `plug_bay`; v2: 24 mm `bay_l`)
- [ ] Persist CPI in EEPROM (wear-leveling on F411 flash), if wanted
- [ ] Upstream-friendly: report the `bool` init mismatch and the `keyboards/zsa/common` path to ZSA
- [ ] Revisit the ErgoDox EZ build once the cause is confirmed (see TROUBLESHOOTING.md)
