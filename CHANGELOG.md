# Changelog

## alpha3-dev.4, 31 December 2026

Transmit safety:

- Radio output (TX) is off at every start. Tap **TX OFF** on the home screen, then hold the red button to turn it on.
- Tune stops by itself after 10 seconds.
- A key held for 10 seconds, or a paddle held for 20 seconds without a break, stops all sending and turns TX off. Long QRSS elements are allowed their full length.
- Bluetooth needs a six-digit PIN, shown on the CYD when a phone connects. A new PIN is made for every pairing.
- If a paired phone disconnects, anything it started is stopped.

Runs on a real CYD. Start-up, screen, sound, radio output off at start and the 10-second Tune limit are confirmed. The paddle limit, Bluetooth PIN and KEY output still need detailed testing.

## alpha3-dev.3, 31 December 2026

Changes from IW1RMM CW Encoder 7.8.0:

- New touchscreen interface with three themes
- Three-line transcript and send history
- My Fist timing practice
- Three memory banks, favourites and operating profiles
- Ten volume levels plus mute, with much quieter low levels
- Speaker output switched off between Morse elements, which removes the hum
- Band and DX snapshot read from the SD card
- English text on the device and web page

Hardware added:

- Keyer board v1.0 with an optocoupler output, pull-ups on both paddle inputs and noise filters
- Battery case draft, not built or tested

Known limits:

- Keying is on at every start (fixed in dev.4)
- Paddle input, key output timing and STOP still need testing on finished hardware
- The jack outline printed on board v1.0 is about 3 mm shorter than the real jack. The solder holes follow the jack datasheet.
