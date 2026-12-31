from pathlib import Path
import subprocess, sys
from PIL import Image
root=Path(__file__).resolve().parents[1]/'IW1RMM_CW_Encoder'
work=Path(sys.argv[1]).resolve()
lib=work/'libraries/lvgl'
assert (lib/'lvgl.h').exists()
d=work/'display'
d.mkdir(exist_ok=True)
def run(*args):
    subprocess.run(args,cwd=d,check=True)
conf=(root/'lv_conf.h').read_text().replace('#define CW_LVGL_O1_POOL 1','').replace('#define LV_TICK_CUSTOM 1','#define LV_TICK_CUSTOM 0')
if not (d/'lv_conf.h').exists() or (d/'lv_conf.h').read_text()!=conf: (d/'lv_conf.h').write_text(conf)
(d/'CMakeLists.txt').write_text('''cmake_minimum_required(VERSION 3.15)
project(display C)
file(GLOB_RECURSE sources "${lib}/src/*.c")
add_library(lv STATIC ${sources})
target_include_directories(lv PUBLIC . "${lib}")
''')
run("cmake","-S",".","-B","build","-Dlib="+str(lib))
run("cmake","--build","build","-j","6")
s=(root/'InstrumentUI.h').read_text()
t=d/'preview.cpp'
ino=(root/'IW1RMM_CW_Encoder.ino').read_text()
wifi=(root/'WifiSta.cpp').read_text()
def body(src,signature):
    start=src.index(signature)
    return src[start:src.index('\n}',start)+2]

