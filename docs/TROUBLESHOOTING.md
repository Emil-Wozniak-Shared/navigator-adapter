# Troubleshooting

## Build

| Symptom | Cause / fix |
| --- | --- |
| `Module 'zsa/busdev' not found` | Modules aren't in `$QMK_HOME/modules/zsa`, or they are a symlink, which QMK ignores. Run `make setup`. |
| `conflicting types for 'pointing_device_driver_init'` | The patch isn't applied. Upstream QMK expects `bool`, ZSA's module has `void`. Run `make setup`. |
| `implicit declaration of function 'defer_exec'` | `deferred_exec` feature is off. It's on in `keyboard.json`. Any keyboard using this module needs it. |
| `keycode_aliases.h: No such file` | The `keyboards/zsa/common` shim is missing. Run `make setup`. |
| `'STANDARD_DUTY_CYCLE' undeclared` | The ChibiOS name is `STD_DUTY_CYCLE` (or `FAST_DUTY_CYCLE_2`). |

### The earlier ErgoDox EZ failure (`cc1: all warnings being treated as errors`)

The ErgoDox EZ is an AVR (ATmega32U4) board, while ZSA ships this module only for
its STM32 keyboards. Building it against upstream QMK hits the same two problems
listed in the table above:

* `defer_exec` is undeclared unless `DEFERRED_EXEC_ENABLE = yes`. With avr-gcc this is
  an implicit-declaration **warning**, which `-Werror` turns into the cc1 error you saw.
* The `void`/`bool` mismatch in `pointing_device_driver_init`.

This is a likely explanation, not a confirmed one, because the full log is gone. On
AVR there are more risks besides: float math and `__builtin_cosf` for non-right-angle
rotation, code size, and 5 V I2C levels. This project targets STM32 for those reasons.

## Runtime

| Symptom | Check |
| --- | --- |
| Not in `lsusb` as `feed:4e41` | Re-flash. Try another cable or port. With BOOT0 still held, it stays in DFU. |
| Enumerates, but the cursor doesn't move | 1) Pinout or power wrong; see [WIRING.md](WIRING.md). 2) No pull-ups: probe SCL/SDA, they should idle at 3.3 V. 3) Logic analyser on PB6/PB7: the bridge should ACK at `0x28`, and the sensor ID read should return `0x31`. 4) Lower `I2C1_CLOCK_SPEED`. |
| Cursor moves, wrong direction | `#define NAVIGATOR_TRACKBALL_ROTATION 90/180/270` in `config.h`. |
| Too fast / slow | `NAVIGATOR_TRACKBALL_CPI` (default 40, max 125, step 5), or libinput accel (`xinput`/compositor settings). |
| Drops out after a while | busdev recovers after errors; frequent dropouts point at signal integrity. Use stronger pull-ups (2.2 kΩ), lower the speed, or a shorter cable. |

## Debug output

To get busdev and driver logs: set `"console": true` in `keyboard.json`, rebuild, and
run `qmk console`. Optionally add `debug_enable = true;` in `keyboard_post_init_user()`
in `keymap.c`.

The `debug` keymap does all of this already (console on, status line every second):

```sh
# hold BOOT0, tap NRST, release BOOT0 -> lsusb shows 0483:df11
KEYMAP=debug make build flash
qmk console
```

## SCL stuck low: `pins SCL=0 SDA=1`, every transfer times out

Seen 2026-11-28 with the `debug` keymap:

```
nav: state=0 addr=0x50 timeouts=19 reports=0 id=ERR(-2) orient=ERR(-2)
     pins SCL=0 SDA=1 ping0x28=-2 | transitions=0 first 0->0 r0x00 last 0->0 r0x00
```

How to read it:

| Field | Meaning |
| --- | --- |
| `SCL=0 SDA=1` | An idle bus reads `1` on both lines. SDA is fine, **SCL is low**. |
| `ping0x28=-2`, `ERR(-2)` | `-2` = `I2C_STATUS_TIMEOUT`: the STM32 waits for SCL to go high and gives up. 3 timeouts per status line, so `timeouts` grows by 3 each second. |
| `state=0 transitions=0` | busdev never got an ACK and stays ABSENT. Its bus clear only runs when **SDA** is stuck low (`busdev.c`, `bus_clear_if_stuck`), so it does nothing here. |
| `addr=0x50` | Correct: 0x28 in QMK's 8-bit form. |

The pins are read right after the timed-out ping. On a timeout, QMK calls `i2cStop()`
(`i2c_epilogue`), which resets the peripheral and releases the pins. So at that moment
the STM32 is **not** driving SCL: the line is held low from outside, or B6 is no longer
connected (an open AF pin has no pull and can read 0). Main suspect: the B6 breadboard
contact again (see [findings.md](findings.md), the earlier `pull-ups at boot: SCL NO`).

Checks, with the firmware running and `qmk console` open:

1. **Voltage, meter black lead on G:** measure the **B6 header pin itself**, then the
   **ring 1 pad** on the TRRS breakout.
   * pad ≈ 3.3 V, B6 ≈ 0 V: the B6 contact or its 220 Ω resistor is open. Reseat or solder it.
   * both ≈ 0 V: something pulls SCL low. Go to step 2.
   * both ≈ 3.3 V but the console still says `SCL=0`: the pin isn't really connected to
     that node. Check you are on PB6 (not PB7/PB5) and look for a hairline break.
2. **Unplug the TRRS cable** while the console runs.
   * `SCL=1` now (the adapter's 4.7 kΩ pulls it up): the Navigator is holding SCL.
     Power-cycle everything (unplug USB, wait, replug) and watch the console again.
   * still `SCL=0` with nothing on the jack: adapter wiring, or a short to GND.
     Unplug USB, then check continuity between B6 and G (it should **not** beep) and
     between B6 and the ring 1 pad (≈ 220 Ω).
3. **Confirm with `i2c_scan`:**

   ```sh
   # hold BOOT0, tap NRST, release BOOT0
   KEYMAP=i2c_scan make build flash
   qmk console
   ```

   `pull-ups at boot: SCL NO` means B6 doesn't see the pull-up, so the connection is broken.
   With the bus fixed you should get `scan: 0x28` and `Navigator bridge at 0x28: OK` again.
4. **Back to the driver** once `i2c_scan` passes:

   ```sh
   KEYMAP=debug make build flash
   qmk console
   ```

   Expected: `SCL=1 SDA=1`, `ping0x28=0`, busdev transitions up to `state=4`,
   `id=0x31 orient=0x30`, and `move x=.. y=..` lines when the ball rolls. Then check from
   the Linux side:

   ```sh
   make monitor   # lsusb feed:4e41, kernel HID lines, libinput debug-events
   ```
