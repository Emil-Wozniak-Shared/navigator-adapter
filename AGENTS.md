Goal: build a USB adapter that lets a ZSA Navigator trackball work standalone on Arch Linux.

Hardware: WeAct BlackPill v3.1 (STM32F411CEU6) + Adafruit 5764 TRRS jack breakout.
Plan: BlackPill is the I2C master (I2C1: PB6=SCL, PB7=SDA), running QMK with ZSA's
Navigator pointing driver (navigator_trackball module), presenting as a USB mouse.
Flash via STM32 DFU (BOOT0 + reset, dfu-util).

Open items (not yet verified):
- ~~TRRS pinout~~ RESOLVED (2026-11-28): tip = VCC 3.3 V, ring1 = SCL (PB6), ring2 = SDA (PB7),
  sleeve = GND; bridge ACKs at 0x28 (docs/findings.md)
- ~~Navigator supply voltage~~ RESOLVED: 3.3 V (SC18IS606 max 3.6 V, PAW3805EK max 3.3 V)
- Pull-ups: 4.7k to 3.3 V fitted on the adapter and working; whether the Navigator has its own is untested
- ~~Whether the driver is in upstream QMK~~ RESOLVED: only in github.com/zsa/qmk_modules
  (navigator_trackball + busdev + defaults); built on upstream QMK via a pinned clone in
  $QMK_HOME/modules/zsa plus patches/zsa_qmk_modules/ (see docs/ARCHITECTURE.md).

Arch setup: qmk, arm-none-eabi-gcc, arm-none-eabi-newlib, dfu-util; run `qmk setup`.
Status: scaffold done and `make setup build` compiles (firmware/navigator_adapter, scripts/,
docs/). i2c_scan bring-up passed (0x28 OK). Navigator WORKS (2026-11-28): debug and default keymaps,
busdev state=4, sensor id 0x31, cursor moves. If transfers time out: power-cycle USB-C
(docs/TROUBLESHOOTING.md). Tuning (2026-11-29): rotation default 0 is right, pointer speed set
in KDE (firmware CPI stays 40). Case: base v3 (case/base_v3/, 4 Kailh Choc v1 keys, fits the
130 x 55 mm ZSA pocket) is modelled but not printed yet. Next: buy parts, measure, test-print
(docs/TODO.md §5).
Keep docs/TODO.md current when finishing items.

Background: my ErgoDox EZ ST build failed earlier in navigator_trackball.c with
"cc1: all warnings being treated as errors" (full warning text unavailable).
