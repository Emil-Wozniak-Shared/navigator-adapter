#!/usr/bin/env bash
# Shared settings for the navigator-adapter scripts. Source, don't execute.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# QMK checkout: $QMK_HOME, else `qmk config user.qmk_home`, else ~/qmk_firmware.
if [[ -z "${QMK_HOME:-}" ]]; then
    QMK_HOME="$(qmk config -ro user.qmk_home 2>/dev/null | sed -n 's/^[Uu]ser\.qmk_home=\([^ ]*\).*/\1/p')"
    [[ -z "$QMK_HOME" || "$QMK_HOME" == "None" ]] && QMK_HOME="$HOME/qmk_firmware"
fi
export QMK_HOME

# ZSA community modules (Navigator driver lives here, not in upstream QMK).
ZSA_MODULES_URL="${ZSA_MODULES_URL:-https://github.com/zsa/qmk_modules}"
ZSA_MODULES_REF="${ZSA_MODULES_REF:-2cea6b811338cc2e188c74d71f0557afd142f7fe}" # 2026-11-25
# Cloned *inside* QMK: qmk resolves module paths and ignores ones outside its tree,
# so a symlink to a checkout elsewhere is not found.
ZSA_MODULES_DIR="$QMK_HOME/modules/zsa"

# Where our keyboard definition is linked inside the QMK tree.
KB_SRC="$REPO_ROOT/firmware/navigator_adapter"
KB_NAME="handwired/navigator_adapter"
KB_LINK="$QMK_HOME/keyboards/$KB_NAME"
KEYMAP="${KEYMAP:-default}"

BUILD_DIR="$REPO_ROOT/build"
FW_BIN="$BUILD_DIR/navigator_adapter_${KEYMAP}.bin"

log()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33mwarn:\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }
