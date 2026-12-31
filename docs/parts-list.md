# Parts list

Quantities are for one keyer.

## Main parts

| Qty | Part | What to check |
|---|---|---|
| 1 | ESP32-2432S028R display board, "CYD", 2.8 inch | Display driver must be **ILI9341**. Versions with an ST7789 driver are not supported. |
| 1 | DitDeck keyer board v1.0 | Order it with the Gerbers in [`hardware/pcb/fab`](../hardware/pcb/fab) |
| 1 | Speaker, 8 Ω, 40 mm | With a 2-pin 1.25 mm plug for the CYD's P4 socket |
| 2 | 4-wire cables with 1.25 mm plugs | For CYD sockets P3 and CN1. Some CYDs come with them. |
| 1 | Case front, case back, speaker ring | 3D printed from [`hardware/case`](../hardware/case) |
| 1 | USB cable that carries data | Micro-USB or USB-C, to match your CYD |

## Keyer board parts

| Ref | Qty | Part | Example part number | How to recognise it |
|---|---|---|---|---|
| R1, R2 | 2 | 10 kΩ resistor, ¼ W, 1% | Yageo MFR-25FBF52-10K | Brown, black, black, red, brown |
| R3 | 1 | 470 Ω resistor, ¼ W, 1% | Yageo MFR-25FTE52-470R | Yellow, violet, black, black, brown |
| C1, C2 | 2 | 100 nF ceramic capacitor, 50 V, 2.5 mm legs | Vishay K104K15X7RF53L2 | Printed 104 |
| U1 | 1 | PC817 optocoupler, DIP-4 | Lite-On LTV-817 | Black, four legs, dot at pin 1. Not the surface-mount version. |
| J1, J2 | 2 | 3.5 mm stereo jack, five pins | XKB PJ-324M0 | Black body, clear lid, threaded metal collar and round nut |
| J3, J5 | 2 | 1.25 mm 4-pin socket | Molex 53047-0410 | Only for cables with a plug on both ends |

R3 can be anything from 330 to 680 Ω.

**J3 and J5, or J4 and J6?** The board text marks J3 as P3 and J5 as CN1. Choose one pair:

- **Solder the wires (used in the guide).** Leave J3 and J5 empty. Cut one plug off each cable and solder the wires into J4 and J6.
- **Use sockets.** Fit J3 and J5 and leave J4 and J6 empty. Check with a meter that each cable connects pin 1 to pin 1. Some cables are reversed.

**About the jack.** "PJ-324M" is sold by many makers. The board follows the XKB PJ-324M0 drawing: body 14.2 × 11.5 × 6.45 mm, M6 collar and five pins. Before you order boards, print [`CYD_Keyer_1to1_A4.pdf`](../hardware/pcb/fab/CYD_Keyer_1to1_A4.pdf) at 100% and set your jack on it.

## Optional parts

| Part | Use |
|---|---|
| microSD card, FAT32 | Text playback, logbook export and band data |
| DS3231 clock module, 3.3 V | Keeps time with the power off. Needs [changes to the CYD](how-it-works.md#optional-clock). |
| DIP-4 socket | Lets you replace U1 without desoldering |
| Printed washer | Part of the original case set |

## To use it

- Paddle or straight key with a 3.5 mm **stereo** plug
- 3.5 mm stereo cable to the KEY socket of your radio, with an adapter if the radio needs a 6.3 mm plug

## Tools

Soldering iron with a fine tip (about 330 °C), 0.6 to 0.8 mm solder, side cutters, wire stripper, multimeter, and foam tape or hot glue.
