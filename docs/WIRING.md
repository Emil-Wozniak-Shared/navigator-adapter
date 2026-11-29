# Wiring

![Wiring diagram](wiring.svg)

> [!NOTE]
> **Status (2026-11-28): confirmed on hardware.** Tip = VCC 3.3 V, ring 1 = SCL, ring 2 =
> SDA, sleeve = GND. Found with a diode test on the unpowered Navigator, then checked with
> `i2c_scan` (`scan: 0x28`, `Navigator bridge at 0x28: OK`). Details: [findings.md](findings.md).

## What is known (research, 2026-11-27)

* **ZSA publishes no electrical pinout.** The Navigator "design specs bundle" on
  zsa.io/navigator holds only mechanical files: core and shell STL, plus shell
  Parasolid `.x_b`.
* **Topology:** the Navigator has two TRRS jacks. One cable goes to the near keyboard
  half and one to the far half, so it sits *on* the keyboard's half-to-half link. ZSA
  says it works with "any QMK keyboard that supports I2C … and uses an ST-based
  processor". So the TRRS link is the keyboard's I2C bus (VCC, GND, SDA, SCL), and the
  Navigator is one more device on it.
* **Voltage:**
  * SC18IS606 (I2C↔SPI bridge): VDD **1.71–3.6 V**, I2C up to 400 kHz.
  * PAW3805EK-CJV1 (sensor): VDD 2.1–3.3 V ("high segment").
  * All hosts ZSA supports are STM32 (3.3 V) boards, and the Teensy-based 5 V ErgoDox
    EZ is explicitly unsupported.

  → The Navigator's logic is 3.3 V. **Feed it 3.3 V from the BlackPill's 3V3 pin.** That
  is safe whether the TRRS VCC goes straight to the chips or through an LDO. In the LDO
  case the worst outcome is brown-out, not damage. Never put 5 V on any contact.
* Because the I2C bus is 3.3 V, the STM32 drives it directly. No level shifter is needed.

## Adapter: TRRS breakout → BlackPill

| TRRS contact (Adafruit 5764 pad) | Signal | BlackPill pin | Notes |
| --- | --- | --- | --- |
| **Tip** (A) | VCC  | 3V3 | Direct, no resistor. **Never 5 V.** |
| **Ring 1** (B) | SCL  | PB6 | 220 Ω series, 4.7 kΩ pull-up to 3V3 |
| **Ring 2** (C) | SDA  | PB7 | 220 Ω series, 4.7 kΩ pull-up to 3V3 |
| **Sleeve** (D) | GND  | G | |

This is the plug contact order, counting from the tip. On the bench the bridge answered with
B → PB6 and C → PB7, so no SDA/SCL swap was needed.

TRRS cables are wired straight through, so a jack's contact assignment is the same on
the keyboard, on the Navigator and on the adapter.

### Finding the pinout (reference; already done)

The pinout above was found with a diode test on the unpowered Navigator
(see [findings.md](findings.md)). The original procedure on an ErgoDox EZ ST is kept below.

Only **VCC and GND** have to be right before you power anything. SDA and SCL are both
open-drain with pull-ups, so swapping them can't damage anything; it just doesn't work.
If the scan finds nothing, swap the two wires and try again.

1. Unplug the TRRS cable between the halves. Plug the left half (the one with the MCU)
   into USB.
2. Put a TRRS plug from a spare cable into its jack. Measure at the far end of the cable
   with the Adafruit breakout, or probe the plug's tip, ring 1, ring 2 and sleeve.
3. Use a multimeter in DC volts with black on USB shield/ground, and note each contact:
   * **0 V** with continuity to ground: **GND**
   * a steady **~3.3 V**: either **VCC** or a pulled-up idle SDA/SCL line
4. To tell VCC from SDA/SCL, with USB on, load each "3.3 V" contact through a 1 kΩ
   resistor to GND while measuring. **VCC** stays at ~3.3 V. A pulled-up I2C line
   collapses to well under 1 V, because its pull-up is kΩ-range. This is harmless:
   3.3 mA at most.
5. Optional: a cheap logic analyser on the two I2C contacts while the right half is
   connected. **SCL** is the line with the regular clock bursts.
6. Record the result in the table above and in `docs/TODO.md`.

### Pull-ups

I2C needs pull-ups on SCL and SDA. The STM32's internal ~40 kΩ pull-ups are too weak.
On a ZSA keyboard they sit somewhere on the keyboard side, and possibly also in the
Navigator; this is unknown.

* With the pinout known, measure the unpowered Navigator from its VCC contact to its
  SDA contact. If it reads around 2–10 kΩ, it already has pull-ups.
* Or let the firmware tell you: the `i2c_scan` keymap reports at boot whether each line
  is pulled up (see below).
* If they're missing, fit **4.7 kΩ from SCL to 3V3 and from SDA to 3V3** on the adapter.
* **Bench result:** the adapter has 4.7 kΩ pull-ups fitted (adapter side), and the bridge
  answers at 0x28 with them. Whether the Navigator has its own pull-ups is untested, so keep
  the 4.7 kΩ resistors.

### Safety

* Only plug or unplug TRRS while the adapter is unpowered. TRRS plugs short adjacent
  contacts while they slide in.
* While prototyping, fit 100–200 Ω series resistors in SDA/SCL.

## Bring-up firmware

`KEYMAP=i2c_scan make build flash`, then `qmk console`. Every 2 s it prints:

```
pull-ups at boot: SCL yes, SDA yes
scan: 0x28
Navigator bridge at 0x28: OK
```

The onboard LED (PC13) is lit while the bridge answers. Once it says OK, flash the
`default` keymap.

## Buttons

The Navigator has no buttons. Wire momentary switches from the pin to **GND**. The
firmware enables the internal pull-ups.

| Pin | Default action | Notes |
| --- | --- | --- |
| A0  | Left click (`MS_BTN1`) | The onboard **KEY** button. Holding it while plugging in = bootmagic (jumps to bootloader). |
| B12 | Right click (`MS_BTN2`) | |
| B13 | Middle click (`MS_BTN3`) | |
| B14 | Hold to drag-scroll (`DRAG_SCROLL`) | |
| B15 | Left click (`MS_BTN1`) | Same as KEY. On the standalone base this is the front-left key next to the ball. |

Any momentary switch works; the firmware doesn't care. Base v3 uses **Kailh Choc v1**
(rated about 50M presses) because generic 6×6 tact switches are rated for only 30k–1M,
which heavy clicking can wear out within months. Solder a wire to each of the switch's
two pins: one to the pin above, one to GND.

## BlackPill notes

* USB-C goes to the PC (data + 5 V power). The onboard regulator supplies 3V3 for the
  Navigator; sensor, IR LED and bridge draw tens of mA at most.
* DFU: hold **BOOT0**, tap **NRST**, release BOOT0, and `0483:df11` appears in `lsusb`.
  On a warm board, hold BOOT0 a little longer, or unplug and replug USB while holding it.
* Don't use PA11/PA12 (USB), PA13/PA14 (SWD) or PC13 (LED, used by `i2c_scan`).

## Sources

* Navigator design bundle & compatibility statements: <https://www.zsa.io/navigator>
* Cable topology: <https://www.zsa.io/navigator/trackball>, <https://www.zsa.io/navigator/trackball/getting-started>
* SC18IS606: <https://www.nxp.com/products/SC18IS606>
* PAW3805EK-CJV1 datasheet v1.3 (VDD segments)
