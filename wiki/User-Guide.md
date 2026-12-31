# User guide

> Radio output is off at every start. You hear the tone, but the radio is not keyed until you turn TX on.

## Turn the radio output on

Tap **TX OFF** at the top left of the home screen, then hold the red button for about a second. The top line changes to **TX ON**. To turn it off again, tap **TX ON** and then **TX enabled**.

TX also goes off when the CYD restarts. That happens when you switch between Bluetooth and Wi-Fi, and can happen when a computer program opens the USB port.

| Limit | What happens |
|---|---|
| Tune for 10 seconds | Tune stops. TX stays on. |
| Key held for 10 seconds | Everything stops and TX goes off. |
| Paddle held for 20 seconds without a break | Everything stops and TX goes off. |

Long QRSS elements are allowed their full length.

![Home screen](../docs/images/home-screen.png)

## Home screen

| Touch | Result |
|---|---|
| − or + | Change speed |
| Speed number | Timing: dah ratio, weight, Farnsworth, QRSS |
| Mode and pitch | Keyer settings and volume |
| Transcript | Everything sent, up to 2048 characters |
| Favourite, short tap | Send it |
| Favourite, hold about 1 second | Edit it |
| Four squares | Menu |
| Banks | Switch between the three memory banks |
| Log | Record a contact |
| STOP | Stop all sending. It also ends tune and beacon, and turns off web control. |

The top line shows if radio output is on and how many characters are waiting.

![Main pages](../docs/images/pages.png)

## Set your key

Open **Menu > Settings > Keyer**.

| Mode | Use |
|---|---|
| Iambic A, Iambic B | Twin-lever paddles |
| Ultimatic | Twin-lever paddles, last lever pressed wins |
| Auto | Single-lever paddles |
| Manual | Straight keys |

Volume goes from 0 to 10, where 0 is silent. Use **Paddle** to swap dit and dah.

## Memories

**Menu > Memories** holds the messages. The button at the top switches between **Tap sends** and **Preview**. Use Preview until you know the pages well. **Pin #1** on the preview page puts a message on the first favourite button.

## Practise

- **Menu > My Fist** shows how long your dits, dahs and gaps were compared with perfect timing. KEY output stays off while you practise there.
- **Menu > Trainer** drills letters, groups and words.

## Contest, beacon and tune

- **Menu > Contest** sends your report and a serial number, then counts up.
- **Send tools > Beacon** repeats your CQ message. The first CQ goes out at once.
- **Send tools > Tune** holds the key down for up to 10 seconds. End it early with the same button or STOP.

Follow your licence rules for beacons and unattended sending.

## microSD card

Use a FAT32 card. Put `.TXT` files in the main folder and open them in **Menu > Player**. For the Bands / DX page, copy [`STATION.TXT`](../firmware/examples/STATION.TXT) to the card and edit it. Its times are UTC and old data is hidden.

## Computer and phone

Open **Menu > Settings > Connections**.

| Connection | Details |
|---|---|
| USB, K3NG | 115200 baud. Type text to send it, or a command from the table below. |
| USB, WinKey | 1200 baud, for logging programs that support WinKey |
| Bluetooth LE | Serial connection named `CW_Encoder`. Type the PIN shown on the CYD into your phone when it asks. You only do this once per phone. |
| Web page | Join your Wi-Fi, turn WEB on, then open the address shown on the screen |
| TCP | K3NG commands on port 7300 |

> The web page and TCP port are not encrypted. Use them only on a home network you trust, and never forward them to the internet. Anyone who can control the keyer can key your radio.

| Command | Result |
|---|---|
| `\S20` | 20 WPM |
| `\F650` | 650 Hz pitch |
| `\L2` | Volume, 0 to 4 |
| `\A` `\B` `\K` `\O` | Iambic A, Iambic B, Manual, Auto |
| `\N` | Swap the paddle |
| `\X` | Keying on or off |
| `\T` | Tune, up to 10 seconds |
| `\C` | Clear waiting text |
| `\PA text` | Store memory A |
| `\MA` | Send memory A |
| `\I` | Status |
| `\H` | Help |

## Look

![Themes](../docs/images/themes.png)

Choose a theme in **Menu > Settings > Themes**. Transcript text size is on the same page.
