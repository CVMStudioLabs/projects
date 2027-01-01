/** @file Exercise battery cutoff without actuating any real GPIO. */
#include <assert.h>
#include "../006-power-management/firmware/power.h"

/** Test startup, button chatter, retrigger, held key, USB and clock wrap. */
int main(void) {
    PowerTimer t;
    power_reset(&t, 3000);
    assert(!power_update(&t, 17999, 0, 0));
    assert(power_update(&t, 18000, 0, 0));
    assert(power_update(&t, 18001, 0, 1));
    assert(!power_update(&t, 20000, 1, 0));
    assert(!power_update(&t, 50000, 1, 0));
    assert(!power_update(&t, 64999, 0, 1));
    assert(power_update(&t, 65002, 0, 0));

    power_reset(&t, 0);
    assert(!power_update(&t, 14980, 0, 1));
    assert(!power_update(&t, 15030, 0, 1));
    assert(!power_update(&t, 15100, 0, 0));
    assert(!power_update(&t, 15150, 0, 0));
    assert(!power_update(&t, 30029, 0, 0));
    assert(power_update(&t, 30030, 0, 0));

    power_reset(&t, 0);
    assert(!power_update(&t, 20, 0, 1));
    assert(!power_update(&t, 70, 0, 1));
    assert(!power_update(&t, 30000, 0, 1));
    assert(!power_update(&t, 30050, 0, 0));
    assert(power_update(&t, 30100, 0, 0));

    power_reset(&t, UINT32_MAX - 99);
    assert(!power_update(&t, 14899, 0, 0));
    assert(power_update(&t, 14900, 0, 0));
    return 0;
}
