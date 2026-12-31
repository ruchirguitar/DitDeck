#include <initializer_list>
#include "../IW1RMM_CW_Encoder/Sidetone.h"
#include <cassert>
#include <cmath>
#include <cstdio>
using namespace Sidetone;
int main(){
 for(int i=0;i<=4;++i){
   assert(legacy(fromLegacy(i))==i);
   assert(profile(i)==fromLegacy(i?5-i:0));
 }
 for(int hz:{300,600,650,1200}){
   long long prev=-1;
   for(int n=0;n<=10;n++){
     assert(profile(128+n)==n);
     Voice v;
     for(int k=0;k<256;k++)v.wave[k]=lround(127*sin(2*M_PI*k/256));
     for(int k=0;k<=fade;k++)v.shape[k]=lround(32767*(1-cos(M_PI*k/fade))/2);
     v.step=increment(hz)&0xffffff00u;
     const int target=peak[n]<<8, bias=peak[n]+margin>128?128:peak[n]+margin;
     for(int k=0;k<fade;k++)v.sample(true,target);
     assert(v.level==target&&v.env==fade);
     long long energy=0;
     int crossings=0,last=0;
     for(int k=0;k<int(rate);k++){
       int y=int(v.sample(true,target))-bias;
       assert(abs(y)<=peak[n]);
       energy+=y*y;
       if(last<=0&&y>0)crossings++;
       last=y;
     }
     assert(energy>prev&&(!n?energy==0:abs(crossings-hz)<=1));
     prev=energy;
     for(int k=0;k<fade;k++)v.sample(false,0);
     assert(!v.env&&v.sample(false,0)==0);
   }
 }
 puts("PASS mute, ten increasing levels, pitch, release and legacy levels");
}
