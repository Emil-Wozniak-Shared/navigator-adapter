# Thin wrapper over scripts/. KEYMAP=<name> and QMK_HOME=<path> are honoured.
.PHONY: all setup build flash monitor clean distclean
all: build
setup:     ; scripts/setup.sh
build:     ; scripts/build.sh
flash:     ; scripts/flash.sh
monitor:   ; scripts/monitor.sh
clean:     ; scripts/clean.sh
distclean: ; scripts/clean.sh --unlink
