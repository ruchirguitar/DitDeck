# Credits

DitDeck would not exist without the people below.

## Original project

**Mauri, IW1RMM** wrote the [IW1RMM CW Encoder](https://github.com/mfalco1959/IW1RMM_CW_Encoder) for the CYD, designed its case and published both under GPL v3. DitDeck starts from version 7.8.0, commit [`c50521f`](https://github.com/mfalco1959/IW1RMM_CW_Encoder/tree/c50521f7bb32efcd0f1b6c96e6fd95a631736aa0).

**Ian, VK2IDL** wrote the original Morse encoder that Mauri's project is based on.

DitDeck is a separate project. Neither of them has reviewed or endorsed it, so please report DitDeck problems here and not to them.

## What comes from where

| Part | Source |
|---|---|
| Keyer engine, WinKey, K3NG, logbook, trainer, Wi-Fi, web and SD features | IW1RMM CW Encoder, modified |
| Touchscreen interface, sidetone volume and hum changes | DitDeck |
| Case front, case back, speaker ring and washer | IW1RMM, unchanged STL files |
| Keyer circuit board | DitDeck |
| Battery case draft | DitDeck, made from the IW1RMM case |
| Drawings, renders and screen images | DitDeck. No pictures from the original project are used. |

The file headers and [CHANGELOG.md](CHANGELOG.md) list the changes, as the GPL asks.

## Libraries and data

| Work | Author | Licence |
|---|---|---|
| [LVGL](https://github.com/lvgl/lvgl) 8.4.0 | LVGL Kft | MIT |
| [TFT_eSPI](https://github.com/Bodmer/TFT_eSPI) 2.5.43 | Bodmer | See `license.txt` in the library |
| [NimBLE-Arduino](https://github.com/h2zero/NimBLE-Arduino) 2.6.0 | h2zero and contributors | Apache 2.0 |
| [XPT2046_Touchscreen](https://github.com/PaulStoffregen/XPT2046_Touchscreen) | Paul Stoffregen | See the library |
| [DacESP32](https://github.com/yellobyte/DacESP32) | Thomas Jentzsch | See the library |
| [Arduino core for ESP32](https://github.com/espressif/arduino-esp32) | Espressif | LGPL 2.1 |
| [FrequencyWords](https://github.com/hermitdave/FrequencyWords), adapted for the trainer | Hermit Dave | CC BY-SA 4.0 |

The first three are bundled in `firmware/vendor/libraries.zip` with their licence files, as shipped with IW1RMM 7.8.0. Their examples and documentation were left out.

## Thanks

- The [K3NG keyer](https://github.com/k3ng/k3ng_cw_keyer) and K1EL WinKeyer projects, whose command sets the firmware speaks
- Brian Lough and the [ESP32 Cheap Yellow Display](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display) community for documenting the board
