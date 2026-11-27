#!/usr/bin/env bash
# Compile the firmware. Usage: scripts/build.sh [extra qmk compile args]
source "$(dirname "$0")/common.sh"

[[ -L "$KB_LINK" ]] || die "$KB_LINK not linked; run scripts/setup.sh first"

log "Compiling $KB_NAME:$KEYMAP"
qmk compile -kb "$KB_NAME" -km "$KEYMAP" "$@"

mkdir -p "$BUILD_DIR"
out="$QMK_HOME/handwired_navigator_adapter_${KEYMAP}.bin"
[[ -f "$out" ]] || die "expected output $out not found"
cp "$out" "$FW_BIN"
log "Firmware: $FW_BIN ($(stat -c %s "$FW_BIN") bytes)"
