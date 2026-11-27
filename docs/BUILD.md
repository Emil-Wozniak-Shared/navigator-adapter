# Build & flash

## Prerequisites (Arch)

```sh
sudo pacman -S qmk arm-none-eabi-gcc arm-none-eabi-newlib dfu-util git
qmk setup            # clones qmk_firmware to ~/qmk_firmware (or set QMK_HOME)
```

To flash without root, QMK's udev rules must be installed. `qmk setup` offers this;
otherwise copy `~/qmk_firmware/util/udev/50-qmk.rules` to `/etc/udev/rules.d/`.

## Commands

| Command | What it does |
| --- | --- |
| `make setup` | Checks tools, clones `zsa/qmk_modules` into `$QMK_HOME/modules/zsa` at the pinned commit, applies `patches/zsa_qmk_modules/*.patch`, links `firmware/navigator_adapter` → `$QMK_HOME/keyboards/handwired/navigator_adapter`, adds the `keyboards/zsa/common/keycode_aliases.h` shim. Idempotent. |
| `make build` | `qmk compile -kb handwired/navigator_adapter -km default`; copies the result to `build/navigator_adapter_default.bin`. |
| `make flash` | Flashes `build/*.bin` with `dfu-util` at `0x08000000` (board must be in DFU). |
| `make monitor` | Shows the USB device and kernel HID lines, then `libinput debug-events`. |
| `make clean` | Removes build outputs. |
| `make distclean` | Also removes everything setup added to the QMK tree. |

Variables: `KEYMAP=<name>` (default `default`), `QMK_HOME=<path>`,
`ZSA_MODULES_REF=<commit>` (overrides the pin, which may break the patches).

## First flash

1. `make setup && make build`
2. Connect the BlackPill over USB-C. Hold **BOOT0**, tap **NRST**, release BOOT0.
3. `lsusb | grep 0483:df11` should show the STM32 bootloader.
4. `make flash`. The board resets into the firmware and shows up as `feed:4e41`.

Later flashes: hold the onboard KEY (A0) while plugging in (bootmagic), or use
BOOT0+NRST as above.

## What setup changes outside this repo

Everything is inside `$QMK_HOME`, and `make distclean` undoes it:

* `modules/zsa/`: git checkout of ZSA's modules (patched, so it is a dirty working tree)
* `keyboards/handwired/navigator_adapter` → symlink to `firmware/navigator_adapter`
* `keyboards/zsa/common/keycode_aliases.h` → symlink to `modules/zsa/defaults/keycode_aliases.h`

`qmk git-submodule` and `git pull` in `$QMK_HOME` leave these alone. A `git clean -fdx`
there would delete them; just re-run `make setup`.

## Updating the ZSA modules

1. Find a new commit: `git ls-remote https://github.com/zsa/qmk_modules HEAD`.
2. `ZSA_MODULES_REF=<sha> make setup build`. If a patch no longer applies, fix it in
   `$QMK_HOME/modules/zsa` and regenerate it with `git -C $QMK_HOME/modules/zsa diff > patches/zsa_qmk_modules/0001-….patch`.
3. Update the pin in `scripts/common.sh`.
