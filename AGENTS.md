Goal: build a USB adapter that lets a ZSA Navigator trackball work standalone on Arch Linux.

Hardware: WeAct BlackPill v3.1 (STM32F411CEU6) + Adafruit 5764 TRRS jack breakout.
Plan: BlackPill is the I2C master (I2C1: PB6=SCL, PB7=SDA), running QMK with ZSA's
Navigator pointing driver (navigator_trackball module), presenting as a USB mouse.
Flash via STM32 DFU (BOOT0 + reset, dfu-util).

Open items (not yet verified):
- TRRS pinout (which of tip/ring1/ring2/sleeve = SCL/SDA/power/GND) - get it from ZSA's
  Navigator design specs bundle
- Navigator supply voltage (3.3 V vs 5 V)
- Whether pull-ups are needed on SDA/SCL (4.7k to 3.3 V)
- ~~Whether the driver is in upstream QMK~~ RESOLVED: only in github.com/zsa/qmk_modules
  (navigator_trackball + busdev + defaults); built on upstream QMK via a pinned clone in
  $QMK_HOME/modules/zsa plus patches/zsa_qmk_modules/ (see docs/ARCHITECTURE.md).

Arch setup: qmk, arm-none-eabi-gcc, arm-none-eabi-newlib, dfu-util; run `qmk setup`.
Status: scaffold done and `make setup build` compiles (firmware/navigator_adapter, scripts/,
docs/). Next: resolve the electrical blockers in docs/TODO.md section 1, then fill in docs/WIRING.md.
Keep docs/TODO.md current when finishing items.

Background: my ErgoDox EZ ST build failed earlier in navigator_trackball.c with
"cc1: all warnings being treated as errors" (full warning text unavailable).
