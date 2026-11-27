# navigator_adapter

QMK keyboard definition for a WeAct BlackPill F411 that drives a ZSA Navigator
trackball over I2C and presents itself as a USB mouse.

See the repository's `README.md` and `docs/` for wiring, build and flashing.

* Hardware: WeAct BlackPill v3.1 (STM32F411CEU6) + Adafruit 5764 TRRS breakout
* Build: `make build` (from the repo root)
* Flash: `make flash` (board in DFU mode: hold BOOT0, tap NRST, release BOOT0)
