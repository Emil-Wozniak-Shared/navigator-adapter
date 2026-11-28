# Bring-up findings (2026-11-28)

Measurements and conclusions from the first hardware bring-up session.
Polish version: [ustalenia.md](ustalenia.md).

> [!NOTE]
> **Update (later 2026-11-28): resolved.** Adapter rewired (A → 3V3, D → G, B → 220 Ω → B6,
> C → 220 Ω → B7, 4.7 kΩ pull-ups to 3V3). Without the Navigator: A = 3.3 V, B/C = 3.3 V,
> D = 0 V, `pull-ups at boot: SCL yes, SDA yes`. With it: `scan: 0x28`,
> `Navigator bridge at 0x28: OK`. So B = SCL, C = SDA. The sections below are historical.

**Status: Navigator pinout determined by diode test. Adapter is currently wired WRONG and
must be rewired before the Navigator is connected.**

## 1. Navigator TRRS pinout (diode test, unpowered)

Setup: TRRS cable plugged into the Navigator only; free plug probed directly.
Multimeter: Habotest HT116 in diode mode (AUTO/FUNC until ▶| is lit; black lead in COM).

Plug parts, counted from the tip:

```
 [A] tip | [B] ring 1 | [C] ring 2 | [D] sleeve (longest, next to the plastic)
```

![TRRS plug: A tip = VCC 3.3 V, B ring 1 = SCL, C ring 2 = SDA, D sleeve = GND](trrs_plug.svg)

| Red probe | Black probe | Reading |
|---|---|---|
| D | A | 0.47 V |
| D | B | 0.59 V |
| D | C | 0.59 V |
| A | D | 1.3 V |
| B | D | 1.9 V |
| C | D | 1.9 V |

Interpretation:

| Plug part | Signal | Why |
|---|---|---|
| **D** (sleeve) | **GND** | Conducts towards every other contact (chip ESD diodes to ground) |
| **A** (tip) | **VCC 3.3 V** | Lowest reverse drop (1.3 V): the chip supply path itself |
| **B** (ring 1) | **I2C** (SDA or SCL) | B and C identical; reverse 1.9 V ≈ VCC path + one diode (~0.6 V) |
| **C** (ring 2) | **I2C** (SDA or SCL) | as above |

SDA vs SCL is not determined. Both lines are open-drain, so swapping B6/B7 is harmless:
if the scan finds nothing, swap them.

## 2. Adapter: current state (WRONG)

| Adafruit 5764 pad | Currently wired to | Problem |
|---|---|---|
| Sleeve | G | OK |
| Ring | 3V3 (direct) | Ring is probably **C = I2C line**. 3.3 V would back-power the Navigator through an ESD diode |
| Left | 220 Ω → B7 | Left is probably **A = VCC** |
| Right | 220 Ω → B6 | OK (I2C) |

> [!CAUTION]
> **Do not connect the Navigator in this state.**

Other observations:

* With 4.7 kΩ pull-ups to 3V3 fitted, Left/Right read 3.3 V; without them they float at
  ~1.1 V (open-drain, no pull, as expected).
* `i2c_scan` reported `pull-ups at boot: SCL NO, SDA NO` even while Left/Right read 3.3 V
  with the 4.7 kΩ fitted. That points at a broken contact between the pads/resistor node
  and the STM32 pins B6/B7 on the breadboard. Re-check by measuring voltage directly on
  the B6/B7 header pins.
* All earlier `scan: nothing` results were taken with the TRRS cable plugged into the
  breakout only (no Navigator on the other end), so they say nothing about the Navigator.
* The 4.7 kΩ pull-ups are currently removed.
* Series resistors are 220 Ω instead of 150 Ω (fine: ~0.15 V extra low level with 4.7 kΩ).

## 3. Next steps

1. **Verify the pad mapping by continuity** (expected, not yet confirmed:
   A = Left, B = Right, C = Ring, D = Sleeve). Plug one end of the cable into the
   breakout, beep each plug part A/B/C/D against the pads.
2. **Rewire (USB unplugged):**

   | Pad (plug part) | BlackPill |
   |---|---|
   | A (VCC) | **3V3**, direct, no resistor |
   | D (GND) | **G** |
   | B (I2C) | 220 Ω → **B6** |
   | C (I2C) | 220 Ω → **B7** |

3. **Check without the Navigator:** USB on, pad A ≈ 3.3 V, pad D = 0 V.
4. **Connect the Navigator** (USB unplugged), then USB on, `qmk console` with `i2c_scan`
   already flashed. Expect `scan: 0x28` and LED C13 on.
   * `pull-ups at boot: NO, NO` → fit 4.7 kΩ from B6→3V3 and B7→3V3.
   * pull-ups `yes` but `scan: nothing` → swap B6/B7.
5. Once it works, copy the confirmed pinout into `docs/WIRING.md`, `docs/wiring.svg`,
   `docs/TODO.md` and `AGENTS.md`.
