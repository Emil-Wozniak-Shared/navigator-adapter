// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

/*
 * The Navigator has no buttons of its own (clicks normally come from the keyboard),
 * so the adapter offers up to five direct-wired buttons (pin -> button -> GND):
 *   A0  onboard KEY button  -> left click (also bootmagic: hold while plugging in)
 *   B12 external button     -> right click
 *   B13 external button     -> middle click
 *   B14 external button     -> hold to drag-scroll (NV_DSCR from zsa/defaults)
 *   B15 external button     -> left click (the one next to the ball on the standalone base)
 */
const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [0] = LAYOUT(MS_BTN1, MS_BTN2, MS_BTN3, DRAG_SCROLL, MS_BTN1)
};
