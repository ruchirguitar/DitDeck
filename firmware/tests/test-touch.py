"""Run after tools/check-display.py with the same work directory.
Desktop LVGL pointer simulation only. No serial, network, NVS or key output.
"""
from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parents[1]/'IW1RMM_CW_Encoder'
work=Path(sys.argv[1]).resolve()
d=work/'display'
lib=work/'libraries/lvgl'
ui=(root/'InstrumentUI.h').read_text()
ino=(root/(root.name+'.ino')).read_text()
preview=(d/'preview.cpp').read_text()
def part(s,start,end):
    i=s.index(start)
    return s[i:s.index(end,i)]
prefix=preview.split('void run(){')[0].replace('void editor(){\n int idx=7;', 'void editor(int idx){')
cancel=part(ino,'void onMsgEditorCancel(lv_event_t *e) {','void showMsgEditor(int idx) {')
prefix=prefix.replace('void editor(int idx)',cancel+'void editor(int idx)').replace('btnCnl, noop,','btnCnl, onMsgEditorCancel,')
code=prefix+"""
uint32_t millis(){return lv_tick_get();}
bool idle(){return true;}
bool paddleIdle(){return true;}
bool ditOnFlag=false,dahOnFlag=false,manual_ON=false;
atomic<bool> practice{false};
#define portENTER_CRITICAL(x)
#define portEXIT_CRITICAL(x)
void universalStop(){assert(false);}
static void note(const char *,uint32_t ms=1800);
"""+part(ui,'static void refresh(){','static bool storeConfig()')+"""
int saves=0,queued=0,edits=0;
const int MIN_WPM=5, DISP_WPM=0;
void savePreferences(){saves++;}
void calculateMorseTiming(){}
void postDisplay(int,int val){state.wpm=val;refresh();}
struct {template<class T>void print(T){} template<class T>void println(T){}} Serial;
void edit(int i){edits++;editor(i);}
String message(int){return "CQ";}
String expand(String s){return s;}
bool queue(String,bool){queued++;return true;}
"""+part(ino,'void onWpmUp(lv_event_t *e) {','void onVolUp(lv_event_t *e) {')+"""
// Only the tested idle actions are linked. Unexpected actions fail the test.
void operate(int id,bool held){
"""+part(ui,'if(id>=Fav&&id<Fav+3){','if(id>=Slot')+'switch(id){\n'+part(ui,'case Back:', 'case TapPolicy:')
for action in ['Launch','Home','Settings','SendTools','HistoryView','Clock','SpeedDown','SpeedUp','NetworkPage']:
    code+=next(line for line in ui.splitlines() if line.strip().startswith('case '+action+':')).replace('ClockSettings::open()', 'clockFixture::openSettings(nullptr)')+'\n'
code+='default: assert(false);}}\n'+part(ui,'static int hit(', 'static void init(){')+"""
lv_point_t point{};
bool down=false;
void readFinger(lv_indev_drv_t*,lv_indev_data_t *data){
 data->point=point;
 data->state=down?LV_INDEV_STATE_PRESSED:LV_INDEV_STATE_RELEASED;
}
void step(int x,int y,bool touch,int ms=90){
 point={(lv_coord_t)x,(lv_coord_t)y}; down=touch;
 for(int t=0;t<ms;t+=5){lv_tick_inc(5);lv_timer_handler();}
}
void tap(int x,int y,int ms=90){step(x,y,true,ms);step(x,y,false,ms);}
void back(Page dest){tap(21,17);assert(page==dest);}
"""+part(preview,'void run(){',' lv_obj_add_event_cb(obj,')+"""
 surfaceObj=obj;
 lv_obj_clear_flag(obj,LV_OBJ_FLAG_SCROLLABLE);
 lv_obj_add_flag(obj,LV_OBJ_FLAG_CLICKABLE);
 lv_obj_add_event_cb(obj,event,LV_EVENT_ALL,nullptr);
 static lv_indev_drv_t pointer;lv_indev_drv_init(&pointer);
 pointer.type=LV_INDEV_TYPE_POINTER; pointer.read_cb=readFinger; lv_indev_drv_register(&pointer);
 strcpy(nowText,"14:32Z");favNames[0]="CQ";history.append('A');
 for(theme=0;theme<3;theme++){
   nav(Page::Home);step(0,0,false);
   auto feedback=[](int x,int y){
     static unsigned char before[sizeof frame];memcpy(before,frame,sizeof frame);
     step(x,y,true);bool changed=memcmp(before,frame,sizeof frame)!=0;
     step(x,y,false);return changed;
   };
   bool tools=feedback(48,12);assert(page==Page::Tools);back(Page::Home);
   bool clock=feedback(269,14);assert(clockFixture::panel);tap(240,180);assert(!clockFixture::panel);
   bool tape=feedback(160,108);assert(page==Page::History);back(Page::Home);
   for(int i=0;i<20;i++){
     tap(25,214);assert(page==Page::Menu);
     step(265,202,true);step(155,202,true);step(155,202,false);assert(page==Page::Menu);
     tap(265,202);assert(page==Page::Settings);
     back(Page::Menu);back(Page::Home);
   }
   int prior=saves;
   for(int i=0;i<5;i++)tap(288,51,60);
   assert(wpm==27);
   for(int i=0;i<5;i++)tap(31,50,60);
   assert(wpm==22&&saves-prior==10);
   step(56,166,true,1000);assert(!msgEditorBox);
   step(56,166,false);assert(msgEditorBox);
   tap(211,64);assert(!msgEditorBox&&queued==0&&edits==theme+1);
   printf("Theme %d passed. Press feedback status=%d clock=%d transcript=%d\\n",theme,tools,clock,tape);
 }
}
}
int main(){Instrument::run();}
"""
(d/'touch.cpp').write_text(code)
subprocess.run(['c++','-std=c++17','-I.','-I'+str(root),'-I'+str(lib),'touch.cpp','build/liblv.a','-o','touch'],cwd=d,check=True)
subprocess.run(['./touch'],cwd=d,check=True)
