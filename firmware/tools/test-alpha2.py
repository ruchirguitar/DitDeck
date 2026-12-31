"""Build isolated host checks from the same functions as the ESP32 sketch."""
import gzip
import re
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'IW1RMM_CW_Encoder'
storage = (root/'Storage760.cpp').read_text()
clock = (root/'ClockSettings.cpp').read_text()
ino = (root/'IW1RMM_CW_Encoder.ino').read_text()
web = (root/'WebControlPage.h').read_text().split('R"HTML(',1)[1].split(')HTML"',1)[0]
packed = (root/'WebControlPageGzip.h').read_text()
assert gzip.decompress(bytes(int(n,16) for n in re.findall('0x([0-9a-f]{2})',packed))) == web.encode()
js = web.split('<script>',1)[1].split('</script>',1)[0]
def fn(src,name):
    start=src.index(name)
    return src[start:src.index('\n}',start)+2]+'\n'

with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    def run(*args):
        subprocess.run(args,cwd=d,check=True)
    (d/'web.js').write_text(js)
    run('node','--check','web.js')
    (d/'weather.js').write_text(fn(js,'function weatherLine(')+"""
const assert=require('node:assert');
const time_tag='2026-12-28T20:00:00',now=Date.parse(time_tag+'Z');
const flux=[{time_tag,flux:111}], indices=[{time_tag,Kp:2.33,a_running:9}];
const msg=weatherLine(flux,indices,now);
assert.equal(msg,'NOAA 20:00Z SFI 111 KP 2.3 A 9');
assert.match(msg,/^[0-9A-Z .:/-]{1,36}$/);
assert.throws(()=>weatherLine(flux,indices,now+86400000));
assert.throws(()=>weatherLine([],indices,now));
assert.throws(()=>weatherLine(flux,[{time_tag,Kp:-1}],now));
""")
    run('node','weather.js')
    cpp = r'''
#include "Storage760.h"
#include <algorithm>
#include <atomic>
#include <cassert>
#include <cerrno>
#include <cctype>
#include <cstring>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <string>
#include <sys/stat.h>
#include <unistd.h>
using namespace std;
void vTaskDelay(int){}
int constrain(long n,long lo,long hi){return clamp(n,lo,hi);}
namespace Storage760 {
bool existingLog(const char *id,char (&path)[LogPathSize]){strcpy(path,"log.adi");return true;}
''' + storage[storage.index('bool writeAll('):storage.index('void logResources(')] + fn(storage,'bool inspect(') + fn(storage,'const char *removeRecord(') + fn(storage,'bool page(') + r'''
}
atomic<int> baseOffset;
bool saveOffset(int m){if(m < -720 || m > 840)return false;baseOffset=m;return true;}
''' + fn(clock,'const char *exactOffset(')+fn(clock,'bool setOffsetText(')+r'''
bool ditOnFlag,dahOnFlag,manual_ON,ditToneFlag,dahToneFlag,callMode,stopRequested,adminSdBusy;
bool isTuneMode,beaconActive,morseBufferBusy,paddleChar,down;
atomic<int> tcpTuneOwner;
int sdState=0;
enum { SD_IDLE,SD_PLAYING,SD_PAUSED };
string buffer,tcpMorse;
namespace Trainer { bool active(){return false;} }
namespace Instrument {bool halt,practice;unsigned previewUntil;}
bool paddleIdle(){return !down;}
''' + fn(ino,'static bool manualBusy() {') + fn(ino,'static bool exclusiveReady(') + fn(ino,'static bool hostCanAppend(){') + r'''
string readLog(const char *file){
 ifstream f(file); return string(istreambuf_iterator<char>(f),{});
}
int main(){
 assert(exclusiveReady() && hostCanAppend());
 for(auto *flag:{&Instrument::halt,&Instrument::practice,&isTuneMode,&beaconActive,&callMode,&stopRequested}){
   *flag=true;assert(!exclusiveReady(true) && !hostCanAppend());*flag=false;
 }
 Instrument::practice=true;assert(!exclusiveReady()&&exclusiveReady(false,true));
 down=true;assert(!exclusiveReady(false,true));down=false;Instrument::practice=false;
 Instrument::previewUntil=3000;assert(!hostCanAppend()&&!exclusiveReady());Instrument::previewUntil=0;
 sdState=SD_PAUSED;assert(exclusiveReady(true)&&!exclusiveReady());
 down=true;assert(!exclusiveReady(true));down=false;
 isTuneMode=true;assert(!exclusiveReady(true));isTuneMode=false;
 sdState=SD_PLAYING;assert(!exclusiveReady(true)&&!hostCanAppend());
 assert(setOffsetText("+05:30")&&baseOffset==330&&string(exactOffset(false))=="+05:30");
 assert(setOffsetText("-00:15")&&baseOffset==-15&&string(exactOffset(false))=="-00:15");
 assert(setOffsetText("1")&&string(exactOffset(false))=="1");
 for(auto v:{"14:15","-12:30","++01","1:61","1:13","-:15"})assert(!setOffsetText(v));
 using namespace Storage760;
 const string a="<CALL:3>A1A <APP_TEST:5><eor> <EOR>";
 const string b="<CALL:3>B2B <COMMENT:600>"+string(600,'Z')+" <EOR>";
 const string c="<CALL:3>C3C <EOR>";
 const string original=string(QsoAdif::Header)+a+b+c;
 ofstream("log.adi")<<original;
 unsigned total=0;uint32_t stamp=0;
 char row[QsoAdif::RecordSize]{};
 assert(page("log.adi",1,total,row,&stamp)&&total==3&&strstr(row,"B2B"));
 ofstream("log.adi")<<QsoAdif::Header<<a<<c<<b;
 assert(removeRecord("log.adi",1,total,stamp));
 ofstream("log.adi")<<original;
 ofstream("CWEDIT.TMP")<<"user file";
 assert(removeRecord("log.adi",1,total,stamp));
 assert(readLog("CWEDIT.TMP")=="user file"&&readLog("log.adi")==original);
 unlink("CWEDIT.TMP");
 assert(!removeRecord("log.adi",1,total,stamp));
 assert(readLog("CW0001.BAK")==original && readLog("log.adi")==string(QsoAdif::Header)+a+c);
 for(unsigned n=2;n>0;--n){
   assert(page("log.adi",0,total,row,&stamp)&&total==n);
   assert(!removeRecord("log.adi",0,total,stamp));
 }
 assert(page("log.adi",0,total,row,&stamp)&&total==0);
 ofstream("log.adi")<<a;
 assert(page("log.adi",0,total,row,&stamp)&&total==1);
 assert(!removeRecord("log.adi",0,total,stamp));
 assert(readLog("log.adi")==QsoAdif::Header);
 puts("Passed ownership, time zone, ADIF deletion, backups, stale view, NOAA fixtures and web payload tests");
}
'''
    (d/'checks.cpp').write_text(cpp.replace('"/sd/','"'))
    run('c++','-std=c++17','-I'+str(root),'checks.cpp','-o','checks')
    run('./checks')
    run('c++','-std=c++17',str(root.parent/'tools/test-core.cpp'),'-o','core')
    run('./core')
