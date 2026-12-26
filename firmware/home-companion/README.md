# Home Companion

ESPHome + ESP-IDF firmware for **Waveshare ESP32-S3-Touch-AMOLED-1.75C,
SKU 33691**. This is a pre-hardware build, not a factory image replacement
that has been qualified on a device. Do not use it on the non-C 1.75,
LCD 1.85B, LCD 1.85C, or an existing BLE proxy.

## What runs

The circular LVGL interface has nine pages and next/previous touch targets.
The CST9217 touch profile adds horizontal swipe. Home shows HA-synchronized
time, connection status, battery telemetry and critical-alert indication.
Settings shows firmware version, RSSI, uptime and free heap. Adjust brightness
and timeout on the Settings page or through their HA configuration entities.
The first touch with the display off wakes it without activating a control.
To restart locally, open Settings, tap **Restart...**, then tap the separate
**Restart** button within 10 seconds. Cancel, navigation, display-off, or a
critical alert disarms the confirmation. The confirmation is not persisted.
The board remains connected when the
display is dimmed or its brightness is zero; that state is not MCU sleep.
Low battery caps brightness unless the charger reports active charging.

The encrypted API accepts `show_alert` with `severity` (`warning` or
`critical`) and a short `message` (1–80 bytes). Critical alerts wake a
connected display on Family & Alerts and cannot be displaced by warnings. `Clear Local Alert`
clears the device's current alert; it does not acknowledge the producer's
incident. Never send secrets or sensitive notification text to the display.
The device does not log the alert message or store it across reboots. OTA
is encrypted using the same per-device key. No web server, MQTT client,
continuous listening, fallback access point, BLE proxy or host administration
is enabled. ESPHome manages Wi-Fi reconnect timing; the offline UI does not
reboot the node to force recovery.

## Build and preview

Run from the repository root with Python 3 and Docker:

```shell
python firmware/home-companion/tools/check.py local-output config
python firmware/home-companion/tools/check.py local-output firmware
python firmware/home-companion/tools/check.py local-output preview
```

Use a workspace-external output directory or the session artifact directory.
The fixture build uses a reserved demonstration SSID and synthetic key; **do
not flash it**. Host snapshots are produced by the actual shared LVGL layout
and saved as `screens/01.bmp` through `screens/09.bmp` plus
`screens/restart-confirmation.bmp` below the printed
preview output directory. Simulation is a separate host executable, with a
persistent on-screen `SIMULATION / MOCK DATA` caption and no networking.
It is a screenshot harness, not a simulation of touch electronics or HA APIs.
See [ESP32-S3 emulation results](EMULATION.md) for the QEMU boot checks and
what they do not validate.

For a private build, keep `secrets.yaml` next to `home-companion.yaml`
and source the Wi-Fi fields from the existing ESPHome secret store. Use
`wifi_ssid`, `wifi_password`, a unique `home_companion_api_key`, and an
IANA `home_companion_timezone`. Use ESPHome **2026.12.2** with its pinned
ESP-IDF toolchain. On Linux, from `firmware/home-companion`:

```shell
esphome config home-companion.yaml
set -o pipefail
esphome compile home-companion.yaml 2>&1 | tee compile.log
python tools/package_release.py \
  .esphome/build/home-companion/build \
  compile.log /private/path/home-companion-0.1.2 --version 0.1.2
```

The package has the merged `factory.bin` for USB, the application-only
`ota.bin`, the compile and memory usage log, version metadata and SHA-256
checksums. Treat production binaries, native API keys and compile environments
as private; firmware can contain credentials. Do not publish production images
as public CI artifacts. Build only from a clean, recorded revision.

## Home Assistant contract

| Area | Source and behavior |
|---|---|
| Clock and connectivity | Native ESPHome HA time and state-subscription status; no `entity_id`. A diagnostic native API connectivity sensor is also exposed. |
| Device telemetry | Locally measured battery percentage/charging status, RSSI, uptime, heap, ESPHome version and firmware version. Missing battery capacity publishes NaN, not zero. |
| Display and alert controls | Per-device brightness/timeout, wake display, local alert clear and encrypted `show_alert` action. |
| Smart Home, Energy, Infrastructure, Media | No household IDs or MQTT topics are enabled in the baseline. Add only verified, deployment-local bindings from the HA state inventory or existing normalized contracts. |
| Investory, Family, Assist | Portfolio stays hidden and voice stays disabled. Local alerts are displayed independently of family/school feeds. |

The inspected HA configuration export includes a utility contract, not an
authoritative live inventory for the requested dashboards. The Infra Agent
checkout already publishes MQTT discovery, retained state and per-metric
expiry for eligible metrics. It contains network, Proxmox, Investory and
school-sync jobs; `ops-home-infra` holds the deployment and recovery
inventory, not an HA entity registry. Prefer HA's existing discovered
entities over a second MQTT client. Neither the active HA entity registry nor
`homelab-edge.yaml` was confirmed here. Do not substitute historical
inventory, guess a topic, or create duplicate automations. Keep concrete
mappings, household snapshots and payload examples in private configuration.

## Bring-up and remaining work

Everything below is **pending physical validation**:

1. Inspect model, PCB revision, battery polarity/fitting and speaker fitting.
   Record the exact serial device. Confirm BOOT/USB download and PWR behavior
   before performing a write.
2. With the device in ROM download mode run `esptool --chip esp32s3 --port PORT
   flash-id` and `get-security-info`. Record actual Flash capacity and any
   secure-boot or Flash-encryption restrictions. Do not erase or write if
   recovery is uncertain. With authorization, read the full verified capacity
   using `read-flash 0x0 SIZE factory-backup.bin`; hash it, protect it as a
   secret and check that recovery using the matching
   [Waveshare instructions](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-1.75C/Firmware-Flashing)
   and model image is available. Flash a merged image at address `0x0` only
   after confirming its format, target and capacity.
3. Check black background, color, touch coordinates and navigation at top,
   bottom, left and right. Verify brightness levels and the awake/off boundary,
   then verify encrypted HA handshake, RSSI, reconnection and critical wake
   after display timeout without restarting the device.
4. Compare AXP2101 battery/charge readings against USB attached/detached,
   no battery, and charge completion. Check that long-press PWR still behaves
   as on factory firmware. Validate the IMU orientation and interrupt before
   enabling raise-to-wake. Confirm I2S clocks, ADC slots, microphone rail and
   speaker amplifier with instrumentation before enabling voice.
5. Test encrypted OTA with a second build, interrupted-update behavior and
   wired recovery. Measure active, dimmed, zero-brightness and full-off current
   separately, followed by battery-only and USB-connected soak tests. No
   runtime claim is made before current measurements.

**Backlog:** P0: complete physical checks and qualified first-flash image.
P1: connect verified HA read-only readings, then add confirmed actions with
freshness guards and upstream acknowledgement where supported. P2: private
family/portfolio bindings, validated motion gestures and optional local Assist
with HA speech-to-text and text-to-speech (for example Whisper and Piper).
Accurate microphone routing and a reference channel do not prove echo
cancellation; keep continuous listening and wake word disabled pending
resource, acoustic and physical testing.

See [hardware evidence](HARDWARE.md) and [architecture](ARCHITECTURE.md).
