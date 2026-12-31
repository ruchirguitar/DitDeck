// Host simulation of the sidetone output state machine with fake RTC registers.
// Needs an include directory with empty soc/soc.h and soc/rtc_io_reg.h.
#include <initializer_list>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#define BIT(n) (1u<<(n))
#define IRAM_ATTR
#define RTC_IO_PDAC2_RDE BIT(28)
#define RTC_IO_PDAC2_RUE BIT(27)
#define RTC_IO_PDAC2_DAC_M (0xffu<<19)
#define RTC_IO_PDAC2_XPD_DAC BIT(18)
#define RTC_IO_PDAC2_DAC_XPD_FORCE BIT(10)
#define RTC_GPIO_ENABLE_W1TS_S 14
enum {RTC_IO_PAD_DAC2_REG,RTC_GPIO_ENABLE_W1TS_REG,RTC_GPIO_ENABLE_W1TC_REG,RTC_GPIO_OUT_W1TC_REG};
#define CHECK(x) do{if(!(x)){printf("FAIL line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static uint32_t pad=0,en=0,out=~0u;
static void REG_WRITE(int r,uint32_t v){
  if(r==RTC_IO_PAD_DAC2_REG)pad=v;
  if(r==RTC_GPIO_ENABLE_W1TS_REG)en|=v;
  if(r==RTC_GPIO_ENABLE_W1TC_REG)en&=~v;
  if(r==RTC_GPIO_OUT_W1TC_REG)out&=~v;
  // The DAC and the output driver must never fight over the pad.
  CHECK(!((pad&RTC_IO_PDAC2_XPD_DAC)&&(en&BIT(21))));
}
static uint32_t REG_READ(int){return pad;}
#define REG_SET_FIELD(r,f,v) do{CHECK((v)>=0&&(v)<256);pad=(pad&~RTC_IO_PDAC2_DAC_M)|(uint32_t(v)<<19);}while(0)
typedef int portMUX_TYPE;
#define portMUX_INITIALIZER_UNLOCKED 0
#define portENTER_CRITICAL(x) (void)(x)
#define portEXIT_CRITICAL(x) (void)(x)
static bool dacWrite(int,int){pad|=RTC_IO_PDAC2_XPD_DAC|RTC_IO_PDAC2_DAC_XPD_FORCE;return true;}
static int fake;
static int *timerBegin(int){return &fake;}
static void timerAttachInterrupt(int*,void(*)()){}
static void timerAlarm(int*,int,bool,int){}
#include "../IW1RMM_CW_Encoder/SidetoneOutput.h"
using namespace Sidetone;
static bool parked(){return !(pad&(powerBits|RTC_IO_PDAC2_DAC_M))&&(pad&RTC_IO_PDAC2_RDE)&&(en&padBit)&&!(out&padBit);}
static int code(){return (pad>>19)&255;}
static void run(int ms){for(int i=0;i<ms*20;i++)tick();}
int main(){
  CHECK(padBit==BIT(21));
  CHECK(begin()&&parked());
  run(1000);CHECK(parked());
  play(600,0);run(50);CHECK(parked());        // muted tone never wakes the DAC
  for(int level=1;level<=10;level++){
    const int p=peak[level],b=p+margin>128?128:p+margin;
    play(600,level);tick();CHECK(!parked()&&code()<=1); // starts from 0 V
    run(10);
    int lo=255,hi=0;for(int i=0;i<2000;i++){tick();if(code()<lo)lo=code();if(code()>hi)hi=code();}
    CHECK(abs(hi-(b+p))<=1&&abs(lo-(b-p))<=1&&lo>=1);
    silence();
    int last=code(),step=0,n=0;
    while(!parked()){tick();if(!parked()){int d=abs(code()-last);if(d>step)step=d;last=code();}CHECK(++n<=fade+1);}
    CHECK(last==0);                           // reaches 0 V before switching off
    printf("level %2d bias %3d off after %.1f ms, largest fade step %d codes\n",level,b,n/20.0,step);
    run(100);CHECK(parked());
  }
  for(int ms:{1,2,12,20,60}){                 // short dits, every gap is quiet
    for(int k=0;k<20;k++){play(600,5);run(ms);CHECK(!parked());silence();run(5);CHECK(parked());}
  }
  play(600,5);run(20);silence();run(2);CHECK(!parked());
  play(600,5);run(20);CHECK(voice.env==fade);silence();run(5);CHECK(parked()); // restart mid fade
  play(600,10);run(20);adjust(1);run(10);CHECK(voice.level==peak[1]<<8);       // volume change
  adjust(0);run(5);CHECK(parked());           // volume 0 while sounding
  puts("PASS idle low, mute, levels, silent gaps, short dits, restart, volume change");
}