import re
clock=(root/'ClockSettings.cpp').read_text()
popups=''.join(body(ino,'void showPopup'+name+'() {') for name in ('PadRev','Beacon','Contest','Farnsworth','Weight'))+body(ino,'void showPopupHscw(int currentWPM) {')
popups=re.sub(r'\bon[A-Z]\w+', 'noop',popups)
t.write_text('''#include "lvgl.h"
#include "InstrumentCore.h"
#include "InstrumentTheme.h"
#include <atomic>
#include <algorithm>
#include <string>
#include <cassert>
using namespace std;
using String=std::string;
namespace WebControl{ struct Snapshot{ int wpm=22,volume=5,freq=650,weight=100,ratio=300;bool key=false,cw=false,tx=true;char mode='B';};bool enabled(){return false;}}
namespace TcpK3ng{bool enabled(){return false;}}
struct {int getFreeHeap(){return 61234;}int getMinFreeHeap(){return 51234;}}ESP;
int beaconIntervalSec=60,contestCounter=27,farnsworthWPM=15,sdState=0,sdCharIndex=0;
bool paddleReversed=false,farnsworthEnabled=false,winkeyMode=false,bleEnabled=false,bleClientConnected=false,sdAvailable=true;
std::atomic<int> qrssMode{0};
std::atomic<unsigned> blePin{0};
constexpr int SD_IDLE=0,SD_PAUSED=1,QRSS_OFF=0;
const char *clockRtcStatus(){return "Absent";}
String sdFileName="EXAMPLE.TXT",sdText="CQ CQ DE VU22PR K";
namespace StationFeed {struct Spot{char call[21],band[9],mhz[17];};struct {char stamp[29],solar[37],bands[37];Spot spots[4];unsigned count;} data{}; enum State {Loading,Empty}; std::atomic<State> status{Empty};}
namespace Instrument {
static History history;static unsigned visibleCount=200;static bool halt=false; static unsigned previewUntil=0;
''' +s[s.index('enum class Page'):s.index('static bool idle()')]+s[s.index('static char nowText'):s.index('static void refresh')]+s[s.index('static lv_area_t rect'):s.index('static void classic')]+'''
static lv_color_t frame[240][320];
static void display(lv_disp_drv_t *d,const lv_area_t *a,lv_color_t *c){
 for(int y=a->y1;y<=a->y2;y++)for(int x=a->x1;x<=a->x2;x++)frame[y][x]=*c++;
 lv_disp_flush_ready(d);
}
static lv_obj_t *popupBox,*popupValueLabel,*msgEditorBox,*msgEditorTA,*msgEditorKb;
static int screenWidth=320,screenHeight=240;
static float tempRatio,dahRatio=3;
static void noop(lv_event_t*){}
static const char *msgNames[]={"CQ"};
static const char *editorTitle(int){return "Reply";}
''' +body(wifi,'lv_obj_t *createEditorKeyboard(')+body(ino,'lv_obj_t *createPopupBase(const char *title) {')+body(ino,'void showPopupRatio() {').replace('onRatioMinus','noop').replace('onRatioPlus','noop').replace('onRatioSave','noop').replace('onPopupCancel','noop')+'''
void editor(){
 int idx=7;
 String current="CQ TEST {MYCALL}";
''' +body(ino,'void showMsgEditor(int idx) {').split('// Overlay fullscreen 320x240')[1].replace('onMsgEditorSave','noop').replace('onMsgEditorCancel','noop')+'''
static int wpm=22,tempFarnsworthWPM,tempHscwWPM,tempBeacon,tempContest;
static float spacing_Weight=1,tempWeight;
static bool tempPadRev;
static lv_obj_t *popupHscwLabel,*popupHscwSlider,*popupFarnsworthLabel1,*popupFarnsworthLabel2;
#define LOCK()
#define UNLOCK()
#define constrain(x,a,b) std::clamp(x,a,b)
''' +popups+'''
namespace clockFixture {
bool ntpEnabled(){return true;}bool ntpSetEnabled(bool){return true;}
void ntpRequestSync(){}bool wifiStaTcpAddress(){return true;}
const char *ntpStatus(){return "Synced";}
namespace ClockSettings{void refresh();const char *setUtc(const char*){return "OK";}}
bool saveBool(const char*,bool){return true;}
bool saveOffset(int){return true;}
''' +clock[clock.index('std::atomic<int> baseOffset'):clock.index('bool saveBool(')]+clock[clock.index('void closePanel()'):clock.index('\n}\nnamespace ClockSettings')]+'''
namespace ClockSettings{
void formatDisplay(char *out,size_t size){snprintf(out,size,"14:32 UTC");}
''' +body(clock,'void refresh() {')+'''
}
}
void run(){
 lv_init();static lv_color_t pixels[3200];static lv_disp_draw_buf_t buf;lv_disp_draw_buf_init(&buf,pixels,nullptr,3200);
 static lv_disp_drv_t drv;lv_disp_drv_init(&drv);drv.flush_cb=display;drv.draw_buf=&buf;drv.hor_res=320;drv.ver_res=240;
 auto *disp=lv_disp_drv_register(&drv);InstrumentTheme::install(drv);auto *obj=lv_obj_create(lv_scr_act());lv_obj_remove_style_all(obj);lv_obj_set_size(obj,320,240);
 lv_obj_add_event_cb(obj,[](lv_event_t *e){dc=lv_event_get_draw_ctx(e);InstrumentTheme::nativePanel=true;layout();InstrumentTheme::nativePanel=false;},LV_EVENT_DRAW_MAIN_END,nullptr);
 strcpy(dualClock,"14:32 UTC   20:02 Local");strcpy(nowText,"14:32Z");myCall="VU22PR";favNames[0]="CQ";favNames[1]="RST";favNames[2]="Reply";
 for(char c:std::string("N0CALL DE VU22PR/P TNX FER CALL UR RST 579 579 RIG QRP BT   KEY DITDECK HW CPY? N0CALL KN"))history.append(c);
 preview="CQ CQ DE VU22PR K";rhythm={{200,67,67,123,200,67,67},7};
 for(theme=0;theme<3;theme++)for(int n=0;n<=int(Page::Presets)+1;n++){
   bool tx=n>int(Page::Presets);
   state.key=state.cw=tx;waiting=tx?12:0;activeFav=tx?Fav:0;
   strcpy(nextText,tx?"CQ DE VU22PR K":"");
   page=tx?Page::Home:Page(n);lv_obj_invalidate(obj);lv_refr_now(disp);
   assert(count>0&&count<30);
   for(int i=0;i<count;i++){
    auto &a=hits[i].box;
    assert(a.x1>=0&&a.x2<320&&a.y1>=0&&a.y2<240);
    for(int j=0;j<i;j++)assert(!_lv_area_is_on(&a,&hits[j].box));
   }
   char path[96];snprintf(path,sizeof path,"%d-%d.rgb",theme,n);
   FILE *fp=fopen(path,"wb");fwrite(frame,sizeof(frame),1,fp);fclose(fp);
 }
 auto capture=[&](int id){
   lv_obj_invalidate(lv_scr_act());lv_refr_now(disp);
   char path[96];snprintf(path,sizeof path,"%d-%d.rgb",theme,id);
   FILE *fp=fopen(path,"wb");fwrite(frame,sizeof(frame),1,fp);fclose(fp);
   assert(lv_mem_test()==LV_RES_OK);
 };
 state.key=state.cw=false;waiting=activeFav=0;*nextText=0;
 for(theme=0;theme<3;theme++){
   page=Page::Timing;showPopupRatio();capture(32);lv_obj_del(popupBox);
   editor();capture(33);lv_keyboard_set_mode(msgEditorKb,LV_KEYBOARD_MODE_USER_2);capture(34);lv_obj_del(msgEditorBox);
   showPopupPadRev();capture(41);lv_obj_del(popupBox);
   showPopupBeacon();capture(42);lv_obj_del(popupBox);
   showPopupContest();capture(43);lv_obj_del(popupBox);
   showPopupFarnsworth();capture(44);lv_obj_del(popupBox);
   showPopupWeight();capture(45);lv_obj_del(popupBox);
   showPopupHscw(65);capture(46);lv_obj_del(popupBox);
   clockFixture::openSettings(nullptr);capture(47);
   clockFixture::openManual(nullptr);lv_textarea_set_text(clockFixture::entry,"29122026143200");capture(48);
   clockFixture::closePanel();
   page=Page::Home;state.tx=false;capture(49);assert(hits[0].action==Output);
   state.tx=true;capture(50);assert(hits[0].action==SendTools);
   page=Page::Network;bleEnabled=true;blePin=482913;capture(51);bleEnabled=false;blePin=0;
   page=Page::Home;history.clear();for(int k=0;k<116;k++)history.append('W');
   config.density=1;capture(35);config.density=0;
   page=Page::Preview;preview=string(104,'W');capture(36);
   page=Page::History;capture(37);
   for(int bank=0;bank<3;++bank){
     page=Page::Memories;cursor=2+bank;capture(38+bank);
     for(int i=0;i<4;i++)assert(hits[3+i].action==Slot+7+bank*4+i);
   }
 }
}
}
int main(){Instrument::run();}
''')

run('c++','-std=c++17','-I.','-I'+str(root),'-I'+str(lib),'preview.cpp','build/liblv.a','-o','preview')
run('./preview')

out=Image.new('RGB',(972,1464),'#727784')
for i,(theme,n) in enumerate([(0,0),(1,0),(2,0),(0,31),(1,31),(2,31),(0,1),(0,2),(0,3),(0,6),(0,8),(0,10),(0,11),(0,12),(0,16),(0,17),(0,19),(0,26)]):
 b=(d/f'{theme}-{n}.rgb').read_bytes()
 out.paste(Image.frombytes('RGB',(320,240),b,'raw','BGR;16'),(324*(i%3),244*(i//3)))
out.save(sys.argv[2])
for title,pages in [('Dialogs',[32,33,34,47,48,41,42,43,44,45,46]),('Wide-text',[35,36,37]),('All-screens',range(32))]:
 out=Image.new('RGB',(972,244*len(pages)),'#727784')
 for y,n in enumerate(pages):
  for i in range(3):
   b=(d/f'{i}-{n}.rgb').read_bytes()
   out.paste(Image.frombytes('RGB',(320,240),b,'raw','BGR;16'),(324*i,244*y))
 out.save(Path(sys.argv[2]).with_name(title+'.png'))
