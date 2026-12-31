# DitDeck

![DitDeck, a touchscreen Morse keyer](docs/images/banner.png)

DitDeck is a Morse (CW) keyer you can build at home. It runs on a low-cost ESP32 touchscreen board, the ESP32-2432S028R or "CYD". A small open circuit board adds the paddle and radio jacks.

**[Build guide](docs/build-guide.md)** · [Build without a PCB](docs/prototype-board.md) · [Parts list](docs/parts-list.md) · [Flashing](docs/flashing.md) · [User guide](docs/user-guide.md) · [Troubleshooting](docs/troubleshooting.md) · [Circuit](docs/how-it-works.md) · [Wiki](https://github.com/ruchirguitar/DitDeck/wiki)

DitDeck is based on the [IW1RMM CW Encoder](https://github.com/mfalco1959/IW1RMM_CW_Encoder) by Mauri, IW1RMM, which grew from the original work of Ian, VK2IDL. See [credits](CREDITS.md).

> **Keep the radio unplugged when you first power up, and after every firmware update.** Radio output is off at every start until you turn it on.

## What it does

- Iambic A and B, automatic, Ultimatic and straight key modes, 5 to 60 WPM, and up to 100 WPM in the high-speed mode
- Message memories, contest serial numbers, beacon and logbook
- A three-line transcript of what was sent
- My Fist, which measures your own dits, dahs and gaps
- Trainer for letters, groups and words
- Text playback from a microSD card
- Control from USB (K3NG and WinKey), Bluetooth LE or a web page on your own network
- Ten volume levels, with the speaker circuit off between tones so it does not hum
- Radio output off at start, with time limits on Tune, a held key and a stuck paddle
- An optocoupler that keeps the radio electrically separate from the keyer

![Annotated home screen](docs/images/home-screen.png)

![Three themes](docs/images/themes.png)

## The hardware

![Exploded view with labels](docs/images/exploded.png)

![Keyer board with labelled parts](docs/images/board-3d.png)

**Project page and browser installer:** <https://ruchirguitar.github.io/DitDeck/>

## Buy the display board

You need an **ESP32-2432S028R with the ILI9341 display driver**. Some boards with the same number have an ST7789 driver and will not work, so confirm it with the seller.

- **India:** [Botbit](https://shop.botbit.in/displays-hmi/dsp-12.html) · [Amazon.in](https://www.amazon.in/DIYmalls-ESP32-2432S028R-Resistive-ESP-WROOM-32-Development/dp/B0CG2WQGP9)
- **USA:** [eBay, ships from Memphis](https://www.ebay.com/itm/176810154924) · [Amazon.com, pack of 2](https://www.amazon.com/MELIFE-Display-ESP32-2432S028R-Dual-core-Development/dp/B0DDPY97JC)

> **Buy at your own risk.** These links are only a starting point. We cannot vouch for any seller, or for the board they send, because versions change without notice. Before you pay, confirm for yourself that it is an ESP32-2432S028R with an ILI9341 display.

[More sellers, and what we checked](docs/parts-list.md#where-to-buy-the-cyd)

## Project status

| Part | Status |
|---|---|
| Firmware alpha3-dev.4 | Adds transmit safety limits and a Bluetooth PIN. Runs on a real CYD. Start-up, screen, sound, radio output off at start and the 10-second Tune limit confirmed. The paddle limit, Bluetooth PIN, KEY output and use with a radio still need detailed testing. |
| Firmware alpha3-dev.3 | Runs on a real CYD. Start-up, display, volume and hum-free sound confirmed. Paddle input, key timing and use with a radio still need testing. |
| Keyer board v1.0 | Passes the KiCad electrical and layout checks. No test results from a finished board yet. |
| Prototype board version | Wiring checked by computer against the keyer board. Not built yet. |
| Printed case | Design by IW1RMM. Fit with this board has not been confirmed. |
| DS3231 clock option | Documented by IW1RMM. Not built here. |
| Battery option | **Design only. Not built, printed or tested.** |

This is a development version. If you build one, please open an issue and say what worked.

## What is in this repository

| Folder | Contents |
|---|---|
| [`docs`](docs) | Guides and drawings |
| [`firmware/release`](firmware/release) | Files ready to flash, with checksums |
| [`firmware/IW1RMM_CW_Encoder`](firmware/IW1RMM_CW_Encoder) | Source code |
| [`hardware/pcb`](hardware/pcb) | KiCad project, Gerbers, parts and placement files |
| [`hardware/case`](hardware/case) | STL files for the case |
| [`hardware/battery-case-not-built`](hardware/battery-case-not-built) | Untested battery case draft |
| [`wiki`](wiki) | Source of the [wiki](https://github.com/ruchirguitar/DitDeck/wiki) pages |

## Support DitDeck

If DitDeck is useful to you, you can [buy me a coffee ☕](https://buymeacoffee.com/ruchir.vu22pr). It supports my work on DitDeck. The original CW Encoder is the work of [IW1RMM](https://github.com/mfalco1959/IW1RMM_CW_Encoder) and VK2IDL, so please visit and star that project too.

## Licence

GPL v3, the same as the project it is based on. The trainer word lists are CC BY-SA 4.0. See [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md).
