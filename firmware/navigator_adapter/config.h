// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

/* I2C1 on the BlackPill: PB6 = SCL, PB7 = SDA (QMK defaults, stated explicitly). */
#define I2C_DRIVER I2CD1
#define I2C1_SCL_PIN B6
#define I2C1_SDA_PIN B7

/*
 * Bus speed. The Navigator's bridge (NXP SC18IS606) supports up to 400 kHz, but the
 * TRRS cable is long and unshielded: start at 100 kHz, raise later if stable.
 * TODO(verify): confirm what ZSA keyboards run the bus at.
 */
#define I2C1_CLOCK_SPEED 100000
#define I2C1_DUTY_CYCLE STD_DUTY_CYCLE

/*
 * Navigator tuning (see vendor/zsa_qmk_modules/navigator_trackball/navigator*.h).
 * Rotation depends on how the ball sits on the desk; adjust after first test.
 */
// #define NAVIGATOR_TRACKBALL_ROTATION 0
// #define NAVIGATOR_TRACKBALL_CPI 40
// #define NAVIGATOR_SCROLL_DIVIDER 10

/* Run the pointing task every 1 ms; motion itself is polled every 7 ms by the driver. */
#define POINTING_DEVICE_TASK_THROTTLE_MS 1
