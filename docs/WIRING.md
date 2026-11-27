# Wiring

> **Status: provisional.** The TRRS pin assignment and the Navigator supply voltage are
> **not verified yet**. Get them from ZSA's Navigator design specs bundle, or measure
> them on a ZSA keyboard's TRRS jack, before connecting power. Until then, wire only
> the BlackPill side and leave the Navigator unplugged.

## Adapter: TRRS breakout → BlackPill

| TRRS contact (Adafruit 5764 pad) | Signal | BlackPill pin | Notes |
| --- | --- | --- | --- |
| Tip (T)       | **TBD** (SCL?) | PB6 | I2C1 SCL. PB6 is 5 V-tolerant (FT) per the F411 datasheet; check that. |
| Ring 1 (R1)   | **TBD** (SDA?) | PB7 | I2C1 SDA. PB7 is FT. |
| Ring 2 (R2)   | **TBD** (VCC?) | 3V3 *or* 5V | Depends on the Navigator supply voltage. 3V3 is the safe guess for SC18IS606/PAW3805EK; confirm it. |
| Sleeve (S)    | **TBD** (GND?) | GND | |

Fill in this table and the [TODO](TODO.md) items once the pinout is confirmed. Then
remove the "provisional" banner.

### Pull-ups

I2C needs pull-ups on SCL and SDA. The STM32's internal pull-ups (~40 kΩ) are too weak.

* Plan: **4.7 kΩ from SCL to 3V3 and from SDA to 3V3** on the adapter.
* Check first whether the Navigator already has pull-ups. Measure the resistance from
  SDA/SCL to VCC on an unpowered Navigator. If it reads around 2–10 kΩ, it already has
  them, so leave ours out or use larger values.
* Pull up to **3V3**, not 5 V, even if the Navigator runs on 5 V. Only do this if its
  inputs accept 3.3 V logic high, which is to be verified.

### Safety

* Only plug or unplug TRRS while the adapter is unpowered. TRRS plugs short adjacent
  contacts while they slide in, which can briefly connect VCC to a data line.
* Fit a 100–200 Ω series resistor on SDA/SCL while prototyping. It limits current if
  the pinout guess is wrong.

## Buttons

The Navigator has no buttons. Wire momentary switches from the pin to **GND**. The
firmware enables the internal pull-ups.

| Pin | Default action | Notes |
| --- | --- | --- |
| A0  | Left click (`MS_BTN1`) | The onboard **KEY** button. Works with no extra parts. Holding it while plugging in = bootmagic (jumps to bootloader). |
| B12 | Right click (`MS_BTN2`) | |
| B13 | Middle click (`MS_BTN3`) | |
| B14 | Hold to drag-scroll (`DRAG_SCROLL`) | |

## BlackPill notes

* USB-C goes to the PC (data + 5 V power).
* DFU: hold **BOOT0**, tap **NRST**, release BOOT0, and `0483:df11` appears in `lsusb`.
  On some v3.1 boards the ROM DFU is flaky on a warm board. If it isn't detected, keep
  BOOT0 held a little longer, or unplug and replug USB while holding BOOT0.
* Don't use PA11/PA12 (USB) or PA13/PA14 (SWD).
