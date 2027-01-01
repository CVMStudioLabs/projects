/** @file Episode 006 battery timer. Inputs are sampled by the monitor. */
#ifndef THERMOMETER_POWER_H
#define THERMOMETER_POWER_H
#include <stdint.h>

#define WINDOW_MS 15000u
#define DEBOUNCE_MS 25u

typedef struct {
    uint32_t start, changed;
    int candidate, pressed, cut;
} PowerTimer;

/** Start a fresh interval after boot or while powered by USB. */
static void power_reset(PowerTimer *timer, uint32_t now) {
    timer->start = timer->changed = now;
    timer->candidate = timer->pressed = timer->cut = 0;
}

/** Hold shutdown high until the battery disconnects. Unsigned deltas wrap. */
static int power_update(PowerTimer *timer, uint32_t now, int usb, int down) {
    if (usb) {
        power_reset(timer, now);
        return 0;
    }
    if (timer->cut)
        return 1;
    if (down != timer->candidate) {
        timer->candidate = down;
        timer->changed = now;
    }
    if (timer->pressed != down && now - timer->changed >= DEBOUNCE_MS) {
        timer->pressed = down;
        if (down)
            timer->start = now;
    }
    if (!down && !timer->pressed && now - timer->start >= WINDOW_MS)
        timer->cut = 1;
    return timer->cut;
}
#endif
