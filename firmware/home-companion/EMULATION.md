# ESP32-S3 emulation results

Tested Home Companion **0.1.2** from firmware source imported in
[`3b2b753`](https://github.com/spider-su/home-companion/commit/3b2b753197db48d2901eedff015c75bc0dc5d8b4).
The fixtures were built with ESPHome 2026.12.2 and ESP-IDF 6.1.1 and run
offline in [Espressif QEMU 9.2.2 (`esp-develop-9.2.2-20261109`)](https://github.com/espressif/qemu/releases/tag/esp-develop-9.2.2-20261109).
The merged fixtures used synthetic credentials and were run from copies padded
to 16 MiB with `0xff`. None was flashed to a device.

| Fixture | Observed | Not established |
| --- | --- | --- |
| Standard USB fixture, native USB Serial/JTAG logger | ROM loaded the second-stage bootloader and transferred control. QEMU traced execution at the bootloader (`0x403c8908`) and app entry (`0x40375744`). | ESPHome setup completion. UART silence after ROM handoff is not proof of a hang. |
| Full-profile diagnostic fixture, UART0 logger | In a 75-second trace, `app_main` (`0x4201235c`) and `esphome::Application::setup()` (`0x420137bc`) executed. Two sampled program counters resolved to `spi_hal_usr_is_done`. | Neither the post-setup instruction (`0x4201220a`) nor the main-loop heartbeat appeared. The samples point to a general-purpose SPI wait under emulation; they do not establish a board defect. |
| Headless diagnostic fixture, UART0 logger | Removing the QSPI bus, display, touchscreen, and dependent LVGL/runtime code let setup reach `i2c_new_master_bus` (`0x420859f4`) and then `esp_wifi_init` (`0x4203cbf8`). Wi-Fi, I2C and battery configuration were retained; display callbacks were stubbed. | No execution of `hc_qemu_heartbeat` (`0x4207fd00`) in 75 seconds. Wi-Fi initialization was entered, but its return and the exact stopping point were not established. |

[Espressif's support matrix](https://github.com/espressif/esp-toolchain-docs/tree/main/qemu#supported-features)
lists general-purpose SPI, I2C, Wi-Fi and USB as unsupported. Reaching a driver
initializer does not validate that peripheral. A future scheduler-only smoke
test can omit these peripherals, but must not replace the full-profile test or
be reported as a production firmware pass.

## Repeat the boot-entry check

Build the synthetic-credential fixture using the [README](README.md#build-and-preview).
On Linux with the pinned Espressif QEMU release, run the following from the
directory containing the exported `firmware.factory.bin`:

```sh
python3 - <<'PY'
from pathlib import Path

image = Path("firmware.factory.bin").read_bytes()
assert image[0] == 0xE9 and len(image) <= 16 * 1024 * 1024
Path("qemu-flash.bin").write_bytes(image.ljust(16 * 1024 * 1024, b"\xff"))
PY

timeout 45s qemu-system-xtensa -machine esp32s3 -m 8M -nographic -nic none \
  -monitor none -drive file=qemu-flash.bin,if=mtd,format=raw \
  -d exec,nochain -dfilter 0x403c8908+1,0x40375744+1 -D entry-trace.log
```

The addresses are specific to the tested images. For a different build, read
the bootloader and application entry addresses from their image headers
(`esptool --chip esp32s3 image-info` on the applicable images) or ELF files
before setting `-dfilter`. Exit 124 is the observation timeout, not a pass.
Inspect the trace for both addresses; a setup/loop check additionally requires
trace evidence after setup or repeated heartbeat execution.

Use the LVGL host preview for rendering checks. Physical Flash capacity,
display and touch, AXP2101 telemetry, HA pairing and OTA recovery still
require the actual SKU 33691 board. See the [bring-up checklist](README.md#bring-up-and-remaining-work)
before the first write.
