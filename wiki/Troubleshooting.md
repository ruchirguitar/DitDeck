# Troubleshooting

Unplug the radio before you look for a fault.

## Sound and paddle

| Problem | Try this |
|---|---|
| Constant beeping with nothing plugged in | IO35 is floating or shorted. Check R1, the 3V3 wire and the IO35 wire. |
| Keeps sending dits or dahs with a straight key | Set the mode to Manual. |
| Dit and dah are swapped | Use Settings > Keyer > Paddle. |
| Only one side works | Use a stereo plug. Then check ring to DAH and tip to DIT with a meter. |
| No sound | Raise the volume. Check that the speaker is on P4. |
| Hum | Use the current firmware, then try another USB supply. |

## Radio

| Problem | Try this |
|---|---|
| Sidetone works but the radio does not key | Check that the top line shows TX ON. It is off after every start: tap it, then hold the red button. Check R3, the direction of U1 and the IO27 wire. |
| Radio sends dits when it should key steadily | Turn off the radio's own keyer. Choose straight key. |
| Screen says "Key held too long" or "Paddle held too long" | A lever was closed for too long. Check for a shorted plug or a stuck lever, then turn TX on again. |
| Bluetooth connects, then drops | Pair again and type the PIN shown on the CYD. If it still fails, remove `CW_Encoder` from the phone's Bluetooth list first. |
| Radio stays keyed | Unplug KEY OUT at once. If it stops, check U1 and the solder joints of J2. If it goes on, the fault is in the cable or radio. |
| Strange behaviour while sending | RF may be getting in. Try lower power, ferrite beads and shorter cables. |

## Screen and power

| Problem | Try this |
|---|---|
| Blank screen | Check the USB cable. Unplug P3: a shorted IO21 wire turns the backlight off. |
| Wrong colours or a garbled picture | The display driver is probably ST7789, which is not supported. |
| Touch is off target | Settings > Calibrate touch. |
| Restarts again and again | Unplug P3 and CN1. If that cures it, look for a short on the keyer board. If not, flash the full image. |

## Wi-Fi, SD and clock

| Problem | Try this |
|---|---|
| Web page does not open | The keyer must be on the same network, with WEB on. STOP turns WEB off, so turn it on again. |
| SD card not found | Use FAT32, then restart the keyer. |
| Clock is wrong after power off | Normal without the optional clock module. Set it by Wi-Fi or by hand. |

Still stuck? Open an issue. Say which CYD version you have, which firmware you flashed and what your meter readings were. Remove Wi-Fi names and passwords from any logs.
