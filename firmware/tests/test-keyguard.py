"""Run the real transmit-safety code from the sketch with a simulated clock, key and paddle."""
from pathlib import Path
import subprocess, tempfile
root = Path(__file__).resolve().parents[1]/'IW1RMM_CW_Encoder'
ino = (root/'IW1RMM_CW_Encoder.ino').read_text()
def part(start, end):
    i = ino.index(start)
    return ino[i:ino.index(end, i)]
state = part('// Off at every start.', 'static bool trainerSerialBusy')
guard = part('static void setRfHigh() {', '#define LOCK()')
tone = part('void morseToneOn(int ms) {', 'void morseToneOff(')
ble = part('static bool bleLine(', 'void checkSerialBle()')
task = part('    if (tuneOn && !tuneWasOn) {', '    // BEACON')
code = r'''
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <string>
#include "KeyGuard.h"
#define CHECK(x) do{if(!(x)){printf("FAIL line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
#define IRAM_ATTR
#define MORSE_OUT 27
#define portENTER_CRITICAL(x)
#define portEXIT_CRITICAL(x)
#define portENTER_CRITICAL_ISR(x)
#define portEXIT_CRITICAL_ISR(x)
#define LOCK()
#define UNLOCK()
#define portTICK_PERIOD_MS 1
enum {LOW,HIGH}; enum {DISP_TX_LED,DISP_TUNE}; enum {QRSS_OFF,QRSS_30=30};
struct W1tc; static struct {uint32_t out=0; struct {uint32_t *o;void operator=(uint32_t v){*o&=~v;}} out_w1tc{&out};} GPIO;
static void digitalWrite(int p,int v){if(v)GPIO.out|=1u<<p;else GPIO.out&=~(1u<<p);}
static bool key(){return GPIO.out>>MORSE_OUT&1;}
static uint32_t now=0, highMs=0; static bool closed=false, stalled=false;
static uint32_t millis(){return now;}
static bool paddleIdle(){return !closed;}
namespace Instrument{std::atomic<bool> halt{false},practice{false};std::atomic<uint32_t> previewUntil{0};}
namespace Trainer{enum class Phase{Off,Stopping};static bool active(){return false;}static Phase phase(){return Phase::Off;}}
namespace WebControl{constexpr uint32_t SessionBit=0x80000000u;}
namespace Sidetone{static void play(int,int){}static void silence(){}}
static std::atomic<int> callMode{0}, qrssMode{QRSS_OFF}; static std::atomic<uint32_t> tcpTuneOwner{0};
static uint32_t morseTcpSession=0; static bool tcpElementAllowed(){return true;}
static bool isMuted=false,isTuneMode=false,beaconActive=false,bleStartedCw=false; static int volumeLevel=5,audioTone=600;
static void postDisplay(int,int){}
using String=std::string; static String buffer;
''' + state + guard + r'''
static void tick(uint32_t ms){while(ms--){++now;keyGuardTick();if(key())++highMs;}}
static void vTaskDelay(int ms){tick(ms);}
static void morseDelay(uint32_t ms){while(ms--&&!Instrument::halt)tick(1);}
''' + tone + r'''
static bool ditOnFlag=false,dahOnFlag=false,manual_ON=false,paddleChar=false;
static int mode=0; // 0 straight key, 1 repeating dits
static void printDitDah(){}
static void checkPaddle(){
  if(mode==0){if(closed&&!manual_ON){setRfHigh();manual_ON=true;}else if(!closed&&manual_ON){digitalWrite(MORSE_OUT,LOW);manual_ON=false;}}
  else if(closed)morseToneOn(60),morseDelay(60);
}
static void run(uint32_t ms){
  static bool tuneWasOn=false; static KeyGuard::Hold tuneHold,leverHold;
  const uint32_t end=now+ms;
  while(int32_t(end-now)>0){
    if(Instrument::halt){tuneWasOn=false;tuneHold={};leverHold={};digitalWrite(MORSE_OUT,LOW);if(paddleIdle()){Instrument::halt=false;manual_ON=false;isTuneMode=false;tcpTuneOwner=0;}tick(2);continue;}
    bool tuneOn=isTuneMode||tcpTuneOwner, bufEmpty=true, beacon=false;
''' + task + r'''
    tick(2);
  }
}
static String next; static void processK3ngLine(String,uint32_t){if(next=="tune")isTuneMode=!isTuneMode;else if(next=="beacon")beaconActive=true;else buffer+=next;}
''' + ble + r'''
static void reset(){closed=false;run(50);txEnabled=true;keyTrip=0;highMs=0;}
int main(){
  using namespace KeyGuard;
  // Power-up: nothing reaches the radio until TX is enabled.
  CHECK(!txEnabled);
  mode=0;closed=true;run(500);CHECK(!highMs);closed=false;run(50);
  isTuneMode=true;run(12000);CHECK(!highMs&&!isTuneMode&&keyTrip==TuneDone);
  // Normal straight keying is untouched, including a 9 s press.
  reset();closed=true;run(9000);CHECK(key()&&!keyTrip);closed=false;run(50);CHECK(!key()&&txEnabled);
  // Held key: released at 10 s, TX off, and stays off after release.
  reset();closed=true;run(30000);CHECK(!key()&&highMs<=KeyMs&&highMs>KeyMs-20&&keyTrip==KeyHeld&&!txEnabled);
  closed=false;run(50);highMs=0;closed=true;run(500);CHECK(!highMs);
  // The interrupt alone releases the key when the Morse task is stuck.
  reset();setRfHigh();CHECK(key());tick(KeyMs+5);CHECK(!key()&&!txEnabled&&Instrument::halt);run(50);
  // Paddle stuck: separate dits stop at 20 s.
  reset();mode=1;closed=true;run(19000);CHECK(txEnabled&&!keyTrip);run(2000);CHECK(!txEnabled&&keyTrip==LeverHeld&&!key());
  highMs=0;run(5000);CHECK(!highMs);
  // Releasing between characters restarts the paddle limit.
  reset();for(int i=0;i<12;i++){closed=true;run(5000);closed=false;run(20);}CHECK(txEnabled&&!keyTrip);
  // Tune stops at 10 s and leaves TX enabled. A second Tune works. TCP Tune has the same limit.
  mode=0;for(int remote=0;remote<2;remote++)for(int again=0;again<2;again++){
    reset();if(remote)tcpTuneOwner=7;else isTuneMode=true;run(15000);
    CHECK(!key()&&!isTuneMode&&!tcpTuneOwner&&txEnabled&&keyTrip==TuneDone&&highMs>9900&&highMs<=TuneMs+10);}
  reset();isTuneMode=true;run(3000);CHECK(key());isTuneMode=false;run(20);CHECK(!key()&&!keyTrip);
  // Automatic elements: 100 WPM, 5 WPM and QRSS30 dahs keep their full length.
  for(int ms:{12,720,18000,90000}){reset();morseToneOn(ms);CHECK(int(highMs)>=ms-1&&int(highMs)<=ms&&txEnabled&&!keyTrip&&keyLimitMs==KeyMs);}
  // Millisecond counter wrap.
  now=UINT32_MAX-4000;reset();isTuneMode=true;run(15000);CHECK(!key()&&highMs>9900&&highMs<=TuneMs+10);
  // Remember only CW that Bluetooth itself started.
  reset();next="";CHECK(!bleLine("x")&&!bleStartedCw);
  buffer="LOCAL";CHECK(!bleLine("x")&&!bleStartedCw);
  next="tune";CHECK(bleLine("x")&&bleStartedCw&&isTuneMode);bleStartedCw=false;
  CHECK(!bleLine("x")&&!bleStartedCw&&!isTuneMode);
  next="beacon";CHECK(bleLine("x")&&bleStartedCw);bleStartedCw=false;next="CQ";CHECK(bleLine("x")&&bleStartedCw);
  puts("PASS TX off at start, key, paddle and Tune limits, stalled task, QRSS lengths, BLE ownership");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d/'guard.cpp').write_text(code)
    subprocess.run(['c++','-std=c++17','-I'+str(root),'guard.cpp','-o','guard'], cwd=d, check=True)
    subprocess.run(['./guard'], cwd=d, check=True)
