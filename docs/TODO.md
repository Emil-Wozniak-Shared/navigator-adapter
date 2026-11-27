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

- [ ] **(blocker)** Get ZSA's Navigator design specs bundle. Record the TRRS pinout
      (T/R1/R2/S → SCL/SDA/VCC/GND) in `docs/WIRING.md`.
- [ ] **(blocker)** Navigator supply voltage: 3.3 V or 5 V. Cross-check with SC18IS606 and
      PAW3805EK datasheet limits.
- [ ] **(blocker)** Logic levels: if VCC is 5 V, check that the bridge's I2C thresholds accept
      3.3 V highs. Otherwise add a level shifter (e.g. BSS138).
- [ ] Pull-ups: measure SDA/SCL→VCC on the Navigator (unpowered). Decide whether to fit
      4.7 kΩ to 3V3.
- [ ] Optional cross-check: measure a Voyager/Moonlander TRRS jack with a multimeter.

## 2. Hardware build

- [ ] Wire the TRRS breakout to the BlackPill according to the confirmed table (series resistors while prototyping)
- [ ] Pull-ups (if needed)
- [ ] External buttons on B12/B13/B14 (optional; A0 KEY works alone)
- [ ] Bench test without the Navigator: SCL/SDA idle high at 3.3 V, VCC pin at the expected voltage

## 3. Bring-up

- [ ] Flash the firmware (`make flash`). Check `lsusb` shows `feed:4e41` and the KEY button clicks.
- [ ] Connect the Navigator (unpowered), power on, check the cursor moves (`make monitor`)
- [ ] If it doesn't: enable the console and use a logic analyser. Check the ACK at 0x28 and sensor ID 0x31.
- [ ] Hot-plug test: unplug and replug the TRRS while running. Do this only if the pinout makes it safe; see WIRING.md.

## 4. Tuning

- [ ] `NAVIGATOR_TRACKBALL_ROTATION` for natural orientation
- [ ] CPI default; consider buttons for `NV_CPIU`/`NV_CPID`
- [ ] Try `I2C1_CLOCK_SPEED 400000`
- [ ] Scroll feel: `NAVIGATOR_SCROLL_DIVIDER`, acceleration, invert flags

## 5. Polish

- [ ] Enclosure / strain relief
- [ ] Persist CPI in EEPROM (wear-leveling on F411 flash), if wanted
- [ ] Upstream-friendly: report the `bool` init mismatch and the `keyboards/zsa/common` path to ZSA
- [ ] Revisit the ErgoDox EZ build once the cause is confirmed (see TROUBLESHOOTING.md)
