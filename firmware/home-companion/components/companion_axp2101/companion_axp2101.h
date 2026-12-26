#pragma once

#include "companion_state.h"
#include "esphome/components/i2c/i2c.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/core/component.h"
#include "esphome/core/log.h"

namespace esphome::companion_axp2101 {

class Battery : public PollingComponent, public i2c::I2CDevice {
 public:
  void set_level(sensor::Sensor *sensor) { level_ = sensor; }
  void set_charge(text_sensor::TextSensor *sensor) { charge_ = sensor; }

  void update() override {
    uint8_t status[2]{};
    if (this->read_register(0x00, status, sizeof(status)) != i2c::ERROR_OK) {
      ESP_LOGW("companion.axp2101", "Cannot read battery status");
      this->status_set_warning();
      this->level_->publish_state(NAN);
      this->charge_->publish_state("Unavailable");
      return;
    }

    uint8_t capacity = 0xff;
    const bool present = (status[0] & 0x08) != 0;
    if (present && this->read_register(0xA4, &capacity, 1) != i2c::ERROR_OK) {
      ESP_LOGW("companion.axp2101", "Cannot read battery state of charge");
      this->status_set_warning();
    } else {
      this->status_clear_warning();
    }
    const int percent = companion::battery_percent(status[0], capacity);
    this->level_->publish_state(percent < 0 ? NAN : float(percent));
    const auto charge_state = status[1] & 0x07;
    this->charge_->publish_state(!present ? "No battery" :
                                 companion::charging(charge_state) ? "Charging" :
                                 charge_state == 4 ? "Full" :
                                 charge_state == 5 ? "Not charging" : "Unknown");
  }

 protected:
  sensor::Sensor *level_{nullptr};
  text_sensor::TextSensor *charge_{nullptr};
};

}  // namespace esphome::companion_axp2101
