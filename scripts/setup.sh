#!/usr/bin/env bash
# One-time (idempotent) setup: check tools, fetch ZSA modules, link everything into QMK.
source "$(dirname "$0")/common.sh"

log "Checking tools"
missing=()
for t in qmk arm-none-eabi-gcc dfu-util git; do
    command -v "$t" >/dev/null || missing+=("$t")
done
if ((${#missing[@]})); then
    die "missing: ${missing[*]}  (Arch: sudo pacman -S qmk arm-none-eabi-gcc arm-none-eabi-newlib dfu-util git)"
fi
[[ -d "$QMK_HOME/quantum" ]] || die "QMK not found at $QMK_HOME (run 'qmk setup' or set QMK_HOME)"
log "QMK_HOME=$QMK_HOME ($(git -C "$QMK_HOME" log -1 --format='%h %cs' 2>/dev/null || echo '?'))"

log "Fetching ZSA qmk_modules @ ${ZSA_MODULES_REF:0:12}"
if [[ -L "$ZSA_MODULES_DIR" ]]; then
    rm "$ZSA_MODULES_DIR"   # left over from an older symlink-based setup
fi
if [[ ! -d "$ZSA_MODULES_DIR/.git" ]]; then
    [[ -e "$ZSA_MODULES_DIR" ]] && die "$ZSA_MODULES_DIR exists but is not a git checkout"
    git clone --quiet "$ZSA_MODULES_URL" "$ZSA_MODULES_DIR"
fi
git -C "$ZSA_MODULES_DIR" fetch --quiet origin
# Reset to the pinned ref (discards local edits in this checkout), then apply our
# compatibility patches for upstream QMK from patches/zsa_qmk_modules/.
git -C "$ZSA_MODULES_DIR" -c advice.detachedHead=false checkout --quiet --force "$ZSA_MODULES_REF"
git -C "$ZSA_MODULES_DIR" clean --quiet -fd
shopt -s nullglob
for p in "$REPO_ROOT"/patches/zsa_qmk_modules/*.patch; do
    git -C "$ZSA_MODULES_DIR" apply "$p" || die "patch failed: $p (pinned ref changed?)"
    log "applied $(basename "$p")"
done

# link <target> <link>: create a symlink, refuse to clobber a real file/dir.
link() {
    local target="$1" linkpath="$2"
    if [[ -L "$linkpath" ]]; then
        ln -sfn "$target" "$linkpath"
    elif [[ -e "$linkpath" ]]; then
        die "$linkpath exists and is not a symlink; remove it or move it aside"
    else
        mkdir -p "$(dirname "$linkpath")"
        ln -s "$target" "$linkpath"
    fi
    log "linked $linkpath -> $target"
}

# zsa/defaults adds keyboards/zsa/common/keycode_aliases.h to POST_CONFIG_H, a path
# that exists only in ZSA's QMK fork. Provide it from the module itself.
link "$ZSA_MODULES_DIR/defaults/keycode_aliases.h" \
     "$QMK_HOME/keyboards/zsa/common/keycode_aliases.h"

link "$KB_SRC" "$KB_LINK"

log "Setup done. Next: make build"
