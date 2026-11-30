# Thin wrapper over scripts/. KEYMAP=<name> and QMK_HOME=<path> are honoured.
.PHONY: all setup build flash monitor clean distclean case
all: build
setup:     ; scripts/setup.sh
build:     ; scripts/build.sh
flash:     ; scripts/flash.sh
monitor:   ; scripts/monitor.sh
clean:     ; scripts/clean.sh
distclean: ; scripts/clean.sh --unlink
case:      ; uv run case/adapter_case.py && uv run case/render_preview.py \
             && uv run case/base_v3/navigator_base.py && uv run case/base_v3/render_base_preview.py \
             && uv run case/base_v3/navigator_riser.py && uv run case/base_v3/render_riser_preview.py \
             && uv run case/base_v2/navigator_base.py && uv run case/base_v2/render_base_preview.py \
             && uv run case/base_v1/navigator_base.py && uv run case/base_v1/render_base_preview.py
