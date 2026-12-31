# How it works

![Schematic](../docs/images/schematic.png)

The full KiCad schematic is in [`CYD_Keyer_schematic.pdf`](../hardware/pcb/fab/CYD_Keyer_schematic.pdf).

## The keyer board

- **Paddle inputs.** Pressing a lever connects DIT or DAH to ground. R1 and R2 hold both lines at 3.3 V the rest of the time.
- **Why R1 matters.** IO35 on the ESP32 has no internal pull-up. Without R1 the line floats and the keyer sends by itself.
- **Noise filters.** C1 and C2 with the 10 kΩ resistors smooth contact bounce and radio noise.
- **Radio output.** IO27 lights the LED inside U1 through R3, at about 4 mA. The light switches on a transistor that connects tip to sleeve on KEY OUT.
- **Isolation.** Light is the only link between the two sides of U1, so the radio's ground stays separate from the CYD and USB ground.

## Pins

| ESP32 pin | Use |
|---|---|
| IO35 | Dit |
| IO22 | Dah |
| IO27 | Radio keying |
| IO26 | Speaker |
| IO21 | Screen backlight |
| IO13, 12, 14, 15, 2 | Display |
| IO32, 39, 25, 33, 36 | Touch |
| IO23, 19, 18, 5 | microSD |
| IO16, IO17 | Optional clock |

## Differences from the original circuit

| | IW1RMM original | DitDeck |
|---|---|---|
| Radio output | 2N2222 transistor | PC817 optocoupler, isolated |
| Construction | Hand wired | Circuit board |

## Optional clock

A DS3231 module keeps UTC when the power is off. It needs a change to the CYD, so most people should leave it out. This follows the notes published by IW1RMM. We have not built it.

![DS3231 wiring](../docs/images/rtc.png)

1. Find IO16 and IO17 on your board with a meter. Resistor numbers and positions differ between CYD versions.
2. On the version IW1RMM documented, remove R16 and R20, leave the RGB LED in place and do not bridge the pads.
3. Connect the four wires as drawn. The module must run from 3.3 V.
4. Check for shorts before you power up.
