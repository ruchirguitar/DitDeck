# Build guide

If you can solder parts with legs, you can build this. All parts are through-hole.

1. [Get the parts](#1-get-the-parts)
2. [Order the board](#2-order-the-board)
3. [Print the case](#3-print-the-case)
4. [Test the CYD first](#4-test-the-cyd-first)
5. [Solder the keyer board](#5-solder-the-keyer-board)
6. [Connect the CYD](#6-connect-the-cyd)
7. [Check before power](#7-check-before-power)
8. [Test it on the bench](#8-test-it-on-the-bench)
9. [Close the case](#9-close-the-case)
10. [Connect the radio](#10-connect-the-radio)

> The keyer board and case fit have not been confirmed on a finished build yet. Do every check below, and build one before ordering parts for several.

![Exploded view](../docs/images/exploded.png)

## 1. Get the parts

Use the [parts list](Parts-List.md). Check that your CYD has the ILI9341 display driver.

## 2. Order the board

Cannot get a board made? [Build it on a 4 × 6 cm prototype board](Prototype-Board.md) instead.

1. Print [`CYD_Keyer_1to1_A4.pdf`](../hardware/pcb/fab/CYD_Keyer_1to1_A4.pdf) at 100%, not "fit to page". The board outline must measure 35.0 mm across.
2. Set a jack on the J1 outline. All five pins should land inside the five slots. The printed outline is about 3 mm shorter than the jack body, which is a known drawing error. Go by the slots.
3. Upload [`CYD_Keyer_gerbers.zip`](../hardware/pcb/fab/CYD_Keyer_gerbers.zip) to a board maker.

| Setting | Value |
|---|---|
| Layers | 2 |
| Size | 35 × 35.5 mm |
| Thickness | 1.6 mm |
| Copper | 1 oz |
| Finish and colour | Your choice. The drawings show green. |

## 3. Print the case

| File | Prints |
|---|---|
| [`Case-Front_Panel-CYD2USB.stl`](../hardware/case/Case-Front_Panel-CYD2USB.stl) | Front, with openings for both USB types |
| [`Case-Rear_Panel-CYD2USB.stl`](../hardware/case/Case-Rear_Panel-CYD2USB.stl) | Back, with the speaker grille and jack holes |
| [`Speaker-Cap.stl`](../hardware/case/Speaker-Cap.stl) | Ring that holds the speaker |
| [`Washer.stl`](../hardware/case/Washer.stl) | Small washer from the original set |

Start with PLA or PETG, 0.2 mm layers and the outside faces on the bed. The closed case measures 90 × 56 × 23 mm. Try the CYD in the front before you go further.

## 4. Test the CYD first

[Flash the firmware](Flashing.md) with only the USB cable and speaker connected. The home screen should appear.

The CYD's IO35 pin floats until the keyer board is fitted, so random beeps at this stage are normal. Unplug the USB cable before you start wiring.

## 5. Solder the keyer board

Fit parts on the side with the white text and solder on the other side.

![Assembly steps](../docs/images/assembly-steps.png)

1. **Resistors.** R1 and R2 are 10 kΩ. R3 is 470 Ω. Either way round is fine.
2. **Capacitors.** C1 and C2 are both 100 nF. Either way round is fine.
3. **Optocoupler U1.** The dot goes to the **square pad**. The notch faces R3.
4. **Jacks.** First set the loose jacks and the CYD in the case and check that they do not touch. They sit under the CYD's ESP32 module and there is little room. The openings face out over the board edge. Push them flat, solder one pin, check they are square, then solder the rest. Fill the slots well.
5. **Wires.** See the next step.

![Keyer board with labels](../docs/images/board-3d.png)

## 6. Connect the CYD

![Complete wiring](../docs/images/wiring.png)

Go by the **pin names** printed on the CYD. Wire colours differ between cables.

1. With the power off, plug the cables into P3 and CN1.
2. Use a meter to find which wire belongs to each pin name. Label the wires.
3. Unplug the cables, cut the plug off the loose end and strip 3 mm.
4. Solder all four wires of each cable into the matching holes:

| CYD socket | CYD pin | Keyer board | Use |
|---|---|---|---|
| P3 | IO21 | J4, 21 | Spare |
| P3 | IO22 | J4, DAH | Dah |
| P3 | IO35 | J4, DIT | Dit |
| P3 | GND | J4, GND | Ground |
| CN1 | 3.3V | J6, 3V3 | Power for the pull-ups |
| CN1 | IO27 | J6, 27 | Radio keying |
| CN1 | IO22 | J6, NC | Spare |
| CN1 | GND | J6, GND | Ground |

The 4-pin cables supplied with many CYDs have a wire for every pin, so solder all of them. The two spare wires do nothing on the keyer board, but their holes hold them safely in place. If your cable lacks them, the keyer works the same.

IO21 controls the screen backlight, so never let that wire touch ground.

## 7. Check before power

Unplug the USB cable, both jacks and the CYD cables. Measure on the keyer board:

| Between | Expected |
|---|---|
| 3V3 and GND | No beep |
| DIT and GND | No beep |
| DAH and GND | No beep |
| 3V3 and DIT | About 10 kΩ |
| 3V3 and DAH | About 10 kΩ |
| J2 sleeve and GND | No beep |

Do not power up until all six are right.

## 8. Test it on the bench

Leave the radio **unplugged**.

1. Plug the cables into the CYD and connect USB. With nothing in the jacks it should be silent.
2. Plug in the paddle. One side should send dits and the other dahs. If they are swapped, use **Menu > Settings > Keyer > Paddle**.
3. For a straight key, set the mode to **Manual**.
4. Turn radio output on: tap **TX OFF** at the top left, then hold the red button.
5. Put a meter on continuity across the tip and sleeve of a plug in KEY OUT. If it shows nothing, swap the probes, because the output works in one direction.
6. Hold a straight key down. The meter should show a connection while the key is down and none when you let go.
7. Keep the key down for more than 10 seconds. The connection should open by itself and the screen should show TX OFF. Turn TX on again.
8. Send a long message and tap **STOP**. Sending should stop at once.

![Plug wiring](../docs/images/plugs.png)

## 9. Close the case

![Inside the case](../docs/images/inside.png)

1. Lay the speaker over the grille and fit the speaker ring.
2. Take the round nuts off the jacks. By the datasheet drawing they are about 8 mm across and the case holes are 8.5 mm, so the nuts will not hold the board.
3. Slide the jack collars into the two holes in the end wall, with the board text facing up.
4. The board should sit about 4 mm above the floor, because the jacks set its height. Support it with foam tape or a little hot glue, clear of the solder joints.
5. Keep the wires away from the speaker and the screen edges.
6. Set the CYD in the front, then close the case without force.

These positions come from the case and jack drawings. Tell us if yours fits differently.

## 10. Connect the radio

> Radio output is off at every start. Connect the radio while the screen shows TX OFF, and start at low power into a dummy load.

1. Set the radio's keyer to **straight key** or **external key**. Turn its own keyer off.
2. Connect KEY OUT to the KEY socket. Tip is the key line and sleeve is ground.
3. Check that your radio uses a low-voltage, positive key line. Most modern radios do. **Do not connect valve radios with grid-block or cathode keying.** Their voltage can destroy U1 and injure you.
4. Turn TX on as in step 8, send a few characters at low power and check STOP again.

The [user guide](User-Guide.md) covers the rest.
