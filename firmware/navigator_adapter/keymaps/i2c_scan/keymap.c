// SPDX-License-Identifier: GPL-2.0-or-later
//
// i2c_scan: bring-up firmware for the adapter. It doesn't load the Navigator driver.
//
//  1. At boot it checks for pull-ups: SCL/SDA are read with the internal ~40k pull-DOWN.
//     A line that reads high has an external pull-up (adapter or Navigator) of a few kΩ.
//  2. Every 2 s it pings every 7-bit address 0x08..0x77 and prints the ones that ACK.
//     The Navigator's SC18IS606 bridge should answer at 0x28 (QMK 8-bit 0x50).
//  3. The onboard LED (PC13, active low) is lit while 0x28 answers.
//
// Watch the output with `qmk console`. If nothing ACKs but the pull-ups look fine, swap
// SDA and SCL. Both are open-drain, so swapping them is harmless.
#include QMK_KEYBOARD_H
#include "i2c_master.h"

#define NAV_BRIDGE_ADDR7 0x28
#define LED_PIN C13
#define SCAN_INTERVAL_MS 2000

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [0] = LAYOUT(MS_BTN1, MS_BTN2, MS_BTN3, KC_NO, MS_BTN1)
};

static bool     scl_pulled_up, sda_pulled_up;
static uint32_t last_scan;

void keyboard_pre_init_user(void) {
    gpio_set_pin_input_low(I2C1_SCL_PIN);
    gpio_set_pin_input_low(I2C1_SDA_PIN);
    wait_ms(5);
    scl_pulled_up = gpio_read_pin(I2C1_SCL_PIN);
    sda_pulled_up = gpio_read_pin(I2C1_SDA_PIN);

    gpio_set_pin_output(LED_PIN);
    gpio_write_pin_high(LED_PIN); // off
    i2c_init();
}

void keyboard_post_init_user(void) {
    debug_enable = true;
}

void housekeeping_task_user(void) {
    if (timer_elapsed32(last_scan) < SCAN_INTERVAL_MS) return;
    last_scan = timer_read32();

    uprintf("pull-ups at boot: SCL %s, SDA %s\n", scl_pulled_up ? "yes" : "NO", sda_pulled_up ? "yes" : "NO");
    uprintf("scan:");
    uint8_t found = 0;
    bool    nav   = false;
    for (uint8_t a = 0x08; a <= 0x77; a++) {
        if (i2c_ping_address(a << 1, 5) == I2C_STATUS_SUCCESS) {
            uprintf(" 0x%02X", a);
            found++;
            if (a == NAV_BRIDGE_ADDR7) nav = true;
        }
    }
    uprintf(found ? "\n" : " nothing\n");
    uprintf(nav ? "Navigator bridge at 0x28: OK\n" : "Navigator bridge at 0x28: not found\n");
    gpio_write_pin(LED_PIN, !nav); // active low
}
