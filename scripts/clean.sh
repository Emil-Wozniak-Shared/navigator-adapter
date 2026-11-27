#!/usr/bin/env bash
# Remove build outputs; with --unlink also undo what setup.sh added to the QMK tree.
source "$(dirname "$0")/common.sh"

rm -rf "$BUILD_DIR" "$QMK_HOME/.build/handwired_navigator_adapter_"*
log "removed build outputs"

if [[ "${1:-}" == "--unlink" ]]; then
    for l in "$KB_LINK" "$QMK_HOME/keyboards/zsa/common/keycode_aliases.h"; do
        [[ -L "$l" ]] && rm "$l" && log "unlinked $l"
    done
    rmdir "$QMK_HOME/keyboards/zsa/common" 2>/dev/null || true
    if [[ "$(git -C "$ZSA_MODULES_DIR" remote get-url origin 2>/dev/null)" == "$ZSA_MODULES_URL" ]]; then
        rm -rf "$ZSA_MODULES_DIR" && log "removed $ZSA_MODULES_DIR"
    fi
fi
