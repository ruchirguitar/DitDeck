#pragma once
#include <stdint.h>

// Levels 4, 6, 8, 10 match the nominal peaks of the four original DAC scales.
namespace Sidetone {
constexpr uint8_t peak[] = {0,2,4,8,16,23,32,45,64,90,127};
constexpr int clampLevel(int v){return v<0?0:v>10?10:v;}
constexpr int fromLegacy(int v){return v<=0?0:v>=4?10:2*v+2;}
constexpr int legacy(int v){return v<=0?0:v<=4?1:v/2-1;}
constexpr int fromStored(int v){return v>=1&&v<=4?fromLegacy(5-v):0;}
constexpr int profile(int v){return v>=128&&v<=138?v-128:fromStored(v);}
constexpr uint32_t rate=20000;
constexpr uint32_t increment(unsigned hz){return (uint64_t(hz)<<32)/rate;}

// Each element fades between 0 V and its own bias. The bias is only as high as the
// level needs, because supply noise on the DAC output grows with its voltage.
constexpr int fade=80;    // 4 ms raised cosine
constexpr int margin=6;   // keeps the waveform off the bottom DAC codes
struct Voice {
  int8_t wave[256]{};
  uint16_t shape[fade+1]{}; // Q15, 0 to 32767
  uint32_t phase=0, step=0;
  int level=0;            // Q8 peak
  int env=0;              // index into shape, 0 is silent at 0 V
  inline __attribute__((always_inline)) uint8_t sample(bool on,int target){
    if(on){
      if(!env){level=target;phase=0;}
      if(env<fade)++env;
      // A volume change while sounding slews by one DAC code per sample.
      const int delta=target-level;
      level+=delta>256?256:delta<-256?-256:delta;
    }else if(env)--env;
    int bias=level+(margin<<8);
    if(bias>128<<8)bias=128<<8;
    const uint32_t value=bias+wave[phase>>24]*level/127;
    phase+=step;
    return (value*shape[env]+(1u<<22))>>23;
  }
};
}
