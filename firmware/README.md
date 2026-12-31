# Firmware

| Path | Contents |
|---|---|
| `release` | Files to flash. See [flashing](../docs/flashing.md). |
| `IW1RMM_CW_Encoder` | Source. The folder keeps its original name because the Arduino tools need it to match the sketch. |
| `vendor/libraries.zip` | LVGL 8.4.0, TFT_eSPI 2.5.43 and NimBLE-Arduino 2.6.0 with the settings this project needs |
| `tools`, `tests` | Build script, screen renderer and tests that run on a computer |
| `examples` | Sample `STATION.TXT` for the SD card |

On a new board, flash the full image. It contains `bootloader.bin` at 0x1000, `partitions.bin` at 0x8000, `boot_app0.bin` at 0xe000 and the app at 0x10000.

This is a modified version of IW1RMM CW Encoder 7.8.0. See the [changelog](../CHANGELOG.md) and [credits](../CREDITS.md).
