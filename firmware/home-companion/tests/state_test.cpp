#include "../packages/companion_state.h"

#include <cassert>
#include <limits>

int main() {
  using namespace companion;
  assert(next_page(0, -1) == 8);
  assert(next_page(8, 1) == 0);
  assert(swipe_direction(85, 20) == -1);
  assert(swipe_direction(-85, 20) == 1);
  assert(swipe_direction(85, 95) == 0);
  assert(swipe_direction(24, 0) == 0);
  assert(touch_click_allowed(false, 2, 1));
  assert(!touch_click_allowed(true, 2, 1));
  assert(!touch_click_allowed(false, -70, 3));
  assert(!touch_click_allowed(false, 0, 70));
  assert(step_setting(70, -1, 5, 100) == 65);
  assert(step_setting(5, -1, 5, 100) == 5);
  assert(step_setting(180, 1, 15, 180) == 180);
  RestartConfirmation restart;
  assert(!restart.confirm(100));
  restart.arm(100);
  assert(restart.pending(150));
  assert(restart.confirm(150));
  assert(!restart.confirm(151));
  restart.arm(100);
  assert(!restart.confirm(10100));
  restart.arm(std::numeric_limits<uint32_t>::max() - 4);
  assert(restart.pending(5));
  restart.cancel();
  assert(!restart.confirm(6));
  assert(display_level(19999, 30000) == DisplayLevel::Active);
  assert(display_level(20000, 30000) == DisplayLevel::Dimmed);
  assert(display_level(30000, 30000) == DisplayLevel::Off);
  assert(display_level(500, 1000) == DisplayLevel::Active);
  assert(display_level(1000, 1000) == DisplayLevel::Off);
  assert(elapsed(5, std::numeric_limits<uint32_t>::max() - 4) == 10);
  assert(reading_state(false, true, true, 0, 30) == Reading::Offline);
  assert(reading_state(true, false, false, 0, 30) == Reading::Missing);
  assert(reading_state(true, true, false, 0, 30) == Reading::Unavailable);
  assert(reading_state(true, true, true, 30, 30) == Reading::Fresh);
  assert(reading_state(true, true, true, 31, 30) == Reading::Stale);
  assert(battery_percent(0x08, 64) == 64);
  assert(battery_percent(0x00, 64) == -1);
  assert(battery_percent(0x08, 0xff) == -1);
  assert(charging(0x01));
  assert(charging(0x02));
  assert(!charging(0x04));
  assert(!charging(0x05));
  assert(page_for_alert(8, true) == 6);
  assert(page_for_alert(8, false) == 8);
}
