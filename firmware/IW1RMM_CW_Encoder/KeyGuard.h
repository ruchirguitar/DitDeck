// DitDeck key-down limits, GPL-3.0. No hardware dependencies, so it can be tested on a computer.
#pragma once
#include <cstdint>
namespace KeyGuard {
constexpr uint32_t KeyMs = 10000;       // Straight key or any single element
constexpr uint32_t TuneMs = 10000;      // Tune
constexpr uint32_t MarginMs = 1000;     // Backup margin for elements with a known length
constexpr uint32_t LeverMs = 20000;     // Paddle closed without a break
enum Reason : uint8_t { None, TuneDone, KeyHeld, LeverHeld };

// Automatic elements can be longer than KeyMs in QRSS. Allow their own length.
constexpr uint32_t elementLimit(uint32_t ms) { return ms + MarginMs > KeyMs ? ms + MarginMs : KeyMs; }

// Called once per millisecond from the timer interrupt.
struct Counter {
  uint32_t high = 0;
  __attribute__((always_inline)) inline bool sample(bool keyed, uint32_t limit) {
    if (!keyed) { high = 0; return false; }
    return ++high >= limit;
  }
};

// Called from the Morse task with millis().
struct Hold {
  bool held = false;
  uint32_t since = 0;
  bool sample(bool active, uint32_t now, uint32_t limit) {
    if (!active) { held = false; return false; }
    if (!held) { held = true; since = now; }
    return now - since >= limit;
  }
};
}
