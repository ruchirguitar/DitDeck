"""Observe the actual desktop LVGL transcript renderer after check-display.py."""
from pathlib import Path
import subprocess, sys
work=Path(sys.argv[1]).resolve()
d=work/'display'
root=Path(__file__).resolve().parents[1]/'IW1RMM_CW_Encoder'
lib=work/'libraries/lvgl'
s=(d/'preview.cpp').read_text().split('void run(){')[0]
s=s.replace('static void cell(', 'static char observed[3][320];\nstatic void cell(')
a=s.index('{',s.index('static void cell('))+1
s=s[:a]+'\n observed[(y-78)/21][x]=c;\n'+s[a:]
fixture=(d/'preview.cpp').read_text()
s+=fixture[fixture.index('void run(){'):fixture.index(' strcpy(dualClock')]+"""
 page=Page::Home;
 for(theme=0;theme<3;theme++)for(int density=0;density<3;density++){
   config.density=density;
   int w=density==0?32:density==1?42:24;
   string sent;
   history.clear();visibleCount=0;
   for(int n=0;n<=3*w+2;n++){
     if(n){char c='A'+n%26;sent+=c;history.append(c);visibleCount++;}
     if(n>3&&n%w>1&&n%w<w-1)continue;
     for(int live=0;live<=1;live++){
       strcpy(nextText,live?"ZNEXT":"");
       memset(observed,0,sizeof observed);
       lv_obj_invalidate(obj);lv_refr_now(disp);
       string full=sent+(live?"Z":"");
       for(int r=0;r<3;r++)for(int k=0;k<w;k++){
         int j=int(full.size())-(3-r)*w+k;
         assert(observed[r][11+k*298/w]==(j<0?0:full[j]));
       }
       for(int y:{98,119})for(int x=6;x<314;x++)assert(frame[y][x].full==lv_color_white().full);
     }
   }
 }
 puts("PASS right-to-left shifts, overflow, active cell, white dividers across 3 themes and 3 densities");
}
}
int main(){Instrument::run();}
"""
(d/'transcript.cpp').write_text(s)
subprocess.run(['c++','-std=c++17','-I.','-I'+str(root),'-I'+str(lib),'transcript.cpp','build/liblv.a','-o','transcript'],cwd=d,check=True)
subprocess.run(['./transcript'],cwd=d,check=True)
