# navigator-adapter

A USB adapter that runs a **ZSA Navigator** trackball on its own, as a plain USB mouse on Linux.

**Hardware:** WeAct BlackPill v3.1 (STM32F411CEU6) + Adafruit 5764 TRRS breakout.
**Firmware:** upstream QMK + ZSA's `navigator_trackball` community module.

```sh
make setup     # check tools, fetch + patch ZSA modules, link keyboard into ~/qmk_firmware
make build     # -> build/navigator_adapter_default.bin
make flash     # BlackPill in DFU: hold BOOT0, tap NRST, release BOOT0
make monitor   # see it on the host
```

> The TRRS pinout (tip = 3.3 V, ring 1 = SCL, ring 2 = SDA, sleeve = GND) is confirmed on
> hardware; see [docs/WIRING.md](docs/WIRING.md). Never put 5 V on the Navigator.

## Docs

* **[instruction.md](instruction.md): start here, step-by-step what to do**
* **[assemble.md](assemble.md): physical assembly of the case, buttons and core**
* [Architecture](docs/ARCHITECTURE.md): system, firmware stack, design decisions
* [Wiring](docs/WIRING.md): TRRS → BlackPill, pull-ups, buttons
* [Build & flash](docs/BUILD.md): commands, what setup touches, updating the modules
* [TODO](docs/TODO.md): roadmap and open items
* [Bring-up findings](docs/findings.md) ([PL](docs/ustalenia.md)): pinout measurement, 2026-11-28
* [Troubleshooting](docs/TROUBLESHOOTING.md): build errors, bring-up, the ErgoDox failure
* [Case](case/README.md): 3D-printable enclosure (`make case`)

## Layout

```
firmware/navigator_adapter/   QMK keyboard (→ handwired/navigator_adapter)
patches/zsa_qmk_modules/      fixes so ZSA's modules build on upstream QMK
scripts/                      setup.sh build.sh flash.sh monitor.sh clean.sh
case/                         parametric 3D-printable case (Python + manifold3d) and STLs
docs/
```

License: GPL-2.0-or-later (follows QMK and ZSA modules).
