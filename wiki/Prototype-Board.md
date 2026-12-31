# Build it on a prototype board

No circuit board? You can wire the same circuit on a green 4 × 6 cm prototype board, the kind with 14 × 20 separate holes. This page replaces steps 2, 5 and 6 of the [build guide](Build-Guide.md).

> **Not built yet.** The wiring was checked by computer against the circuit board design, and the sizes come from the case file. Nobody has made one yet, so do every check before you power it.

## What you need

- One double-sided 4 × 6 cm prototype board, 2.54 mm hole spacing. One board gives at least two pieces. [Example on Amazon.in](https://www.amazon.in/dp/B0B8NJ75ZF?th=1), where we have not checked the seller or stock.
- R1, R2, R3, C1, C2, U1, the two jacks and the two 4-wire cables from the [parts list](Parts-List.md). Leave out the keyer board and sockets J3 and J5.
- Thin insulated wire, and bare tinned wire or cut-off resistor legs
- Insulating tape, foam tape and hot glue

Do not use stripboard, where the holes are already joined in rows. This layout needs separate holes.

## 1. Cut the board

![Cutting, jack pins and position in the case](../docs/images/protoboard-fit.png)

The board is cut because a full one does not fit in the printed case next to the speaker. If you use a bigger box, leave it whole and use rows A to F.

Cut through row G and file the edge smooth. The piece should be 40 mm wide and 20 to 21 mm deep. Cut outdoors or wear a mask, because the dust is glass fibre.

Hole names use the letters and numbers printed on the board, so A1 is row A, number 1. If your board has no print or a different one, hold it as in the next drawing and count from the top left. Do the same with a second piece cut from the other end (rows O to T), because its printed names will not match this guide.

## 2. Fit the parts

![Parts side](../docs/images/protoboard-parts.png)

| Part | Value | Holes |
|---|---|---|
| R1 | 10 kΩ | C5 and F5 |
| R2 | 10 kΩ | C1 and F1 |
| R3 | 470 Ω | E8 and E11 |
| C1 | 100 nF | D3 and D4 |
| C2 | 100 nF | B2 and B3 |
| U1 | PC817 | Pin 1 (dot) E12, pin 2 E13, pin 3 B13, pin 4 B12 |

Only U1 must go a certain way round. Put its dot at E12. Solder the parts and keep the cut-off legs for the next step.

## 3. Join the holes

![Solder side](../docs/images/protoboard-solder.png)

Turn the board over from left to right. Number 14 is now on the left.

| Line | Join with bare wire |
|---|---|
| Dah | A2 straight to E2, and hole C1 to hole C2 |
| Ground, paddle side | A3 straight to E3 |
| Dit | A4 straight to E4, and C4 to C5 |
| 3.3 V | F1 straight to F6 |
| Radio keying | E8 to F8, and E11 to E12 |
| Ground, U1 side | F10 straight to F13, and E13 to F13 |
| Radio tip | A12 to B12 |
| Radio sleeve | A13 to B13 |

In this table C1 and C2 are holes, not the capacitors.

Then add one **insulated** wire from hole C3 to F10. It crosses other wires, so it must not be bare.

Leave everything else unconnected. Never join the two radio lines to ground, because that removes the isolation from the radio.

## 4. Connect the jacks

Jack pins are too wide for the holes, so each jack gets short insulated wires, about 40 mm long.

1. Find tip, ring and sleeve with a plug and a meter. The drawing above is for the PJ-324M0 seen from below. Other jacks differ.
2. Cut off the two switch pins, or cover them.
3. Solder the wires and cover each joint with heat-shrink or tape.

| Jack | Contact | Hole |
|---|---|---|
| PADDLE | Ring | A2 |
| PADDLE | Sleeve | A3 |
| PADDLE | Tip | A4 |
| KEY OUT | Tip | A12 |
| KEY OUT | Sleeve | A13 |

In a metal box, keep the KEY OUT jack from touching the metal. Otherwise the radio and keyer grounds join.

## 5. Connect the CYD cables

Cut the plug off one end of each cable. Go by the pin names printed on the CYD, because wire colours differ.

| CYD socket | CYD pin | Hole | Use |
|---|---|---|---|
| P3 | IO22 | E2 | Dah |
| P3 | GND | E3 | Ground |
| P3 | IO35 | E4 | Dit |
| P3 | IO21 | D7 | Spare |
| CN1 | 3.3V | F6 | Power for the pull-ups |
| CN1 | IO27 | F8 | Radio keying |
| CN1 | IO22 | F9 | Spare |
| CN1 | GND | F10 | Ground |

IO21 controls the screen backlight, so nothing may touch D7.

## 6. Check before power

Unplug the USB cable, both jacks and both CYD cables. Then measure:

| Between | Expected |
|---|---|
| F6 (3.3 V) and E3 (ground) | No beep |
| E4 (dit) and E3 | No beep |
| E2 (dah) and E3 | No beep |
| E2 and E4 | No beep, about 20 kΩ |
| F6 and E4 | About 10 kΩ |
| F6 and E2 | About 10 kΩ |
| F8 and E12 | About 470 Ω |
| E3 and F10 | Beep |
| D7 and every hole around it | No beep |
| F9 and every hole around it | No beep |
| A12 (radio tip) and E3 | No beep |
| A13 (radio sleeve) and E3 | No beep |

Do not power up until all of them are right.

## 7. Fit it in the case

1. Put insulating tape under the board, then foam tape to hold it about 2 mm above the floor. Row A faces the jacks and number 1 is on the PADDLE side.
2. Push the jack collars into the two wall holes. Pack under each jack with foam and glue it to the wall and floor.
3. **Set the CYD in place before the glue hardens.** The jacks sit under its ESP32 module and there is little room. If they touch, set the jacks slightly lower.
4. Keep the wires clear of the speaker.

Now go on to [step 8 of the build guide](Build-Guide.md#8-test-it-on-the-bench), and leave the radio unplugged for the tests.
