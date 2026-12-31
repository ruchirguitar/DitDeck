// Precision Instrument • VU22PR redesign of Mauri IW1RMM's CYD keyer.
// GPL-3.0. Included once after the original sketch's definitions.
// One LVGL event surface. Never hold the Morse mutex during a draw or NVS write.
#pragma once
#include "StationFeed.h"
namespace Instrument {
enum class Page : uint8_t { Home, Menu, Memories, Banks, Preview, Letters, Symbols, History,
 Tools, Beacon, Contest, Settings, Keyer, Themes, Profiles, Station, Player, Fist, Result,
 Tune, Enable, Reset, About, Network, Density, Erase, Timing, Plan, Audio, Reminder, Presets };
enum Action {
 None, Back, Home, Launch, Banks, Memories, HistoryView, Log, Train, Analyze, Station, Contest,
 Settings, Player, SendTools, ThemePage, ProfilePage, KeyerPage, TimingPage, NetworkPage,
 Legacy, Wireless, Clock, Radio, SerialMode, Calibrate, About, SwitchMode, SpeedDown, SpeedUp,
 PitchDown, PitchUp, Softer, Louder, Ratio, Weight, Reverse, Farn, Qrss, Fast,
 Stop, Clear, Output, ConfirmOutput, Tune, StartTune, Beacon, Interval, ArmBeacon,
 Counter, Exchange, RepeatExchange, Reset, ConfirmReset, Previous, Next, Density, Erase,
 ConfirmErase, Letters, Symbols, Compose, Send, Edit, Pin, Repeat, PickFile, Play, Pause,
 Slower, Faster, StationCall, Contact, Report, Reminder, RestartID, TapKey, Retry, Plan,
 UseTemplate, Label, BankEdit=275, Spot0=230, ReloadFeed=240,
 Fav=100, Slot=110, Bank=270, Style=130, Profile=140, Width=150, Letter=160, Symbol=200, SaveProfile=220, AudioPage=250, PreviewTone, PreviewSwitch, MinuteUp, MinuteDown, QuickCQ, Sample, Standard, High, Presets, TapPolicy
};
static_assert(Slot+19<=Style && Fav+3<=Slot && Bank+3<=BankEdit && TapPolicy<Bank && Letter+26<=Symbol,
              "Touch action ranges must be disjoint");
struct Hit {lv_area_t box; int action;};
static Hit hits[30];
static int count=0,pressed=None,selected=0,letterPage=0;
static uint32_t started=0,noticeEnd=0,idStart=0;
static uint16_t historyOffset=0;
static Page page=Page::Home,fromPreview=Page::Memories;
static lv_obj_t *surfaceObj=nullptr;
static lv_draw_ctx_t *dc=nullptr;
static const char *notice=nullptr;
static char nextText[34]={};
static bool hidden=false,customExchange=false;
static Rhythm rhythm;
static uint32_t releasedAt=0;
static uint16_t refDit=67;
static const char *const themeNames[]={"Precision Instrument","Modern Minimal","Field Professional"};
static const char *const banks[]={"Everyday","Field","Contest"};
static const char *const profiles[]={"Home","Portable","Contest"};
static const char *const signs[]={"<AR>","<SK>","<BT>","<KN>","<AS>","<SN>","<HH>","<CL>"};
static const char *const labels[]={"CQ","NAME","ANT/RIG","QTH","RST","TEST","MACRO",
 "Reply","73","Rig","Info","CQ POTA","Park","TU","QTH/P","CQ TEST","Exchange","Thanks","Again"};
static const char *const defaults[]={"{CALL} DE {MYCALL} UR RST {RST} {RST} BK", "TNX QSO 73 <SK>", "", "", "CQ POTA DE {MYCALL}/P K", "", "TU 73 QRZ?", "",
 "CQ TEST {MYCALL}", "{CALL} 5NN {NR}", "TU {MYCALL} TEST","AGN NR?"};
struct Config {
 uint8_t version=1,bank=0,density=0,idMinutes=10;
 uint8_t slots[3][3]={{0,4,7},{11,12,13},{15,16,17}};
};
static Config config;
static int activeProfile=-1;
static bool previewEnabled=true, tapQueues=false;
static char solarNow[37]={};
static char dualClock[48]="--:-- UTC    --:-- Local";
static unsigned remaining=600;
static String sentReport;
static bool expiredFeed=false;
static unsigned editMinutes=10;
static Page historyOrigin=Page::Home;
static Page audioOrigin=Page::Timing;
static uint8_t order[3][4]={{7,8,9,10},{11,12,13,14},{15,16,17,18}};
static String myCall,call,rst="599",compose,lastMessage,lastExchange,preview;
static String favNames[3];
static int cursor=0,activeFav=0;
static unsigned previewOffset=0;
static String bankLabels[4];
static char beaconText[34];
static bool idle(){
 LOCK();
 bool ok=!previewUntil&&!halt&&!adminSdBusy&&!morseBufferBusy && !callMode && !Trainer::active() && !tcpMorse.length() &&
   !buffer.length() && !isTuneMode && !beaconActive && !tcpTuneOwner.load() &&
   !cwOutputActive.load() && sdState==SD_IDLE && paddleIdle() && !manual_ON &&
   !ditOnFlag && !dahOnFlag && !paddleChar && !stopRequested;
 UNLOCK();
 return ok;
}
static char nowText[12]="--:--";
static WebControl::Snapshot state{};
static unsigned waiting=0;
static bool tuning=false,beaconing=false;
static unsigned countdown=0;
static const char *modeLabel(){
 return state.mode=='A'?"IAMBIC A":state.mode=='B'?"IAMBIC B":state.mode=='K'?"MANUAL":state.mode=='U'?"ULTIMATIC":"AUTO" ;
}
static void refresh(){if(surfaceObj)lv_obj_invalidate(surfaceObj);}
static void note(const char *msg,uint32_t ms){notice=msg;noticeEnd=millis()+ms;refresh();}
static void nav(Page to){
 if((page==Page::Fist||page==Page::Result||page==Page::Audio)&&to!=Page::Fist&&to!=Page::Result&&to!=Page::Audio){
   // Never re-enable KEY partway through a held physical element.
   if(!idle()){note("Release key / stop CW first");return;}
   portENTER_CRITICAL(&rfLock);
   bool released=paddleIdle()&&!ditOnFlag&&!dahOnFlag&&!manual_ON;
   if(released)practice.store(false);
   portEXIT_CRITICAL(&rfLock);
   if(!released){note("Release paddle first");return;}
 }
 page=to;count=0;pressed=None;notice=nullptr;refresh();
}
static bool storeConfig(){
 Preferences prefs;
 return prefs.begin("vu-panel",false)&&prefs.putBytes("config",&config,sizeof(config))==sizeof(config);
}
static String readText(const char *key,const char *fallback=""){
 Preferences p;
 return p.begin("vu-panel",true)&&p.isKey(key)?p.getString(key,fallback):String(fallback);
}
static bool writeText(const char *key,const String &v){
 Preferences p;
 if(!p.begin("vu-panel",false))return false;
 if(v.isEmpty())return !p.isKey(key)||p.remove(key);
 return p.putString(key,v)==v.length();
}
static String caption(int i){
 if(i<7)return labels[i];
 char key[12];snprintf(key,sizeof key,"name%d",i);
 return readText(key,labels[i]);
}
static void favorites(){for(int i=0;i<3;i++)favNames[i]=caption(config.slots[config.bank][i]);}
static String message(int i){
 if(i>=7){
   char key[12];snprintf(key,sizeof key,"text%d",i);
   return readText(key,defaults[i-7]);
 }
 LOCK();
 String v=i==6&&!macroCustomized?cqMessage+" "+nameMessage+" "+qthMessage+" "+rstMessage:*macroAt(i);
 UNLOCK();
 return v;
}
static String expand(String value){
 char number[8];snprintf(number,sizeof number,"%03d",contestCounter);
 if(myCall.length())value.replace("{MYCALL}",myCall);
 if(call.length())value.replace("{CALL}",call);
 value.replace("{NR}",number);value.replace("{RST}",rst);
 return value;
}
static bool queue(const String &v,bool templated=false){
 if(v.isEmpty()){note("Empty memory - edit first");return false;}
 if(templated&&(v.indexOf('{')>=0||v.indexOf('}')>=0)){note("Check callsigns and variables");return false;}
 if(v.length()>768||ESP.getMaxAllocHeap()<v.length()+1024){note("Message too large");return false;}
 LOCK();
 const bool ready=!halt&&!previewUntil&&!manualBusy()&&!adminSdBusy&&!practice&&!Trainer::active()&&!callMode&&!isTuneMode&&!tcpTuneOwner.load()&&!beaconActive
   &&sdState==SD_IDLE&&!stopRequested&&!tcpMorse.length();
 const bool ok=ready&&buffer.reserve(buffer.length()+1+v.length())&&buffer.concat(' ')&&buffer.concat(v);
 if(ok)isBufferMode=true;
 UNLOCK();
 if(!ok){note("Busy or no space");return false;}
 lastMessage=v;
 postDisplay(DISP_KEYER_LABEL,1);
 return true;
}
static String customKey(int i){
 if(i<19)return "text"+String(i);
 return "name"+String(i-80);
}
// Editor IDs 0..6 stay with WebManage. A-Z are shared with K3NG.
static String editorText(int i){
 if(i<19)return message(i);
 if(i>=80)return caption(i-80);
 if(i>=40&&i<66){LOCK();String v=k3ngMem[i-40];UNLOCK();return v;}
 return i==20?myCall:i==21?call:i==22?rst:compose;
}
static const char *editorTitle(int i){
 if(i>=80)return "Button label";
 if(i>=40)return "K3NG memory";
 if(i<19)return labels[i];
 return i==20?"My callsign":i==21?"Their callsign":i==22?"Report":"Compose";
}
static bool editorSave(int i,const char *text){
 String v(text);v.trim();v.toUpperCase();
 if(i==20||i==21){
   if(v.length()>20 || (v.length() && (v.length()<3 || v[0]=='/' || v[v.length()-1]=='/')))return false;
   for(char c:v)if(!isalnum((unsigned char)c)&&c!='/')return false;
   if(v.indexOf("//")>=0)return false;
   if(v.length()){
     bool alpha=false,digit=false;
     for(char c:v){alpha|=isalpha((unsigned char)c)!=0;digit|=isdigit((unsigned char)c)!=0;}
     if(!alpha||!digit)return false;
   }
   if(i==20){
     Preferences station;
     if(!station.begin("cyd-qso",false))return false;
     if(v.length()?station.putString("station",v)!=v.length():station.isKey("station")&&!station.remove("station"))return false;
     myCall=v;writeText("mycall",v);
   }else {call=v;sentReport="";}
 }else if(i==22){
   if(v.length()!=3 || v[0]<'1' || v[0]>'5' || v[1]<'1' || v[1]>'9' || v[2]<'1' || v[2]>'9')return false;
   rst=v;
 }else if(i==23)compose=v;
 else if(i>=40&&i<66){
   if(v.isEmpty())return false;
   char key[]="mem_A";key[4]+=i-40;
   Preferences p;
   if(!p.begin("cyd-morse",false)||p.putString(key,v)!=v.length())return false;
   LOCK();k3ngMem[i-40]=v;UNLOCK();
 }else{
   if(v.isEmpty()||!writeText(customKey(i).c_str(),v))return false;
   favorites();
 }
 return true;
}
static void edit(int i){
 lv_mem_monitor_t m{};lv_mem_monitor(&m);
 if(m.free_size<7500||m.free_biggest_size<1200){note("Low GUI memory");return;}
 showMsgEditor(i);
}
static void inspect(int i,Page origin){
 selected=i;fromPreview=origin;previewOffset=0;
 preview=(i>=40||i==23)?editorText(i):i<7?message(i):expand(message(i));
 nav(Page::Preview);
}
struct ProfileData{
 uint8_t speed,mode,vol,reverse,bank,effective;
 uint16_t freq,ratio,weight;
};
static bool profile(int i,bool save){
 char key[]="profile0";key[7]+=i;
 Preferences prefs;
 if(!prefs.begin("vu-panel",false)){note("Storage unavailable");return false;}
 if(save){
   LOCK();
   ProfileData d{uint8_t(wpm),uint8_t(currentMode),uint8_t(128+volumeLevel),uint8_t(paddleReversed),
     config.bank,uint8_t(farnsworthEnabled?farnsworthWPM:0),uint16_t(audioTone),
     uint16_t(lroundf(dahRatio*100)),uint16_t(lroundf(spacing_Weight*100))};
   UNLOCK();
   bool ok=prefs.putBytes(key,&d,sizeof d)==sizeof d;
   note(ok?"Profile saved":"Save failed");
   return ok;
 }
 ProfileData d{};
 if(prefs.getBytesLength(key)==sizeof d)prefs.getBytes(key,&d,sizeof d);
 else d={uint8_t(i==0?22:i==1?18:28),1,2,0,uint8_t(i),0,650,300,100};
 if(d.speed<5||d.speed>100||d.mode>4||(d.vol>4&&(d.vol<128||d.vol>138))||d.reverse>1||d.bank>2||
   d.freq<300||d.freq>1200||d.ratio<250||d.ratio>400||d.weight<80||d.weight>120||
   (d.effective&&(d.effective<5||d.effective>=d.speed))){note("Invalid profile");return false;}
 if(activeProfile>=0 && activeProfile!=i && qrssMode==QRSS_OFF && !profile(activeProfile,true))return false;
 LOCK();
 if(qrssMode!=QRSS_OFF||buffer.length()||morseBufferBusy||!paddleIdle()){
   UNLOCK();note("Stop CW / turn QRSS off");return false;
 }
 wpm=d.speed;currentMode=KeyerMode(d.mode);changeVolume(Sidetone::profile(d.vol));paddleReversed=d.reverse;
 audioTone=d.freq;dahRatio=d.ratio/100.f;spacing_Weight=d.weight/100.f;
 farnsworthEnabled=d.effective!=0;if(d.effective)farnsworthWPM=d.effective;
 calculateMorseTiming();
 UNLOCK();
 activeProfile=i;
 config.bank=d.bank;storeConfig();favorites();savePreferences();updateStatusLabels();
 postDisplay(DISP_IAMBIC_MODE,d.mode);nav(Page::Home);return true;
}
static lv_area_t rect(int x,int y,int w,int h){return {lv_coord_t(x),lv_coord_t(y),lv_coord_t(x+w-1),lv_coord_t(y+h-1)};}
static void fill(int x,int y,int w,int h,uint32_t color,int radius=0){
 auto a=rect(x,y,w,h);
 if(!_lv_area_is_on(&a,dc->clip_area))return;
 lv_draw_rect_dsc_t d;lv_draw_rect_dsc_init(&d);d.bg_color=lv_color_hex(color);
 d.bg_opa=LV_OPA_COVER;d.radius=radius;lv_draw_rect(dc,&d,&a);
}
static void text(int x,int y,int w,int h,const char *v,uint32_t color,int size=14,lv_text_align_t align=LV_TEXT_ALIGN_CENTER){
 auto box=rect(x,y,w,h);
 lv_area_t clip;
 if(!v||!*v||!_lv_area_intersect(&clip,&box,dc->clip_area))return;
 auto original=dc->clip_area;dc->clip_area=&clip;
 lv_draw_label_dsc_t d;lv_draw_label_dsc_init(&d);
 d.font=size>=36?&lv_font_montserrat_36:size>=24?&lv_font_montserrat_24:size>=20?&lv_font_montserrat_20:
  size>=16?&lv_font_montserrat_16:size>=14?&lv_font_montserrat_14:size>=12?&lv_font_montserrat_12:&lv_font_montserrat_10;
 d.align=align;d.color=lv_color_hex(color);d.flag=LV_TEXT_FLAG_FIT;
 box.y1+=(h-d.font->line_height)/2;
 lv_draw_label(dc,&d,&box,v,nullptr);dc->clip_area=original;
}
static void target(int id,int x,int y,int w,int h){
 if(count<30)hits[count++]={rect(x,y,w,h),id};
}
static void key(int id,int x,int y,int w,int h,const char *v,int style=0,int size=14){
 target(id,x,y,w,h);
 const auto &p=colors();
 bool selectedKey=pressed==id||style==1;
 uint32_t bg=selectedKey?p.accent:style==2?0xc5251b:style==3?p.bg:p.panel;
 fill(x,y,w,h,bg,style==3?0:min(p.radius,h/2));
 text(x,y,w,h,v,selectedKey?p.onAccent:style==2?0xffffff:style==4?p.accent:p.ink,size);
}
static void stopKey(int x=205,int y=192,int w=109){
 key(Stop,x,y,w,43,LV_SYMBOL_STOP " STOP",state.cw||waiting||tuning||beaconing||sdState!=SD_IDLE?2:0,16);
}
static void title(const char *name,bool stop=true){
 const auto &p=colors();
 key(Back,4,1,37,34,LV_SYMBOL_LEFT,3,16);
 text(45,0,193,36,name,p.ink,16,LV_TEXT_ALIGN_LEFT);
 if(stop)key(Stop,240,2,76,32,"STOP",state.cw||waiting||beaconing||tuning||sdState!=SD_IDLE?2:0);
 fill(0,36,320,1,p.panel);
}
static void grid(int id,int i,const char *label,int style=0){
 key(id,6+(i%2)*156,41+(i/2)*49,152,45,label,style);
}
static void list(int id,int i,const char *label,int style=0){
 key(id,6,41+i*39,308,35,label,style);
}
// Keep fixed transcript columns. Compress only oversized 4-bit Montserrat
// glyphs, using the maximum coverage of each source interval.
static void cell(int x,int y,int w,int h,char c,uint32_t ink,int size){
 const auto *font=size==16?&lv_font_montserrat_16:size==12?&lv_font_montserrat_12:&lv_font_montserrat_10;
 if(c==' '||dc->clip_area->y2<y||dc->clip_area->y1>=y+h)return;
 lv_font_glyph_dsc_t g{};
 if(!lv_font_get_glyph_dsc(font,&g,(uint8_t)c,0))return;
 if(g.adv_w<=w && g.box_w<=w){
   char one[]={c,0};text(x,y,w,h,one,ink,size);return;
 }
 const uint8_t *bits=lv_font_get_glyph_bitmap(font,(uint8_t)c);
 if(!bits||g.bpp!=4||!g.box_h||!g.box_w)return;
 int width=min(w-1,int(g.box_w));
 uint8_t pixels[20*20]={};
 if(width<1||width*g.box_h>int(sizeof pixels))return;
 for(int r=0;r<g.box_h;r++)for(int j=0;j<g.box_w;j++){
   unsigned k=r*g.box_w+j;
   uint8_t v=((bits[k/2]>>(k%2?0:4))&15)*17;
   auto &out=pixels[r*width+j*width/g.box_w];if(v>out)out=v;
 }
 lv_img_dsc_t img{};img.header.cf=LV_IMG_CF_ALPHA_8BIT;img.header.w=width;img.header.h=g.box_h;
 img.data=pixels;img.data_size=width*g.box_h;
 lv_draw_img_dsc_t d;lv_draw_img_dsc_init(&d);d.recolor=lv_color_hex(ink);d.recolor_opa=LV_OPA_COVER;
 auto box=rect(x+(w-width)/2,y+(h-font->line_height)/2+font->line_height-font->base_line-g.box_h-g.ofs_y,width,g.box_h);
 lv_draw_img(dc,&d,&box,&img);
}
static void rowText(int y,const char *line,int cols){
 for(int i=0;i<cols&&line[i];i++)cell(8+304*i/cols,y,304*(i+1)/cols-304*i/cols,19,line[i],colors().ink,12);
}
static void tape(int top=78){
 const auto &p=colors();
 const unsigned widths[]={32,42,24};
 const unsigned width=widths[config.density];
 const int size=width==42?10:width==24?16:12;
 const unsigned live=nextText[0]?1:0;
 fill(6,top,308,62,p.well);
 for(int r=2;r>=0;--r){
   const int y=top+21*r;
   const unsigned offset=(2-r)*width;
   const unsigned before=offset?offset-live:0;
   const unsigned tail=r==2?live:0;
   const unsigned available=min(visibleCount,history.used);
   const unsigned sent=available>before?min(width-tail,available-before):0;
   char buf[44];
   history.line(buf,sent,before);
   if(tail)buf[sent]=nextText[0];
   for(unsigned j=0;j<sent+tail;++j){
     const unsigned col=width-sent-tail+j;
     const int x=11+int(col*298/width),end=11+int((col+1)*298/width);
     const bool active=j==sent;
     if(active)fill(x,y,end-x,20,p.accent);
     cell(x,y,end-x,20,buf[j],active?p.onAccent:p.ink,size);
   }
   if(r<2)fill(6,y+20,308,1,0xffffff);
 }
 if(!visibleCount&&!live)text(15,top+42,288,20,"Ready to send",p.faint,14,LV_TEXT_ALIGN_RIGHT);
 target(HistoryView,6,top,308,62);
}

static void layout(){
 const auto &p=colors();count=0;
 char v[96];
 fill(0,0,320,240,p.bg);
 switch(page){
 case Page::Home:{
   const char *status=halt?"STOP":previewUntil?"TEST":tuning?"TUNE":beaconing?"BEACON":state.key?"KEY":state.cw?"CW":"IDLE";
   snprintf(v,sizeof v,"%s / %s",status,previewUntil?"KEY OFF":state.tx?"TX ON":"TX OFF");
   target(state.tx?SendTools:Output,0,0,112,27);
   text(6,0,106,27,v,(state.key||!state.tx)?p.warning:p.accent,12,LV_TEXT_ALIGN_LEFT);
   target(Station,112,0,110,27);
   if(waiting)snprintf(v,sizeof v,"Q %u",waiting);
   else snprintf(v,sizeof v,"%.12s",myCall.length()?myCall.c_str():"SET CALL");
   text(112,0,110,27,v,p.ink,12);
   target(Clock,222,0,98,27);text(223,0,90,27,nowText,p.faint,14,LV_TEXT_ALIGN_RIGHT);
   key(SpeedDown,6,28,54,45,"-",theme==2?1:4,24);
   key(SpeedUp,260,28,54,45,"+",theme==2?1:4,24);
   const int slow=int(qrssMode.load());
   snprintf(v,sizeof v,"%d",slow?slow:state.wpm);
   target(TimingPage,61,28,101,45);
   text(63,28,65,45,v,p.ink,state.wpm>=100?24:36);
   text(127,36,35,36,slow?"SEC":"WPM",p.accent,12);
   target(KeyerPage,162,28,97,45);
   text(162,30,96,21,modeLabel(),p.ink,12);
   snprintf(v,sizeof v,"%d Hz",state.freq);text(162,50,96,21,v,p.faint,14);
   tape();
   for(int i=0;i<3;i++)key(Fav+i,6+i*104,145,100,43,favNames[i].c_str(),activeFav==Fav+i,favNames[i].length()>6?12:16);
   key(Launch,3,192,44,43,"",3);
   for(int i=0;i<4;i++)fill(15+(i%2)*11,204+(i/2)*11,8,8,p.ink,1);
   key(Banks,48,192,78,43,"Banks",3);key(Log,127,192,71,43,"Log",3);
   stopKey();break;}
 case Page::Menu:{
   title("Menu");
   const int dest[]={Home,Memories,Train,Analyze,Contest,Log,Player,Station,Settings};
   const char *names[]={"Keyer","Memories","Trainer","My Fist","Contest","Logbook","Player","Station","Settings"};
   const char *icons[]={LV_SYMBOL_HOME,LV_SYMBOL_LIST,LV_SYMBOL_AUDIO,LV_SYMBOL_EYE_OPEN,LV_SYMBOL_CHARGE,
                        LV_SYMBOL_EDIT,LV_SYMBOL_PLAY,LV_SYMBOL_WIFI,LV_SYMBOL_SETTINGS};
   for(int i=0;i<9;i++){
     int x=5+i%3*105,y=41+i/3*66;
     key(dest[i],x,y,100,61,"",i==0);
     const auto ink=i==0||pressed==dest[i]?p.onAccent:p.ink;
     text(x,y+5,100,25,icons[i],ink==p.ink?p.accent:ink,20);
     text(x,y+30,100,26,names[i],ink,14);
   }
   break;}
 case Page::Banks:
   title("Memory banks");
   for(int i=0;i<3;i++)list(Bank+i,i,banks[i],config.bank==i);
   list(Memories,3,"All memories");list(Symbols,4,"Prosigns");break;
 case Page::Memories:{
   title("");
   snprintf(v,sizeof v,"%s  /  %s",cursor==0?"Original six":cursor==1?"Custom banks":banks[cursor-2],tapQueues?"Tap sends":"Preview");
   key(TapPolicy,44,1,193,34,v,4,12);
   if(cursor==0){
     for(int i=0;i<7;i++)grid(Slot+i,i,labels[i]);
     grid(Next,7,"More  >",1);
   }else if(cursor==1){
     for(int i=0;i<3;i++)grid(BankEdit+i,i,banks[i]);
     grid(Letters,3,"K3NG A - Z");grid(Symbols,4,"Prosigns");grid(Compose,5,"Compose");
     grid(Previous,6,"Original six");grid(Banks,7,"Switch bank",1);
   }else{
     for(int i=0;i<4;i++)list(Slot+order[cursor-2][i],i,bankLabels[i].c_str());
     list(Previous,4,"All banks");
   }
   break;}
 case Page::Preview:
   title("Message preview");
   for(int r=0;r<4;r++){
     unsigned start=previewOffset+26*r;
     if(start>=preview.length())break;
     char line[27];snprintf(line,sizeof line,"%.26s",preview.c_str()+start);
     rowText(40+r*19,line,26);
   }
   key(Previous,6,119,57,32,"<");key(Next,68,119,57,32,">");
   if(selected>=7&&selected<19)key(Label,130,119,90,32,"Label");
   if(selected<19)key(Pin,224,119,90,32,"Pin #1");
   key(Edit,6,156,150,36,"Edit");key(Send,161,156,153,36,"Queue",1);
   text(6,194,308,40,"Queue adds to pending CW",p.faint,12);break;
 case Page::Letters:
   title("K3NG A - Z");
   for(int i=0;i<15;i++){
     int j=letterPage*15+i;if(j>=26)break;
     char name[]={char('A'+j),0};
     key(Letter+j,6+i%5*62,41+i/5*49,59,44,name,0,16);
   }
   key(Next,6,190,308,43,letterPage?"A - O":"P - Z",1);break;
 case Page::Symbols:
   title("Queue prosign");
   for(int i=0;i<8;i++)grid(Symbol+i,i,signs[i]);break;
 case Page::History:{
   snprintf(v,sizeof v,"Sent   %u / 2048",history.used);title(v);
   for(int r=0;r<7;r++){
     history.line(v,30,historyOffset+(6-r)*30);
     rowText(40+r*21,v,30);
   }
   key(Previous,5,191,73,44,"Older");key(Next,82,191,73,44,"Newer");
   key(Density,159,191,73,44,"Rows");key(Erase,236,191,79,44,"Erase");break;}
 case Page::Density:
   title("Transcript");
   list(Width,0,"Standard    32 / 32 / 32",config.density==0);
   list(Width+1,1,"Classic    42 / 42 / 42",config.density==1);
   list(Width+2,2,"Large    24 / 24 / 24",config.density==2);
   list(Home,4,"Keyer");break;
 case Page::Tools:
   title("Send tools");
   grid(Compose,0,"Compose");grid(Repeat,1,"Repeat last");
   grid(Tune,2,tuning?"End tune":"Tune",tuning?2:0);
   grid(Beacon,3,beaconing?"Beacon ON":"Beacon");
   grid(Symbols,4,"Prosigns");grid(Clear,5,"Clear queue");
   grid(Output,6,state.tx?"TX enabled":"TX inhibited",state.tx?0:1);
   grid(Presets,7,"Speed / timing");break;
 case Page::Presets:
   title("Speed / timing");
   list(Standard,0,"Standard    22 WPM");
   list(High,1,"HSCW    65 WPM");
   list(TimingPage,2,"Timing / QRSS / HSCW");
   list(AudioPage,3,"Sidetone test");
   list(Home,4,"Keyer");break;
 case Page::Audio:
   title("Sidetone");
   snprintf(v,sizeof v,"%d Hz    Volume %d / 10",state.freq,state.volume);
   text(6,48,308,27,v,p.ink,16);
   text(6,79,308,24,"Audio only   /   KEY inhibited",p.accent);
   key(PreviewSwitch,6,111,308,49,previewEnabled?"Preview sound    On":"Preview sound    Off");
   key(PreviewTone,6,168,308,62,previewUntil?"Playing...":"Test for 3 seconds",1);break;
 case Page::Reminder:
   title("ID reminder");
   snprintf(v,sizeof v,"%u min",editMinutes);
   key(MinuteDown,6,55,71,70,"-",4,24);key(MinuteUp,243,55,71,70,"+",4,24);
   text(79,55,162,70,editMinutes?v:"Off",p.ink,24);
   text(6,128,308,34,"Hold +/- for 5 minutes",p.faint);
   key(RestartID,6,171,308,57,"Save and restart",1);break;
 case Page::Beacon:
   title("CQ beacon");
   text(7,45,306,29,beaconText,p.ink,12);
   snprintf(v,sizeof v,"Interval   %d seconds",beaconIntervalSec);list(Interval,1,v);
   snprintf(v,sizeof v,beaconing?"Next CQ in %u s":"Uses original CQ",countdown);
   text(7,121,306,50,v,p.accent,16);
   key(ArmBeacon,6,178,308,55,beaconing?"Stop beacon":"Hold to start CQ",beaconing?2:1);break;
 case Page::Contest:
   title("Contest");
   snprintf(v,sizeof v,"Next %03d",contestCounter);
   key(Counter,6,39,96,34,v,4);
   key(Contact,106,39,111,34,call.length()?call.c_str():"Set call",0,12);
   key(Reset,221,39,93,34,"Reset",0,12);
   tape(77);
   key(UseTemplate,6,144,100,38,customExchange?"Custom":"Classic");
   key(Report,110,144,100,38,customExchange?rst.c_str():"RST memory",0,12);
   key(RepeatExchange,214,144,100,38,"Repeat");
   key(QuickCQ,6,186,74,48,"CQ");key(Exchange,84,186,151,48,"Exchange",1);
   key(Log,239,186,75,48,"Log");break;
 case Page::Settings:
   title("Settings");
   grid(KeyerPage,0,"Keyer");grid(ThemePage,1,"Themes");
   grid(ProfilePage,2,"Profiles");grid(NetworkPage,3,"Connections");
   grid(Clock,4,"Clock / RTC");grid(Calibrate,5,"Calibrate touch");
   grid(Legacy,6,"Classic UI");grid(About,7,"About");break;
 case Page::Keyer:
   title("Keyer settings");
   list(SwitchMode,0,modeLabel(),4);
   snprintf(v,sizeof v,"%d Hz",state.freq);text(75,79,170,39,v,p.ink,16);
   snprintf(v,sizeof v,"Volume   %d / 10",state.volume);text(75,119,170,39,v,p.ink,16);
   key(PitchDown,6,80,65,36,"-");key(PitchUp,249,80,65,36,"+");
   key(Softer,6,119,65,36,"-");key(Louder,249,119,65,36,"+");
   list(Reverse,3,paddleReversed?"Paddle   Reversed":"Paddle   Normal");
   list(TimingPage,4,"Timing",1);break;
 case Page::Timing:
   title("Timing");
   snprintf(v,sizeof v,"Dah / dit    %d.%02d",state.ratio/100,state.ratio%100);list(Ratio,0,v);
   snprintf(v,sizeof v,"Weight    %d %%",state.weight);list(Weight,1,v);
   snprintf(v,sizeof v,"Farnsworth    %d WPM",farnsworthWPM);list(Farn,2,farnsworthEnabled?v:"Farnsworth    Off");
   snprintf(v,sizeof v,"QRSS    %d s / dit",int(qrssMode.load()));list(Qrss,3,qrssMode==QRSS_OFF?"QRSS    Off":v);
   key(Fast,6,197,152,35,"High speed CW");key(AudioPage,162,197,152,35,"Tone test");break;
 case Page::Themes:
   title("Display");
   for(int i=0;i<3;i++)list(Style+i,i,themeNames[i],theme==i);
   list(Density,3,"Transcript density");list(Home,4,"Keyer");break;
 case Page::Profiles:
   title("Operating profiles");
   for(int i=0;i<3;i++){
     key(Profile+i,6,43+49*i,170,44,profiles[i],activeProfile==i);
     key(SaveProfile+i,181,43+49*i,133,44,"Hold to save",4);
   }
   text(6,196,308,36,"Switching saves the active profile",p.faint);break;
 case Page::Station:
   title("Station");
   snprintf(v,sizeof v,"My call    %.20s",myCall.length()?myCall.c_str():"Set");list(StationCall,0,v);
   list(Clock,1,dualClock);
   snprintf(v,sizeof v,"ID   %u min      %02u:%02u left",config.idMinutes,remaining/60,remaining%60);
   list(Reminder,2,config.idMinutes?v:"ID reminder   Off");
   snprintf(v,sizeof v,"RTC %s",clockRtcStatus());key(RestartID,6,158,151,35,"Reset ID timer");key(Clock,162,158,152,35,v);key(SendTools,6,197,151,36,"Send tools",1);
   key(Plan,162,197,152,36,"Bands / DX");break;
 case Page::Network:
   title("Connections");
   list(SerialMode,0,winkeyMode?"USB   WinKey 1200":"USB   K3NG 115200");
   snprintf(v,sizeof v,"BLE   PIN %u",unsigned(blePin.load()));
   list(Radio,1,blePin.load()?v:bleClientConnected?"BLE   Connected":bleEnabled?"BLE   Waiting":"BLE   Off");
   list(Wireless,2,"Wi-Fi / WEB / TCP",1);
   list(Legacy,3,"Classic settings");
   text(6,198,308,35,WebControl::enabled()?"WEB enabled":TcpK3ng::enabled()?"TCP 7300 enabled":"Remote services off",p.faint,12);break;
 case Page::Player:
   title("SD player");
   snprintf(v,sizeof v,"%.28s",sdFileName.length()?sdFileName.c_str():sdAvailable?"Choose TXT file":"No SD card");
   key(PickFile,6,41,308,36,v);
   snprintf(v,sizeof v,"%d / %u   %d Hz   Vol %d",sdCharIndex,unsigned(sdText.length()),state.freq,state.volume);
   text(6,80,308,20,v,p.faint,12);
   snprintf(v,sizeof v,"%.32s",sdText.c_str()+min(unsigned(sdCharIndex),unsigned(sdText.length())));
   text(6,100,308,32,v,p.ink,12,LV_TEXT_ALIGN_LEFT);
   key(Slower,6,138,75,45,"-");key(Faster,239,138,75,45,"+");
   snprintf(v,sizeof v,"%d WPM",state.wpm);text(85,138,150,45,v,p.accent,16);
   key(Play,6,192,96,43,sdState==SD_PAUSED?"Resume":"Play",1);
   key(Pause,107,192,93,43,"Pause");stopKey();break;
 case Page::Fist:
   title("My Fist");
   text(6,44,308,31,"Touch practice     C    - . - .",p.ink,16);
   snprintf(v,sizeof v,"Dit %u ms     Dah %u ms",refDit,3*refDit);
   text(6,77,208,25,v,p.faint);key(Sample,216,74,98,31,"Sample");
   key(TapKey,6,108,308,70,pressed==TapKey?"Key down":"Tap or hold here",4,20);
   key(Retry,6,185,126,48,"Reset");key(Train,138,185,176,48,"Paddle trainer");break;
 case Page::Result:{
   title("My Fist");
   unsigned worst=rhythm.worst(refDit);
   unsigned total=0;for(auto n:rhythm.length)total+=n;
   for(int r=0;r<2;r++){
     text(6,46+r*38,69,30,r?"Yours":"Target",p.faint);
     float scale=225.f/max(total,unsigned(11*refDit));
     float x=82;
     for(int i=0;i<7;i++){
       float w=scale*(r?rhythm.length[i]:rhythm.target(i,refDit));
       if(!(i%2)|| (r&&i==worst))fill(int(x),54+r*38,max(1,int(w)),i%2?3:14,r&&i==worst?p.warning:r?p.accent:p.faint);
       x+=w;
     }
   }
   snprintf(v,sizeof v,"%s %u ms    Target %u ms",worst%2?"Gap":"Mark",rhythm.length[worst],rhythm.target(worst,refDit));
   text(6,129,308,40,v,p.ink);key(Retry,6,182,308,51,"Try again",1);break;}
 case Page::About:
   title("VU22PR CW");
   text(6,46,308,34,"Precision Instrument / A3 dev.4",p.accent,16);
   text(6,82,308,30,"Based on IW1RMM v7.8.0",p.ink);
   text(6,113,308,30,"Mauri IW1RMM  /  VK2IDL",p.ink);
   snprintf(v,sizeof v,"GPLv3   Heap %u   Min %u",ESP.getFreeHeap(),ESP.getMinFreeHeap());
   text(6,147,308,30,v,p.faint,12);list(Home,4,"Keyer");break;
 case Page::Plan:{
   const auto &data=StationFeed::data;
   title("Bands / DX");
   if(*solarNow)text(5,39,310,17,solarNow,p.accent,12);
   if(data.stamp[0]&&!expiredFeed){
     text(6,*solarNow?55:38,308,18,data.stamp,p.faint,12);
     if(!*solarNow)text(6,55,308,18,data.solar,p.accent,12);
     text(6,72,308,18,data.bands,p.ink,12);
     for(unsigned i=0;i<data.count;++i){
       auto &sp=data.spots[i];
       snprintf(v,sizeof v,"%.16s   %.10s MHz   %.7s",sp.call,sp.mhz,sp.band);
       key(Spot0+i,6,93+28*i,308,26,v,0,12);
     }
   }else{
     text(6,70,308,32,expiredFeed?"Stale data / spots disabled":"Upload STATION.TXT",p.ink,16);
     text(6,104,308,36,"SD snapshot via WEB control",p.faint,14);
   }
   key(ReloadFeed,6,207,308,30,StationFeed::status.load()==StationFeed::Loading?"Reading SD...":"Refresh from SD",4);break;}
 default:
   title("Confirm");
   text(5,60,310,60,page==Page::Tune?"Tune for up to 10 seconds?":page==Page::Enable?"Enable radio KEY output?":
        page==Page::Erase?"Erase history?":"Reset serial to 001?",p.ink,16);
   key(Back,6,150,142,56,"Cancel");
   key(page==Page::Tune?StartTune:page==Page::Enable?ConfirmOutput:page==Page::Erase?ConfirmErase:ConfirmReset,
       153,150,161,56,"Hold to confirm",2);break;
 }
 if(notice){fill(5,82,310,58,p.ink,6);text(6,82,308,58,notice,p.bg,14);}
}

static void classic(int tab){
 hidden=true;
 lv_obj_add_flag(surfaceObj,LV_OBJ_FLAG_HIDDEN);
 lv_obj_clear_flag(tabview,LV_OBJ_FLAG_HIDDEN);
 lv_tabview_set_act(tabview,tab,LV_ANIM_OFF);
}
static void showPanel(lv_event_t *){
 if(!surfaceObj)return;
 hidden=false;
 lv_obj_add_flag(tabview,LV_OBJ_FLAG_HIDDEN);
 lv_obj_clear_flag(surfaceObj,LV_OBJ_FLAG_HIDDEN);
 nav(Page::Home);
}
static void saveCounter(int next){
 LOCK();contestCounter=next;UNLOCK();
 if(btnContest){
   char label[16];snprintf(label,sizeof label,"CTEST\n%03d",next);
   lv_label_set_text(lv_obj_get_child(btnContest,0),label);
 }
 Preferences prefs;
 if(!prefs.begin("cyd-morse",false)||prefs.putInt("contestcnt",next)!=4)note("Serial save failed");
}
static void resetFist(){
 if(!idle()){note("Release key / stop CW first");return;}
 portENTER_CRITICAL(&rfLock);
 practice=true;
 digitalWrite(MORSE_OUT,LOW);
 portEXIT_CRITICAL(&rfLock);
 rhythm={};refDit=1200/constrain(state.wpm,5,60);nav(Page::Fist);
}
static void universalStop(){

 onStop(nullptr);
 note("Stopped");
}
static void bankNames(){
 if(cursor>=2&&cursor<=4)
   for(int j=0;j<4;j++)bankLabels[j]=caption(order[cursor-2][j]);
}
static void edited(int i){
 bankNames();
 if(page==Page::Preview){
   inspect(selected,fromPreview);
 }
 refresh();
}
static void operate(int id,bool held){
 if(id==Stop){universalStop();return;}
 if(previewUntil && id!=PreviewSwitch && id!=Back){note("Wait for audio or press STOP");return;}
 if(((id>=Spot0&&id<Spot0+4)||id==Standard||id==High||id==Edit||id==Compose||id==Calibrate||id==Clock||id==Log||id==PickFile||id==Wireless||id==SerialMode||
    id==Legacy||id==Counter||id==Interval||id==Fast||id==Ratio||id==Weight||id==Farn||id==Reverse||
    id==StationCall||id==Report||id==Contact||id==Label||id==Radio||id==SwitchMode||id==Qrss||
    (id>=Profile&&id<Profile+3)||(held&&id>=Fav&&id<Slot+19))&&!idle()){
    note("Stop sending first");return;
 }
 if(notice){notice=nullptr;refresh();return;}
 if(id>=Spot0&&id<Spot0+int(StationFeed::data.count)){
   if(expiredFeed||StationFeed::status==StationFeed::Loading){note("Refresh spots first");return;}
   const auto &spot=StationFeed::data.spots[id-Spot0];
   if(!QsoLocal::launch(logButton,spot.call,spot.band,spot.mhz,myCall.c_str()))note("Log unavailable");
   return;
 }
 if(id>=Fav&&id<Fav+3){
   int index=config.slots[config.bank][id-Fav];
   if(held){edit(index);return;}
   String value=message(index);
   if(queue(index<7?value:expand(value),index>=7))activeFav=id;
   return;
 }
 if(id>=Slot&&id<Slot+19){
   int slot=id-Slot;
   if(held)edit(slot);
   else if(tapQueues){
     String value=message(slot);
     if(queue(slot<7?value:expand(value),slot>=7))nav(Page::Home);
   }else inspect(slot,Page::Memories);
   return;
 }
 if(id>=BankEdit&&id<BankEdit+3){
   cursor=2+id-BankEdit;
   bankNames();
   refresh();return;
 }
 if(id>=Bank&&id<Bank+3){
   config.bank=id-Bank;favorites();nav(Page::Home);if(!storeConfig())note("Save failed");return;
 }
 if(id>=Style&&id<Style+3){
   theme=id-Style;lv_obj_invalidate(lv_scr_act());
   Preferences p;
   if(!p.begin("vu-panel",false)||p.putUChar("theme",theme)!=1)note("Save failed");
   refresh();return;
 }
 if(id>=Width&&id<Width+3){
   config.density=id-Width;nav(Page::Home);if(!storeConfig())note("Save failed");return;
 }
 if(id>=Profile&&id<Profile+3){profile(id-Profile,false);return;}
 if(id>=SaveProfile&&id<SaveProfile+3){
   if(held){if(profile(id-SaveProfile,true))activeProfile=id-SaveProfile;}else note("Hold to store profile");return;
 }
 if(id>=Letter&&id<Letter+26){inspect(40+id-Letter,Page::Letters);return;}
 if(id>=Symbol&&id<Symbol+8){if(queue(signs[id-Symbol]))nav(Page::Home);return;}
 switch(id){
 case Back:
   if(page==Page::Audio && previewUntil){universalStop();break;}
   if(page==Page::Preview)nav(fromPreview);
   else if(page==Page::Memories&&cursor>0){cursor=cursor>1?1:0;refresh();}
   else if(page==Page::Letters||page==Page::Symbols){cursor=1;nav(Page::Memories);}
   else if(page==Page::Themes||page==Page::Profiles||page==Page::Network||page==Page::About)nav(Page::Settings);
   else if(page==Page::Tune||page==Page::Beacon||page==Page::Enable)nav(Page::Tools);
   else if(page==Page::Reset)nav(Page::Contest);
   else if(page==Page::Erase)nav(Page::History);
   else if(page==Page::Plan||page==Page::Reminder)nav(Page::Station);
   else if(page==Page::Audio)nav(audioOrigin);
   else if(page==Page::Presets)nav(Page::Tools);
   else if(page==Page::History)nav(historyOrigin);
   else if(page==Page::Banks||page==Page::Menu||page==Page::Keyer||page==Page::Tools)nav(Page::Home);
   else nav(Page::Menu);
   break;
 case TapPolicy:tapQueues=!tapQueues;break;
 case Launch:nav(Page::Menu);break;
 case Home:nav(Page::Home);break;
 case Banks:nav(Page::Banks);break;
 case Memories:cursor=0;nav(Page::Memories);break;
 case HistoryView:historyOrigin=page;historyOffset=0;nav(Page::History);break;
 case Train:
   if(practice){nav(Page::Menu);if(practice)return;}
   if(trainerButton)lv_event_send(trainerButton,LV_EVENT_CLICKED,nullptr);
   if(!Trainer::active())note("Trainer busy / low memory");
   break;
 case Log:
   if(!QsoLocal::launch(logButton,page==Page::Contest?call.c_str():nullptr,nullptr,nullptr,myCall.c_str(),page==Page::Contest?sentReport.c_str():nullptr))note("Log unavailable / low RAM");
   break;
 case Analyze:case Retry:resetFist();break;
 case Sample:rhythm={{200,67,67,123,200,67,67},7};refDit=67;nav(Page::Result);break;
 case TapKey:
   if(rhythm.count==6)nav(Page::Result);
   break;
 case Station:nav(Page::Station);break;
 case Contest:nav(Page::Contest);break;
 case Player:nav(Page::Player);break;
 case Settings:nav(Page::Settings);break;
 case SendTools:nav(Page::Tools);break;
 case ThemePage:nav(Page::Themes);break;
 case ProfilePage:nav(Page::Profiles);break;
 case KeyerPage:nav(Page::Keyer);break;
 case TimingPage:nav(Page::Timing);break;
 case NetworkPage:nav(Page::Network);break;
 case Legacy:classic(page==Page::Network?3:0);break;
 case Wireless:classic(4);break;
 case Clock:ClockSettings::open();break;
 case Radio:onBleToggle(nullptr);break;
 case SerialMode:onProtocolToggle(nullptr);break;
 case Calibrate:onRecalibrate(nullptr);break;
 case About:nav(Page::About);break;
 case SwitchMode:onIambicMode(nullptr);break;
 case SpeedDown:if(state.wpm>60&&!idle())note("Stop CW first");else onWpmDown(nullptr);break;
 case SpeedUp:if(state.wpm==60&&!idle())note("Stop CW first");else onWpmUp(nullptr);break;
 case PitchDown:case PitchUp:
   if(id==PitchDown)onFreqDown(nullptr);else onFreqUp(nullptr);
   savePreferences();break;
 case Softer:case Louder:{
   LOCK();
   const int display=volumeLevel+(id==Louder?1:-1);
   changeVolume(display);
   UNLOCK();
   updateStatusLabels();break;}
 case Ratio:showPopupRatio();break;
 case Weight:showPopupWeight();break;
 case Reverse:showPopupPadRev();break;
 case Farn:if(state.wpm>5||farnsworthEnabled)onFarnsworthToggle(nullptr);else note("Raise speed above 5 WPM");break;
 case Qrss:onQrssToggle(nullptr);break;
 case Fast:if(qrssMode==QRSS_OFF)showPopupHscw(max(60,state.wpm));else note("Disable QRSS first");break;
 case Clear:onClear(nullptr);note("Local buffer cleared");break;
 case Output:
   if(txEnabled.load()){portENTER_CRITICAL(&rfLock);txEnabled=false;digitalWrite(MORSE_OUT,LOW);portEXIT_CRITICAL(&rfLock);note("Radio output inhibited");}
   else nav(Page::Enable);
   break;
 case ConfirmOutput:case StartTune:
   if(!held){note("Hold for 0.8 seconds");break;}
   if(!idle()){note("Wait for keyer idle");break;}
   if(id==ConfirmOutput){portENTER_CRITICAL(&rfLock);txEnabled=true;portEXIT_CRITICAL(&rfLock);nav(Page::Home);}
   else {onTune(nullptr);nav(Page::Tools);}
   break;
 case Tune:if(tuning)universalStop();else nav(Page::Tune);break;
 case Beacon:{
   String cq=message(0);snprintf(beaconText,sizeof beaconText,"%.32s",cq.c_str());nav(Page::Beacon);break;}
 case Interval:if(!beaconing)showPopupBeacon();else note("Stop beacon first");break;
 case ArmBeacon:
   if(beaconing){universalStop();break;}
   if(!held){note("Hold to start");break;}
   if(!idle()){note("Keyer busy");break;}
   LOCK();
   if(cqMessage.length()&&exclusiveReady()){beaconActive=true;lastBeaconTime=millis()-beaconInterval;}
   UNLOCK();
   if(!beaconActive)note("CQ empty");else nav(Page::Home);break;
 case Counter:showPopupContest();break;
 case QuickCQ:queue(expand("CQ TEST {MYCALL}"),true);break;
 case Exchange:{
   char nr[8];snprintf(nr,sizeof nr," %03d",contestCounter);
   String reportText=message(customExchange?16:4);
   if(customExchange && reportText=="{CALL} 5NN {NR}" && rst!="599")reportText="{CALL} {RST} {NR}";
   String value=customExchange?expand(reportText):reportText+nr;
   if(!customExchange && !reportText.length()){note("Set RST memory first");break;}
   if(queue(value,customExchange)){
     sentReport=reportText.indexOf("{RST}")>=0?rst:String("");
     for(unsigned j=0;!sentReport.length()&&j+2<reportText.length();j++){
       if(j&&reportText[j-1]!=' ')continue;
       String candidate=reportText.substring(j,j+3);
       candidate.replace('N','9');
       if(candidate[0]>='1'&&candidate[0]<='5'&&candidate[1]>='1'&&candidate[1]<='9'&&candidate[2]>='1'&&candidate[2]<='9'&&
          (j+3==reportText.length()||reportText[j+3]==' ')){sentReport=candidate;break;}
     }
     lastExchange=value;contestActive=true;
     saveCounter(contestCounter==999?1:contestCounter+1);
   }
   break;}
 case RepeatExchange:queue(lastExchange);break;
 case Reset:nav(Page::Reset);break;
 case ConfirmReset:if(held){nav(Page::Contest);saveCounter(1);}else note("Hold to reset");break;
 case Previous:case Next:
   if(page==Page::History){
     if(id==Previous&&historyOffset+210<history.used)historyOffset+=210;
     else if(id==Next&&historyOffset>=210)historyOffset-=210;
   }else if(page==Page::Preview){
     if(id==Next&&previewOffset+104<preview.length())previewOffset+=104;
     else if(id==Previous&&previewOffset>=104)previewOffset-=104;
   }else if(page==Page::Letters)letterPage^=1;
   else cursor=cursor==1?0:1;
   break;
 case Density:nav(Page::Density);break;
 case Erase:nav(Page::Erase);break;
 case ConfirmErase:if(held){history.clear();lvgl_clearAll();nav(Page::Home);}else note("Hold to erase");break;
 case Letters:letterPage=0;nav(Page::Letters);break;
 case Symbols:nav(Page::Symbols);break;
 case Compose:inspect(23,Page::Tools);edit(23);break;
 case Send:if(queue(preview,selected>=7&&selected<19))nav(Page::Home);break;
 case Edit:edit(selected);break;
 case Label:edit(80+selected);break;
 case Pin:{
   if(selected>=7 && selected<19){
     int group=(selected-7)/4;
     auto &items=order[group];
     int at=0;while(at<4&&items[at]!=selected)++at;
     if(at==4){note("Invalid order");break;}
     while(at>0){items[at]=items[at-1];--at;}
     items[0]=selected;
     Preferences p;
     if(!p.begin("vu-panel",false)||p.putBytes("order",order,sizeof order)!=sizeof order){note("Save failed");break;}
     config.bank=group;
     memcpy(config.slots[group],items,3);
     bankNames();
   }else{
     auto &f=config.slots[config.bank];
     int at=f[0]==selected?0:f[1]==selected?1:2;
     while(at>0){f[at]=f[at-1];--at;}
     f[0]=selected;
   }
   favorites();nav(Page::Home);if(!storeConfig())note("Save failed");break;}
 case Repeat:if(queue(lastMessage))nav(Page::Home);break;
 case PickFile:sdOpenFilePopup();break;
 case Play:case Pause:lv_event_send(id==Play?btnSdPlay:btnSdPause,LV_EVENT_CLICKED,nullptr);break;
 case Slower:case Faster:
   LOCK();
   if(qrssMode==QRSS_OFF){
     if(id==Slower&&wpm>5)--wpm;
     if(id==Faster&&wpm<35)++wpm;
     calculateMorseTiming();
   }
   UNLOCK();updateStatusLabels();break;
 case StationCall:edit(20);break;
 case Contact:edit(21);break;
 case Report:if(customExchange)edit(22);else edit(4);break;
 case UseTemplate:customExchange=!customExchange;break;
 case Presets:nav(Page::Presets);break;
 case Standard:case High:
   LOCK();
   applyQrssMode(QRSS_OFF);wpm=id==Standard?22:65;
   if(farnsworthWPM>=wpm)farnsworthEnabled=false;
   calculateMorseTiming();UNLOCK();
   savePreferences();updateStatusLabels();nav(Page::Home);break;
 case AudioPage:{
   LOCK();
   bool available=exclusiveReady();
   if(available){
     portENTER_CRITICAL(&rfLock);
     practice=true;
     digitalWrite(MORSE_OUT,LOW);
     portEXIT_CRITICAL(&rfLock);
   }
   UNLOCK();
   if(!available){note("Stop CW / release paddle");break;}
   audioOrigin=page;nav(Page::Audio);break;}
 case PreviewSwitch:{
   previewEnabled=!previewEnabled;
   if(!previewEnabled)previewUntil=0;
   Preferences p;
   if(!p.begin("vu-panel",false)||!p.putBool("preview",previewEnabled))note("Save failed");
   break;}
 case PreviewTone:{
   LOCK();
   bool available=practice&&exclusiveReady(false,true)&&previewEnabled&&!isMuted;
   if(available)previewUntil=millis()+3000;
   UNLOCK();
   if(!available)note(!previewEnabled?"Enable preview first":!state.volume?"Volume muted":"Keyer busy");
   break;}
 case Reminder:editMinutes=config.idMinutes;nav(Page::Reminder);break;
 case MinuteUp:case MinuteDown:
   editMinutes=constrain(int(editMinutes)+(id==MinuteUp?1:-1)*(held?5:1),0,60);break;
 case RestartID:
   if(page==Page::Reminder){config.idMinutes=editMinutes;nav(Page::Station);if(!storeConfig()){note("Save failed");break;}}
   idStart=millis();note("ID timer restarted");break;
 case Plan:case ReloadFeed:
   nav(Page::Plan);if(!StationFeed::request()){expiredFeed=true;note("SD worker busy");}break;
 default:break;
 }
 refresh();
}
static int hit(lv_point_t pt){
 for(int i=0;i<count;i++)if(_lv_area_is_point_on(&hits[i].box,&pt,0))return hits[i].action;
 return None;
}
static void event(lv_event_t *e){
 auto code=lv_event_get_code(e);
 if(code==LV_EVENT_DRAW_MAIN_END){dc=lv_event_get_draw_ctx(e);InstrumentTheme::nativePanel=true;layout();InstrumentTheme::nativePanel=false;dc=nullptr;return;}
 if(code==LV_EVENT_PRESS_LOST){pressed=None;refresh();return;}
 if(code!=LV_EVENT_PRESSED&&code!=LV_EVENT_RELEASED)return;
 auto *in=lv_indev_get_act();if(!in)return;
 lv_point_t pt{};lv_indev_get_point(in,&pt);
 int id=hit(pt);
 if(code==LV_EVENT_PRESSED){
   pressed=id;started=millis();
   if(id==Stop){pressed=None;universalStop();return;}
   refresh();return;
 }
 int previous=pressed;pressed=None;
 if(previous!=id||!id){refresh();return;}
 if(id==TapKey){
   if(rhythm.count)rhythm.add(started-releasedAt);
   releasedAt=millis();rhythm.add(releasedAt-started);
   if(rhythm.count==7)nav(Page::Result);else refresh();
   return;
 }
 operate(id,millis()-started>=800);
}
static void init(){
 Preferences prefs;
 if(prefs.begin("vu-panel",true)){
   previewEnabled=prefs.getBool("preview",true);
   uint8_t saved[3][4];
   if(prefs.getBytesLength("order")==sizeof order && prefs.getBytes("order",saved,sizeof saved)==sizeof saved){
     for(int i=0;i<3;++i){
       int mask=0;
       for(auto item:saved[i])if(item>=7+4*i && item<11+4*i)mask|=1<<((item-7)%4);
       if(mask==15)memcpy(order[i],saved[i],4);
     }
   }
   theme=prefs.getUChar("theme",0);if(theme>2)theme=0;
   if(prefs.getBytesLength("config")==sizeof config)prefs.getBytes("config",&config,sizeof config);
   if(config.version!=1||config.bank>2||config.density>2||config.idMinutes>60)config=Config{};
   for(auto &group:config.slots)for(auto &slot:group)if(slot>=19)slot=0;
   prefs.end();
 }
 myCall=readText("mycall");
 Preferences station;
 if(station.begin("cyd-qso",false)){
   if(station.isKey("station"))myCall=station.getString("station","");
   else if(myCall.length())station.putString("station",myCall);
 }
 favorites();idStart=millis();
 lv_mem_monitor_t mem{};lv_mem_monitor(&mem);
 if(mem.free_size<2048||mem.free_biggest_size<512)return;
 surfaceObj=lv_obj_create(lv_scr_act());if(!surfaceObj)return;
 lv_obj_remove_style_all(surfaceObj);
 lv_obj_set_size(surfaceObj,320,240);lv_obj_set_pos(surfaceObj,0,0);
 lv_obj_clear_flag(surfaceObj,LV_OBJ_FLAG_SCROLLABLE);
 lv_obj_add_flag(surfaceObj,LV_OBJ_FLAG_CLICKABLE);
 lv_obj_add_event_cb(surfaceObj,event,LV_EVENT_ALL,nullptr);
 auto *home=lv_btn_create(tabSettings);
 lv_obj_set_pos(home,10,171);lv_obj_set_size(home,290,32);
 auto *l=lv_label_create(home);lv_label_set_text_static(l,"Precision Instrument");lv_obj_center(l);
 lv_obj_add_event_cb(home,showPanel,LV_EVENT_CLICKED,nullptr);
 showPanel(nullptr);
}
static void invalidate(int y,int height){
 lv_area_t a=rect(0,y,320,height);
 lv_obj_invalidate_area(surfaceObj,&a);
}
static void poll(){
 if(!surfaceObj||hidden||Trainer::active())return;
 static uint32_t lastRevision=0;
 uint32_t rev=Storage760::logRevision();
 if(lastRevision!=rev && !adminSdBusy){
   Preferences station;
   if(station.begin("cyd-qso",true)&&station.isKey("station")){
     myCall=station.getString("station","");
     refresh();
   }
   lastRevision=rev;
 }
 auto phase=StationFeed::status.load();
 if(phase==StationFeed::Ready||phase==StationFeed::Failed){
    expiredFeed=phase==StationFeed::Failed;
    if(!expiredFeed)StationFeed::data=StationFeed::pending;
    else if(page==Page::Plan && StationFeed::data.stamp[0])note("Snapshot unavailable");
    StationFeed::status=StationFeed::Empty;refresh();
 }
 static uint32_t last=0;
 static bool audioActive=false;
 if(audioActive!=bool(previewUntil)){audioActive=bool(previewUntil);refresh();}
 const uint32_t now=millis();
 if(now-last<60)return;
 last=now;
 if(notice&&int32_t(now-noticeEnd)>=0){notice=nullptr;refresh();}
 remaining=config.idMinutes?config.idMinutes*60-min(unsigned(config.idMinutes)*60,unsigned((now-idStart)/1000u)):0;
 if(config.idMinutes&&now-idStart>=config.idMinutes*60000UL){
   idStart=now;note("Station ID reminder");
 }
 auto old=state;unsigned oldQ=waiting;
 bool oldTune=tuning,oldBeacon=beaconing;
 if(!WebControl::readSnapshot(TcpK3ng::session(),state))return;
 if(xSemaphoreTake(xMutex,0)!=pdTRUE)return;
 char live[37]={};
 if(*weather && now-weatherAt<1800000UL)strlcpy(live,weather,sizeof live);
 else weather[0]=0;
 waiting=buffer.length()+tcpMorse.length();
 char ahead[16]={};
 char c=sending.load();
 if(c){
   ahead[0]=c;
   const String &rest=buffer.length()?buffer:tcpMorse;
   snprintf(ahead+1,sizeof ahead-1,"%.12s",rest.c_str());
 }
 if(strcmp(ahead,nextText)){strlcpy(nextText,ahead,sizeof nextText);historyDirty=true;}
 tuning=isTuneMode||tcpTuneOwner.load();beaconing=beaconActive;
 const unsigned left=now-lastBeaconTime;
 unsigned seconds=left>=beaconInterval?0:(beaconInterval-left+999)/1000;
 UNLOCK();
 if(strcmp(live,solarNow)){strlcpy(solarNow,live,sizeof solarNow);if(page==Page::Plan)refresh();}
 bool busy=old.cw!=state.cw||old.key!=state.key||old.tx!=state.tx||oldQ!=waiting||oldTune!=tuning||oldBeacon!=beaconing;
 if(pressed==None&&!state.cw&&!waiting&&activeFav){activeFav=0;refresh();}
 if(page==Page::Home){
   char clock[12];ClockSettings::shortTime(clock,sizeof clock);
   if(strcmp(clock,nowText)||busy){strlcpy(nowText,clock,sizeof nowText);invalidate(0,27);}
   if(old.wpm!=state.wpm||old.freq!=state.freq||old.mode!=state.mode)invalidate(27,50);
   if(busy)invalidate(191,49);
   if(historyDirty){invalidate(78,62);historyDirty=false;}
 }else if(page==Page::Player||page==Page::Beacon||page==Page::Network||page==Page::Station||page==Page::Timing||page==Page::Contest||page==Page::Keyer||page==Page::Tools){
   static uint32_t changedAt=0;
   if((page==Page::Contest&&historyDirty)||now-changedAt>=500||busy||old.wpm!=state.wpm||old.volume!=state.volume||old.freq!=state.freq||old.mode!=state.mode){
     countdown=seconds;ClockSettings::dualTime(dualClock,sizeof dualClock);ClockSettings::shortTime(nowText,sizeof nowText);
     if(page==Page::Contest)historyDirty=false;
     changedAt=now;refresh();
   }
 }else if(busy)invalidate(0,36);
}
} // namespace Instrument

