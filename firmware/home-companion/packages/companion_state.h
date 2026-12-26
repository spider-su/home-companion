#pragma once

#include <cstdint>

namespace companion {

constexpr int page_count = 9;
constexpr int alerts_page = 6;
constexpr int settings_page = 8;
constexpr const char *pages[page_count] = {"Home", "Smart Home", "Energy", "Infrastructure",
                                          "Media", "Investory", "Family & Alerts", "Assist", "Settings"};

constexpr int next_page(int current, int direction) {
  return (current + direction + page_count) % page_count;
}

constexpr int page_for_alert(int current, bool critical) { return critical ? alerts_page : current; }

constexpr int swipe_direction(int dx, int dy) {
  const int horizontal = dx < 0 ? -dx : dx;
  const int vertical = dy < 0 ? -dy : dy;
  return horizontal >= 60 && horizontal > vertical ? (dx < 0 ? 1 : -1) : 0;
}

constexpr bool touch_click_allowed(bool wake, int dx, int dy) {
  return !wake && dx > -25 && dx < 25 && dy > -25 && dy < 25;
}

constexpr int step_setting(int current, int direction, int minimum, int maximum) {
  const int next = current + direction * 5;
  return next < minimum ? minimum : next > maximum ? maximum : next;
}

enum class DisplayLevel { Active, Dimmed, Off };

constexpr DisplayLevel display_level(uint32_t age, uint32_t timeout) {
  if (age >= timeout)
    return DisplayLevel::Off;
  if (timeout > 10000 && age >= timeout - 10000)
    return DisplayLevel::Dimmed;
  return DisplayLevel::Active;
}

constexpr uint32_t elapsed(uint32_t now, uint32_t then) { return now - then; }

class RestartConfirmation {
 public:
  void arm(uint32_t now) {
    armed_ = true;
    since_ = now;
  }
  void cancel() { armed_ = false; }
  bool pending(uint32_t now) const { return armed_ && elapsed(now, since_) < 10000; }
  bool confirm(uint32_t now) {
    const bool accepted = pending(now);
    cancel();
    return accepted;
  }

 private:
  bool armed_{false};
  uint32_t since_{0};
};

inline RestartConfirmation &restart_confirmation() {
  static RestartConfirmation state;
  return state;
}

enum class Reading { Offline, Missing, Unavailable, Stale, Fresh };

constexpr Reading reading_state(bool connected, bool received, bool valid, uint32_t age, uint32_t ttl) {
  if (!connected)
    return Reading::Offline;
  if (!received)
    return Reading::Missing;
  if (!valid)
    return Reading::Unavailable;
  return age > ttl ? Reading::Stale : Reading::Fresh;
}

constexpr int battery_percent(uint8_t status, uint8_t capacity) {
  return (status & 0x08) != 0 && capacity <= 100 ? capacity : -1;
}

constexpr bool charging(uint8_t status) { return (status & 0x07) <= 3; }

}  // namespace companion
