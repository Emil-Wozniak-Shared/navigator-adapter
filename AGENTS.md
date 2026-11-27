Goal: build a USB adapter that lets a ZSA Navigator trackball work standalone on Arch Linux.

Hardware: WeAct BlackPill v3.1 (STM32F411CEU6) + Adafruit 5764 TRRS jack breakout.
Plan: BlackPill is the I2C master (I2C1: PB6=SCL, PB7=SDA), running QMK with ZSA's
Navigator pointing driver (navigator_trackball module), presenting as a USB mouse.
Flash via STM32 DFU (BOOT0 + reset, dfu-util).

Open items (not yet verified):
- TRRS pinout (which of tip/ring1/ring2/sleeve = SCL/SDA/power/GND). ZSA's design bundle
  is mechanical-only, so it must be MEASURED (procedure in docs/WIRING.md)
- ~~Navigator supply voltage~~ RESOLVED: 3.3 V (SC18IS606 max 3.6 V, PAW3805EK max 3.3 V)
- Whether pull-ups are needed on SDA/SCL (4.7k to 3.3 V); the i2c_scan keymap reports it
- ~~Whether the driver is in upstream QMK~~ RESOLVED: only in github.com/zsa/qmk_modules
  (navigator_trackball + busdev + defaults); built on upstream QMK via a pinned clone in
  $QMK_HOME/modules/zsa plus patches/zsa_qmk_modules/ (see docs/ARCHITECTURE.md).

Arch setup: qmk, arm-none-eabi-gcc, arm-none-eabi-newlib, dfu-util; run `qmk setup`.
Status: scaffold done and `make setup build` compiles (firmware/navigator_adapter, scripts/,
docs/). Next: user measures the TRRS pinout (hardware step), then bring-up with the i2c_scan keymap.
Keep docs/TODO.md current when finishing items.

Background: my ErgoDox EZ ST build failed earlier in navigator_trackball.c with
"cc1: all warnings being treated as errors" (full warning text unavailable).
