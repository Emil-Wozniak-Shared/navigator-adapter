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

> [!IMPORTANT]
> The TRRS pinout (tip = 3.3 V, ring 1 = SCL, ring 2 = SDA, sleeve = GND) is confirmed on
> hardware; see [docs/WIRING.md](docs/WIRING.md).

> [!CAUTION]
> Never put 5 V on the Navigator. It is a 3.3 V device; 5 V can destroy it.

## Status: working (confirmed 2026-11-28)

Tested on one unit: a BlackPill v3.1 and an Adafruit 5764 on a breadboard, connected to a ZSA
Navigator trackball, on Arch Linux. Both the `default` and the `debug` keymaps work: the
bridge ACKs at 0x28, the sensor reports ID `0x31`, and the cursor moves.

Console log from the `debug` keymap (`KEYMAP=debug make build flash`, then `qmk console`;
device prefix trimmed):

```
move x=15 y=5 h=0 v=0
move x=10 y=3 h=0 v=0
move x=-4 y=6 h=0 v=0
move x=0 y=2 h=0 v=0
nav: state=4 addr=0x50 timeouts=0 reports=2587 id=0x31 orient=0x30
     pins SCL=0 SDA=0 ping0x28=0 | transitions=4 first 0->1 r0x01 last 3->4 r0x07
```

`state=4` means the driver is UP. `transitions=4` is the normal sequence: ABSENT →
SETTLING → CONFIGURING → VERIFYING → UP. `addr=0x50` is 0x28 in QMK's 8-bit form.
Ignore the `pins` field: it isn't a reliable reading.

One failure was seen during bring-up: every transfer timed out. **Unplugging USB-C and plugging
it back in fixed it:**

```
nav: state=0 addr=0x50 timeouts=19 reports=0 id=ERR(-2) orient=ERR(-2)
     pins SCL=0 SDA=1 ping0x28=-2 | transitions=0 first 0->0 r0x00 last 0->0 r0x00
```

See [Troubleshooting](docs/TROUBLESHOOTING.md) ("All transfers time out").


> [!CAUTION]
> ## Risks: check on your own hardware first
>
> This is a hobby project, confirmed on **one** set of hardware. It isn't supported or endorsed
> by ZSA. You build and use it at your own risk: a wiring mistake can damage the Navigator,
> which is expensive and hard to replace.
>
> * **Measure before you connect.** ZSA doesn't publish the TRRS pinout; it was measured on
>   one Navigator ([docs/findings.md](docs/findings.md)). Repeat the diode test on yours
>   and check the adapter with a meter, with nothing plugged into the jack: tip = 3.3 V,
>   sleeve = 0 V, rings = 3.3 V through the pull-ups. Bring up with `i2c_scan` before the
>   real firmware.
> * **3.3 V only.** The SC18IS606 bridge is rated to 3.6 V and the PAW3805EK sensor to 3.3 V.
>   Never wire the tip to 5 V or VBUS.
> * **Don't hot-plug the TRRS.** Plugging it in slides the tip (VCC) across every contact,
>   so a live plug briefly shorts 3.3 V to the I2C lines and GND. Connect or disconnect the
>   Navigator only with USB unplugged.
> * **Breadboard contacts are unreliable.** Loose B6/B7 contacts caused false readings during
>   bring-up. For permanent use, solder the adapter.
> * **Revisions may differ.** Another Navigator revision, BlackPill clone or TRRS breakout
>   may have different pinouts or pads. Verify everything yourself, don't assume it matches.

## Docs

* **[instruction.md](instruction.md): start here, step-by-step what to do**
* **[assemble.md](assemble.md): physical assembly of base v3 (core, keys, boards)**
* [Architecture](docs/ARCHITECTURE.md): system, firmware stack, design decisions
* [Wiring](docs/WIRING.md): TRRS → BlackPill, pull-ups, buttons
* [Build & flash](docs/BUILD.md): commands, what setup touches, updating the modules
* [TODO](docs/TODO.md): roadmap and open items
* [Bring-up findings](docs/findings.md) ([PL](docs/ustalenia.md)): pinout measurement, 2026-11-28
* [Troubleshooting](docs/TROUBLESHOOTING.md): build errors, bring-up, the ErgoDox failure
* [Case](case/README.md): 3D-printable enclosure and standalone bases (`make case`); current:
  [base v3](case/base_v3/README.md), 116 × 47 × 17 mm with 4 Kailh Choc v1 keys

## Layout

```
firmware/navigator_adapter/   QMK keyboard (→ handwired/navigator_adapter)
patches/zsa_qmk_modules/      fixes so ZSA's modules build on upstream QMK
scripts/                      setup.sh build.sh flash.sh monitor.sh clean.sh
case/                         parametric 3D-printable case (Python + manifold3d) and STLs
docs/
```

License: GPL-2.0-or-later (follows QMK and ZSA modules).
