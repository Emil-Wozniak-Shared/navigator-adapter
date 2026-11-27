#!/usr/bin/env bash
# Show what the adapter is doing on the Linux side.
source "$(dirname "$0")/common.sh"

log "USB device"
lsusb -d feed:4e41 || warn "adapter not enumerated (VID:PID feed:4e41)"

log "Kernel messages (last 20 hid lines)"
journalctl -k -n 200 --no-pager 2>/dev/null | grep -i -E 'hid|feed:4e41|navigator' | tail -20 || true

if command -v libinput >/dev/null; then
    log "Live pointer events (Ctrl-C to stop; may need root or the 'input' group)"
    exec libinput debug-events --show-keycodes
else
    warn "install libinput-tools... on Arch: libinput (provides 'libinput debug-events')"
fi
