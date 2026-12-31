// VU22PR UI primitives, GPL-3.0. No task or hardware dependencies.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdio.h>
namespace Instrument {
struct Palette {
  uint32_t bg, panel, ink, faint, accent, onAccent, well, strip, warning, accept, danger;
  int radius;
};
constexpr Palette themes[] = {
 {0x0c121a,0x1d2b39,0xf1f7fd,0xafc2d5,0x4ae3eb,0x09171d,0x03090e,0x103744,0xff998b,0x176351,0xc5251b,6},
 {0xf6f4ee,0xe8e5f5,0x191b21,0x55516b,0x4735c5,0xffffff,0xebe9e3,0xdcd6ff,0xae2416,0xb9e3ce,0xffbfb5,16},
 {0x101914,0x314035,0xf8faf1,0xc8d5ca,0xd6fa43,0x101914,0x050a06,0x294320,0xffad9b,0x20634a,0xb52218,1}
};
inline uint8_t theme=0;
inline const Palette &colors(){return themes[theme];}
// Adapt the original custom-drawn trainer and QSO widgets without changing
// their touch geometry, active states, radio ownership or UI task lifetime.
inline uint32_t surface(uint32_t c){
 const auto &p=colors();
 switch(c){
 case 0x0a0a1a:return p.bg;
 case 0x0055aa:case 0x20364a:return p.panel;
 case 0x0088cc:case 0x6c879d:return p.faint;
 case 0x343b43:return p.well;
 case 0xffffff:case 0xf5faff:return p.ink;
 case 0x00ffff:case 0xffff00:case 0x00ff7f:return p.accent;
 case 0x007700:return p.accept;
 case 0xaa0000:return p.danger;
 case 0xffd24d:case 0xff6666:return p.warning;
 default:return c;
 }
}
// Last-pressed lever takes priority on a squeeze. A brief press during an
// element is latched for the next boundary. Owned only by morseTask.
struct Ultimatic {
 enum Lever : uint8_t { Up, Dit, Dah };
 bool oldDit=false,oldDah=false;
 Lever priority=Up, pending=Up;
 Lever sample(bool dit,bool dah,bool available){
   if(dit&&!oldDit)pending=priority=Dit;
   if(dah&&!oldDah)pending=priority=Dah;
   oldDit=dit;oldDah=dah;
   if(!available)return Up;
   Lever next=pending;pending=Up;
   if(next!=Up)return next;
   if(dit&&dah)return priority;
   return dit?Dit:dah?Dah:Up;
 }
};
struct History {
 static constexpr unsigned Capacity=2048;
 char data[Capacity]{};
 unsigned head=0,used=0;
 void append(char c){
   data[head]=c>=32 && c<=126?c:' ';
   head=(head+1)%Capacity;
   if(used<Capacity)++used;
 }
 void clear(){head=used=0;}
 // offset is measured backwards from the newest character.
 void line(char *out,unsigned width,unsigned offset) const {
   unsigned n=used>offset?used-offset:0;
   if(n>width)n=width;
   for(unsigned i=0;i<n;++i)out[i]=data[(head+Capacity-offset-n+i)%Capacity];
   out[n]=0;
 }
};
struct Rhythm {
 uint16_t length[7]{};
 unsigned count=0;
 void add(unsigned ms){if(count<7)length[count++]=ms>65535?65535:ms;}
 unsigned target(unsigned i,unsigned dit)const{return (i==0||i==4)?dit*3:dit;}
 int error(unsigned i,unsigned dit)const{return int(length[i])-int(target(i,dit));}
 unsigned worst(unsigned dit)const{
   unsigned index=0;
   for(unsigned i=1;i<count;++i){
     int a=error(i,dit),b=error(index,dit);
     if((a<0?-a:a)>(b<0?-b:b))index=i;
   }
   return index;
 }
};
inline int offsetMinutes(int hours,int remainder){
 return hours*60+((remainder>=-45 && remainder<=45 && remainder%15==0 &&
                 hours*60+remainder>=-720 && hours*60+remainder<=840)?remainder:0);
}
}
