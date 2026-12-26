# SKU 33691 hardware evidence

Status means source corroboration or build support, **not hardware tested**.
Sources are the [SKU documentation](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-1.75C),
the [official schematic](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75C/blob/c2f5ee1bc721417e126f26630eef7ad45d19d56c/hardware/schematic/ESP32-S3-Touch-AMOLED-1.75C-schematic.pdf),
the [exact-model Arduino pin file](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75C/blob/c2f5ee1bc721417e126f26630eef7ad45d19d56c/examples/arduino/libraries/board_config/pin_config.h)
and this repository's [exact-model Board Manager definition](../../boards/esp32_s3_touch_amoled_1_75c/).

| Hardware | Source mapping | Integration |
|---|---|---|
| MCU and storage | ESP32-S3R8, 240 MHz, 8 MiB octal PSRAM; [official IDF demo](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75C/blob/c2f5ee1bc721417e126f26630eef7ad45d19d56c/examples/esp-idf/02_lvgl_demo_v9/sdkconfig.defaults) targets 32 MB Flash, Board Manager configures 16 MB. | Firmware targets 16 MB conservatively. JEDEC capacity and whether the shipped PCB matches the schematic are unverified. |
| CO5300 | QSPI clock GPIO38; IO0/1/2/3 GPIO4/5/6/7; CS GPIO12; reset GPIO1. Exact board factory code sets `(6, 0)` panel gap; 466 × 466 visible. TE GPIO13 in schematic, unused. | `mipi_spi` with pin and dimension overrides; exact colors, orientation, resets and brightness-zero behavior require hardware. |
| CST9217 | I2C SDA/SCL GPIO15/14, 7-bit `0x5A` (wire `0xB4`); INT GPIO11, reset GPIO2. Board Manager mirrors X and Y, no swap. | Upstream `cst9220` supports the 9217 single-touch path. Coordinates and interrupts require hardware. |
| AXP2101 | Shared I2C `0x34`; battery on the battery connector, native PWR to `PWRON`, DC1 is the 3.3 V rail and ALDO1 is the microphone rail in the BSP. | Read-only telemetry (`0x00`/`0x01`, `0xA4`). No writes to regulator, charger, ADC or power-button registers. Confirm a cold boot works without factory initialization; do not copy blanket rail writes. |
| QMI8658C | Shared I2C, `0x6B` per the [exact-model Arduino sample](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75C/blob/c2f5ee1bc721417e126f26630eef7ad45d19d56c/examples/arduino/examples/04_LVGL_QMI8658_ui/11_LVGL_QMI8658_ui.ino) and its `QMI8658_L_SLAVE_ADDRESS`; confirm interrupt routing and orientation before enabling wake. | Upstream `qmi8658` available; motion and wake disabled. |
| ES7210 / ES8311 | BSP uses codec wire addresses `0x80`/`0x30` (7-bit `0x40`/`0x18`), MCLK GPIO16, BCLK GPIO9, LRCK GPIO45, codec TX data GPIO8, RX GPIO10, PA GPIO46 active high. Board Manager uses 48 kHz, stereo slots, 16-bit, MCLK multiple 256; the ES7210 mapping includes a reference channel. | Upstream ADC/DAC drivers exist. Amp output held low in the baseline. No voice, rail writes or echo-cancellation claim. Verify fitted speaker and slots before commissioning. |
| USB, controls and other storage | USB Serial/JTAG path, GPIO19/20 USB; BOOT on GPIO0. Schematic labels an RTC supply, but this application does not assume a fitted external RTC. | No SD or RTC dependency. Inspect revision and fitted components on arrival. |

The baseline uses [ESPHome](https://github.com/esphome/esphome/blob/2026.12.2/LICENSE)
(MIT for the tool and GPLv3 for the C++ runtime) and
[LVGL](https://github.com/lvgl/lvgl/blob/master/LICENCE.txt) (MIT) through
ESPHome. Distribute corresponding source and notices as required by those
licenses if distributing firmware. ESP-IDF's primary license is
[Apache-2.0](https://github.com/espressif/esp-idf/blob/master/LICENSE);
transitive libraries retain their own licenses. The local packages and
read-only PMIC component retain the [Apache-2.0 license](LICENSE) of the
source project. The pinned references
provide implementation evidence; no Waveshare binary or factory artwork is
packaged here.
