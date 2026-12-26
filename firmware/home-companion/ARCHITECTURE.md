# Home Companion architecture

Home Companion is an isolated ESPHome application for the Waveshare ESP32-S3-Touch-AMOLED-1.75C, SKU 33691. It does not replace Waveshare Board Manager definitions or existing Home Assistant ESPHome nodes. Household bindings, secrets, and production firmware are not part of this public source tree.

## Firmware boundaries

- **Board package:** explicit GPIO, I2C, QSPI and PSRAM settings from the exact-model schematic and versioned BSP. Use upstream `mipi_spi` for CO5300 and `cst9220` for CST9217. Add a minimal external component only where upstream support is missing or the exact board needs power sequencing it cannot express.
- **Presentation package:** black LVGL pages, screen-safe geometry, touch navigation, local diagnostics and offline indications. Keep layout and input independent of the household configuration. Use the same layout definitions on a host target where ESPHome supports them; keep synthetic states in a host-only entry point.
- **Home Assistant package:** encrypted native API and authenticated OTA, with no public endpoint and no BLE scanning. Household entity bindings are opt-in and kept outside public source. No direct infrastructure administration. Controls require a known and fresh state, confirmation where consequential, and a subsequent state observation before showing success. Disable or omit controls that do not meet those conditions.
- **Optional packages:** power telemetry, motion and voice are separate. Tap-to-talk precedes wake-word work. The voice profile does not include proxy duties. Investory is read-only and hidden by default. No new services or cloud dependencies.

Initial hardware support is based on the [Waveshare resources](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-1.75C/Resources-And-Documents) and the [pinned 1.75C BSP](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75C/tree/c2f5ee1bc721417e126f26630eef7ad45d19d56c). The product and official demo specify 32 MB Flash, while the repository's Board Manager profile configures 16 MB. Keep initial partitions inside the first 16 MB; this is a build constraint, not a finding about the fitted chip. Identify and back up the actual device before flashing. If a necessary board function cannot be supported safely in ESPHome, document the blocker and evaluate ESP-IDF with LVGL and MQTT discovery rather than silently changing frameworks.

## State and release contract

Home Assistant remains authoritative for household state. Absence, unavailability, staleness and an offline link are distinct. Mock data is conspicuously labeled and excluded from production builds. The Infra Agent already publishes MQTT discovery. Prefer the resulting HA entities and use direct MQTT only when an existing, verified contract cannot be consumed through Home Assistant without duplication. Bindings remain disabled until checked against the live HA registry.

The display lifecycle progresses through active, dimmed and off; battery-saving limits refresh, while low battery, charging and offline are independent conditions that can coexist with those display states. Display-off retains connectivity for alerts and does not imply light sleep, deep sleep or power-off. Leave firmware sleep and wake sources disabled until tested on the physical board. Do not change charger parameters or the native power-button behavior without source and hardware evidence.

Validate host behavior and circular clipping separately from compilation. Pin the toolchain and generate separate first-flash and OTA images, version metadata, build logs, memory usage and SHA-256 checksums. Builds are not evidence of electrical operation. Mark flash capacity, touch orientation, battery reporting, audio, motion wake, OTA recovery, current draw and soak testing as hardware-pending until measured on SKU 33691.
