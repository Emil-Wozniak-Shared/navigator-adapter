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
