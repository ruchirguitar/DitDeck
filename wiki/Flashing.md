# Flashing the firmware

Unplug the radio first.

**Easiest way:** open the [web installer](https://ruchirguitar.github.io/DitDeck/#install) in Chrome or Edge on a computer. It needs no other software. It has not been tested on a board yet, so use the steps below if it fails.

For the steps on this page you need a computer, a USB data cable and Python.

## Install the tool

```bash
python3 -m pip install --upgrade "esptool>=5"
```

On Windows, use `py` in place of `python3`. Some CYDs also need a [CH340 USB driver](https://www.wch-ic.com/downloads/CH341SER_EXE.html).

## Find the port

| System | How | Looks like |
|---|---|---|
| macOS | `ls /dev/cu.*` | `/dev/cu.usbserial-110` |
| Linux | `ls /dev/ttyUSB*` | `/dev/ttyUSB0` |
| Windows | Device Manager, Ports | `COM5` |

Run the command before and after you plug the CYD in. The new entry is your board. Use it in place of `PORT` below.

## Choose a file

The files are in [`firmware/release`](../firmware/release).

| Your CYD has | File | Settings |
|---|---|---|
| Anything else, or you are not sure | `ditdeck-alpha3-dev.4-full.bin` | Erased |
| DitDeck or IW1RMM CW Encoder 7.8.0 | `ditdeck-alpha3-dev.4-app.bin` | Kept |

## Back up first

This saves everything on the board, so you can go back.

```bash
python3 -m esptool --chip esp32 --port PORT --baud 230400 read-flash 0 0x400000 cyd-backup.bin
```

The backup can contain your Wi-Fi password. Do not share it.

## New board

```bash
python3 -m esptool --chip esp32 --port PORT --baud 230400 write-flash 0x0 ditdeck-alpha3-dev.4-full.bin
```

## Update

```bash
python3 -m esptool --chip esp32 --port PORT --baud 230400 write-flash 0x10000 ditdeck-alpha3-dev.4-app.bin
```

Wait for `Hash of data verified`. The board then restarts by itself.

## If it does not work

- **Cannot connect:** hold BOOT, tap RST, release BOOT and try again.
- **Fails part way:** use `--baud 115200`. One of our boards was reliable at 230400 and failed at 460800.
- **No port:** try another cable. Many USB cables only carry power.
- **Wrong or inverted colours:** the board probably has an ST7789 display, which is not supported.

## First start

1. Go to **Menu > Settings > Calibrate touch** and tap the targets if touch feels off.
2. Go to **Menu > Station** and set your callsign.
3. Go to **Menu > Settings > Keyer** and set the mode, pitch and volume.

## Check the download

```bash
shasum -a 256 -c SHA256SUMS
```

Run it inside the `release` folder. Every line should end in `OK`.

## Build from source

The bundled libraries are in `firmware/vendor/libraries.zip`. You also need XPT2046_Touchscreen, DacESP32 and ESP32 core 3.3.10. Arduino settings: ESP32 Dev Module, DIO, 40 MHz, 4 MB, Huge APP. The exact options and the NimBLE flags are in [`build-mac.sh`](../firmware/tools/build-mac.sh). That script expects the ESP32 packages in the Arduino IDE's cache on a Mac.
