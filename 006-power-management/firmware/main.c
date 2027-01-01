/** @file USB CDC monitor. A plain terminal and MON1 share one connection. */
#include "endpoint.h"
#include "io.h"
#include "pico/stdio_usb.h"
#include "pico/stdlib.h"
#include "session.h"
#include "power.h"
#include "pico/binary_info.h"
bi_decl(bi_program_feature("Episode 006 latch GP14/GP15"));

#define CUT 14
#define KEY_N 15

/** Reserve GP14 and GP15 for the Rev D latch on a non-wireless Pico 2. */
static void power_init(void) {
  gpio_init(CUT);
  gpio_put(CUT, 0);
  gpio_set_dir(CUT, GPIO_OUT);
  gpio_init(KEY_N);
  gpio_pull_up(KEY_N);
  gpio_init(PICO_VBUS_PIN);
  gpio_disable_pulls(PICO_VBUS_PIN);
}
/** DBG1 owns CDC until quit or disconnect. Keep binary bytes untranslated. */
int debug_read(void *context) {
  (void)context;
  while (stdio_usb_connected()) {
    int c = getchar_timeout_us(10000);
    if (c >= 0)
      return c;
  }
  return -1;
}
static char pending[256];
static unsigned used;
int debug_write(int c, void *context) {
  pending[used++] = (char)c;
  return used == sizeof pending ? debug_flush(context) : 0;
}
int debug_flush(void *context) {
  (void)context;
  if (used && stdio_usb_connected())
    stdio_put_string(pending, used, false, false);
  used = 0;
  stdio_flush();
  return stdio_usb_connected() ? 0 : -1;
}

/** During a guest delay the host only sends data to abort the session.
 * Keep the host's receive timeout bounded even for multi-second delays. */
int debug_wait(void *context) {
  Word last;
  if (!delay_pending())
    return 0;
  last = io_millis();
  while (delay_pending()) {
    if (!stdio_usb_connected() || getchar_timeout_us(0) >= 0)
      return -1;
    if (io_millis() - last >= 500) {
      if (debug_write('D', context) < 0 || debug_flush(context) < 0)
        return -1;
      last = io_millis();
    }
    delay_idle(1);
  }
  return 0;
}

/** Run the battery timer independently of application success or failure. */
int main(void) {
  PowerTimer timer;
  int connected = 0;
  power_init();
  stdio_init_all();
  board_init();
  store_open(NULL, &store);
  if (store.boot) {
    absolute_time_t until = make_timeout_time_ms(3000);
    while (!stdio_usb_connected() && !time_reached(until))
      tight_loop_contents();
    if (!stdio_usb_connected())
      start_guest(store.slots[store.boot - 1].name);
  }
  power_reset(&timer, io_millis());
  for (;;) {
    int received = 0;
    gpio_put(CUT, power_update(&timer, io_millis(), gpio_get(PICO_VBUS_PIN),
                               !gpio_get(KEY_N)));
    if (stdio_usb_connected()) {
      int i;
      connected = 1;
      for (i = 0; i < 64; ++i) {
        int c = getchar_timeout_us(0);
        if (c < 0)
          break;
        received = 1;
        endpoint_feed(c);
        if (c == '\n' || c == '\r') {
          stdio_flush();
          break;
        }
      }
    } else if (connected) {
      connected = 0;
      endpoint_disconnect();
    }
    tick();
    /* Drain queued input before waiting, especially multi-packet writes. */
    if (!received)
      delay_idle(connected);
  }
}
