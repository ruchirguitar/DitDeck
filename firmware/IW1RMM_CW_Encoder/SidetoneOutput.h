#pragma once
#include "Sidetone.h"
#include <soc/rtc_io_reg.h>
#include <soc/soc.h>
#include <math.h>

// CYD speaker is DAC2 on GPIO26. Only this ISR writes the DAC after setup.
// No allocations, floating point, locks or flash lookups on the sample path.
namespace Sidetone {
static Voice voice;
// ESP32 LX6 reads one naturally aligned internal-RAM word per interrupt.
// Serialize task writers so a volume edit cannot undo a concurrent stop.
alignas(4) static volatile uint32_t request=0;
static portMUX_TYPE writers=portMUX_INITIALIZER_UNLOCKED;
// Drive the pad low when the DAC is off. The amplifier is always powered, so a
// floating or weakly pulled input would pick up noise. The ISR owns DAC2 after
// begin. Never allocate or detach a peripheral in the ISR.
static constexpr uint32_t padBit=1u<<(RTC_GPIO_ENABLE_W1TS_S+7); // GPIO26 is RTC GPIO 7
static constexpr uint32_t powerBits=RTC_IO_PDAC2_DAC_XPD_FORCE|RTC_IO_PDAC2_XPD_DAC;
static inline __attribute__((always_inline)) void park(){
  REG_WRITE(RTC_IO_PAD_DAC2_REG,(REG_READ(RTC_IO_PAD_DAC2_REG)&
      ~(powerBits|RTC_IO_PDAC2_DAC_M|RTC_IO_PDAC2_RUE))|RTC_IO_PDAC2_RDE);
  REG_WRITE(RTC_GPIO_ENABLE_W1TS_REG,padBit);
}
static inline __attribute__((always_inline)) void wake(){
  // Release the output driver before the DAC takes over the pad.
  REG_WRITE(RTC_GPIO_ENABLE_W1TC_REG,padBit);
  REG_WRITE(RTC_IO_PAD_DAC2_REG,(REG_READ(RTC_IO_PAD_DAC2_REG)&~RTC_IO_PDAC2_RDE)|powerBits);
}
static bool awake=false;
static void IRAM_ATTR tick(){
  const uint32_t cmd=request;
  if(cmd){
    if(!awake){wake();awake=true;}
    voice.step=cmd&0xffffff00u;
  }else if(!awake)return;
  const int output=voice.sample(cmd!=0,int(cmd&255u)<<8);
  REG_SET_FIELD(RTC_IO_PAD_DAC2_REG,RTC_IO_PDAC2_DAC,output);
  // Power down after every element. An idle DAC passes supply hum to the amplifier.
  if(!cmd&&!voice.env){park();awake=false;}
}
static bool begin(){
  for(int i=0;i<256;i++)voice.wave[i]=lroundf(127*sinf(2*M_PI*i/256));
  for(int i=0;i<=fade;i++)voice.shape[i]=lroundf(32767*(1-cosf(M_PI*i/fade))/2);
  if(!dacWrite(26,0))return false;
  REG_WRITE(RTC_GPIO_OUT_W1TC_REG,padBit); // output latch low before enabling it
  park();
  auto *timer=timerBegin(1000000);
  if(!timer)return false;
  timerAttachInterrupt(timer,&tick);
  timerAlarm(timer,1000000/rate,true,0);
  return true;
}
static void publish(uint32_t cmd){
  portENTER_CRITICAL(&writers);
  request=cmd;
  portEXIT_CRITICAL(&writers);
}
static void play(int hz,int level){
  publish(level>0?(increment(hz)&0xffffff00u)|peak[clampLevel(level)]:0u);
}
static void silence(){publish(0);}
static void adjust(int level){
  portENTER_CRITICAL(&writers);
  const uint32_t old=request;
  if(old)request=level?(old&0xffffff00u)|peak[clampLevel(level)]:0u;
  portEXIT_CRITICAL(&writers);
}
}
