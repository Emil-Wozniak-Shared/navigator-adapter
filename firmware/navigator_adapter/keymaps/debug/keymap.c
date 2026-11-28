// SPDX-License-Identifier: GPL-2.0-or-later
//
// debug: the default keymap plus console diagnostics for the Navigator driver.
//
// Every second it prints the busdev supervisor state of the trackball and reads the
// sensor's product ID (0x00, expect 0x31) and orientation (0x19, expect 0x30) through the
// SC18IS606 bridge. busdev itself prints every state change ("busdev: nav_trackball a->b
// reason r"), and the first/last transition is repeated in every status line.
// It also prints the SCL/SDA pin levels and a plain ping of 0x28. Every non-zero mouse
// report is printed too.
//
// busdev states: 0 ABSENT, 1 SETTLING, 2 CONFIGURING, 3 VERIFYING, 4 UP.
// Reasons: 1 PROBE_ACK, 2 NAK, 3 TIMEOUT, 4 BUS_DEAD, 5 INIT_FAILED, 6 VERIFY_MISMATCH,
//          7 VERIFY_OK, 9 BAD_ID (see modules/zsa/busdev/busdev.h).
#include QMK_KEYBOARD_H
#include "i2c_master.h"
#include "busdev.h"

// From zsa/navigator_trackball (not in its header).
i2c_status_t   sci18is606_spi_tx(uint8_t *data, uint8_t length, bool read);
extern uint8_t has_motion;

#define NAV_DEV 0 // the trackball is the only busdev device, so it gets id 0

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [0] = LAYOUT(MS_BTN1, MS_BTN2, MS_BTN3, DRAG_SCROLL, MS_BTN1)
};

static uint32_t last_status;
static uint32_t reports;

// busdev transitions, kept so the ones before the console attaches are not lost.
static uint16_t tr_count;
static uint8_t  tr_old, tr_new, tr_reason;
static uint8_t  first_old, first_new, first_reason;

void busdev_on_transition(busdev_id_t id, busdev_state_t old_state, busdev_state_t new_state, uint8_t reason) {
    if (tr_count == 0) {
        first_old = old_state; first_new = new_state; first_reason = reason;
    }
    tr_count++;
    tr_old = old_state; tr_new = new_state; tr_reason = reason;
    uprintf("busdev: id %u %u->%u reason 0x%02X\n", id, (uint8_t)old_state, (uint8_t)new_state, reason);
}

void keyboard_post_init_user(void) {
    debug_enable = true;
}

static void read_reg(uint8_t reg, const char *name) {
    uint8_t      buf[3] = {0x01, reg, 0x00};
    i2c_status_t st     = sci18is606_spi_tx(buf, 3, true);
    if (st == I2C_STATUS_SUCCESS) {
        uprintf(" %s=0x%02X", name, buf[1]);
    } else {
        uprintf(" %s=ERR(%d)", name, st);
    }
}

void housekeeping_task_user(void) {
    if (timer_elapsed32(last_status) < 1000) return;
    last_status = timer_read32();

    uprintf("nav: state=%u addr=0x%02X timeouts=%u reports=%lu",
            (uint8_t)busdev_state(NAV_DEV), busdev_addr(NAV_DEV), busdev_bus_timeout_streak(), reports);
    read_reg(0x00, "id");
    read_reg(0x19, "orient");
    uprintf("\n");
    // Pin levels as seen right now (idle bus: both 1) and a plain ping like i2c_scan.
    i2c_status_t ping = i2c_ping_address(0x50, 5);
    uprintf("     pins SCL=%d SDA=%d ping0x28=%d | transitions=%u first %u->%u r0x%02X last %u->%u r0x%02X\n",
            (int)gpio_read_pin(I2C1_SCL_PIN), (int)gpio_read_pin(I2C1_SDA_PIN), ping,
            tr_count, first_old, first_new, first_reason, tr_old, tr_new, tr_reason);
}

report_mouse_t pointing_device_task_user(report_mouse_t r) {
    if (r.x || r.y || r.h || r.v) {
        reports++;
        uprintf("move x=%d y=%d h=%d v=%d\n", r.x, r.y, r.h, r.v);
    }
    return r;
}
