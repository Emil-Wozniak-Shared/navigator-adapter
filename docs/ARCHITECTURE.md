# Architecture

## Goal

Use a ZSA Navigator trackball on its own, without a ZSA keyboard: a small adapter
plugs into the Navigator's TRRS cable and shows up on the PC (Arch Linux) as a normal
USB HID mouse. No host-side driver.

## System overview

```
 ┌──────────────── Navigator ────────────────┐        ┌──────────── Adapter ─────────────┐        ┌── PC ──┐
 │                                            │  TRRS  │                                  │  USB   │        │
 │  PAW3805EK ──SPI── SC18IS606 I2C↔SPI bridge├────────┤ Adafruit 5764 ── BlackPill F411  ├────────┤ Linux  │
 │  (optical sensor)  I2C slave 0x28 (7-bit)  │ cable  │ TRRS breakout    I2C1 master     │  HID   │ hid-   │
 │                                            │        │                  PB6=SCL PB7=SDA │ mouse  │ generic│
 └────────────────────────────────────────────┘        │  buttons: A0 (onboard), B12–B15  │        └────────┘
                                                       └──────────────────────────────────┘
```

* **Navigator side (fixed, ZSA hardware):** a PixArt PAW3805EK sensor behind an
  SC18IS606 I2C-to-SPI bridge. ZSA keyboards talk to it as an I2C master over the
  TRRS jack that would normally join the two halves. The 8-bit address used in
  QMK is `0x50` (7-bit `0x28`). The Navigator has **no buttons**; clicks come from the keyboard.
* **Adapter (this project):** the BlackPill does the ZSA keyboard's job. It is the
  I2C master, runs QMK with ZSA's driver, and sends USB mouse reports. Buttons are
  direct-wired GPIOs, because the Navigator has none.
* **Host:** the stock Linux HID stack. libinput handles acceleration.

## Firmware stack

```
 keymaps/default/keymap.c        buttons → MS_BTN1..3, DRAG_SCROLL
 keymaps/default/keymap.json     enables modules: zsa/busdev, zsa/defaults, zsa/navigator_trackball
 ───────────────────────────────────────────────────────────────────────────────────────────────
 zsa/navigator_trackball         POINTING_DEVICE_DRIVER=custom; SC18IS606 + PAW3805EK init,
   navigator_trackball.c         motion polling via deferred_exec every 7 ms, CPI
   navigator.c                   rotation, turbo/aim, drag-scroll smoothing
 zsa/busdev                      hot-plug supervisor: probe 0x50 (and 0x5A mirror), init steps,
                                 periodic verify, recovery after I2C errors
 zsa/defaults                    Navigator keycodes (NV_*), keycode alias header
 ───────────────────────────────────────────────────────────────────────────────────────────────
 QMK core                        pointing_device, deferred_exec, mousekey, USB HID (ChibiOS)
 ChibiOS HAL                     I2C1 (HAL_USE_I2C, STM32_I2C_USE_I2C1), USB OTG FS
 board BLACKPILL_STM32_F411      25 MHz HSE, STM32 ROM DFU bootloader
```

### Data flow

1. On boot `pointing_device_driver_init()` starts I2C and registers the device with
   busdev. Then it schedules `sci18is606_read_callback` every 7 ms.
2. busdev probes `0x50`. When the bridge ACKs, it runs the init steps: configure the
   bridge's SPI, soft-reset the sensor, check the ID `0x31`, set orientation to
   16-bit deltas, and set CPI. After that it re-verifies every 500 ms. Unplugging and
   replugging the cable is handled this way.
3. The callback reads the motion register through the bridge and sets `has_motion`.
4. `pointing_device_driver_get_report()` reads the X/Y deltas (16-bit,
   `MOUSE_EXTENDED_REPORT`). `pointing_device_task_navigator_trackball()` then applies
   rotation, turbo, aim and drag-scroll. QMK sends the report over USB.

## Source layout

```
firmware/navigator_adapter/     QMK keyboard definition (symlinked into QMK as handwired/navigator_adapter)
patches/zsa_qmk_modules/        our patches that make ZSA's modules build on upstream QMK
scripts/                        setup / build / flash / monitor / clean
docs/                           this file, wiring, build, todo, troubleshooting
build/                          firmware output (git-ignored)
```

## Key decisions

| Decision | Why |
| --- | --- |
| Upstream QMK + ZSA `qmk_modules` (not ZSA's QMK fork) | The driver is packaged as a community module, so we keep a normal `qmk setup` tree. We pay for this with two small compatibility shims (below). |
| ZSA modules cloned into `$QMK_HOME/modules/zsa`, pinned to a commit | QMK resolves module paths and ignores those outside its tree, so a symlink to a checkout elsewhere is not found. Pinning keeps the patches applicable. |
| Patch the module instead of forking it | Upstream QMK changed `pointing_device_driver_init()` to return `bool` (2025-06). ZSA's fork still uses `void`. One small patch is easier to track than a fork. |
| Shim `keyboards/zsa/common/keycode_aliases.h` | `zsa/defaults` adds that path to `POST_CONFIG_H`. It only exists in ZSA's fork, so setup links it to the module's own copy. |
| `deferred_exec` enabled | The driver polls motion through `defer_exec()`. Without it, the build fails with an implicit-declaration error. |
| I2C at 100 kHz to start | The TRRS cable is long, unshielded and has unknown pull-ups. We raise the speed once it works. |
| Keyboard VID:PID `FEED:4E41` | Fine for a personal device. Don't reuse ZSA's VID. |
| Direct-pin buttons A0/B12–B15 | A0 is the BlackPill's onboard KEY button, so the build is testable with zero extra parts. B15 is a second left click for the button next to the ball on the standalone base. |

## Constraints / risks

* **Electrical interface:** confirmed on 2026-11-28 (pinout, 3.3 V supply, 4.7 kΩ
  pull-ups; bridge ACKs at 0x28). See [WIRING.md](WIRING.md). Whether the Navigator has
  its own pull-ups is still untested.
* The ZSA modules move fast: they had API changes in 2026-07 and recent wireless work.
  Bumping `ZSA_MODULES_REF` may break the patch.
* The driver contains wireless/mirror logic (`0x5A`). It is harmless here: the probe of
  the mirror address simply NAKs.
