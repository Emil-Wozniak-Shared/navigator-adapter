#!/usr/bin/env bash
# Flash via STM32 ROM DFU. Put the BlackPill in DFU first:
#   hold BOOT0, tap NRST, release BOOT0  (lsusb shows 0483:df11)
source "$(dirname "$0")/common.sh"

[[ -f "$FW_BIN" ]] || die "$FW_BIN missing; run scripts/build.sh first"

if ! dfu-util -l 2>/dev/null | grep -q '0483:df11'; then
    die "no STM32 DFU device (0483:df11). Hold BOOT0, tap NRST, release BOOT0, retry."
fi

log "Flashing $FW_BIN"
# :leave makes the ROM bootloader jump to the new firmware after writing.
dfu-util -a 0 -d 0483:df11 -s 0x08000000:leave -D "$FW_BIN"
log "Done. Check: lsusb | grep -i feed:4e41 ; scripts/monitor.sh"
