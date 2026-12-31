// Local snapshot shared with a desktop collector via the existing TXT uploader.
// Only the SD worker reads files. The UI consumes a completed copy.
#pragma once
#include "SdWorker.h"
#include "Storage760.h"
#include <atomic>
#include <cstdio>
#include <cstring>
namespace StationFeed {
struct Spot {char call[21],band[9],mhz[17];};
struct Data {
 char stamp[29],solar[37],bands[37];
 Spot spots[4];
 unsigned count;
};
inline Data data{},pending{};
enum Status { Empty,Loading,Ready,Failed };
inline std::atomic<Status> status{Empty};
inline void load(void *){
 bool ok=false;
 if(Storage760::begin()==Storage760::Access::Ready){
   FILE *f=fopen("/sd/STATION.TXT","r");
   if(f){
     Data next{};
     char row[96];unsigned n=0;bool valid=true;
     while(n<7&&fgets(row,sizeof row,f)){
       if(!strchr(row,'\n')&&!feof(f)){valid=false;break;}
       row[strcspn(row,"\r\n")]=0;
       if(strspn(row," ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789./:+-%,")!=strlen(row)){valid=false;break;}
       if(n==0)snprintf(next.stamp,sizeof next.stamp,"%.28s",row);
       else if(n==1)snprintf(next.solar,sizeof next.solar,"%.36s",row);
       else if(n==2)snprintf(next.bands,sizeof next.bands,"%.36s",row);
       else{
         auto &spot=next.spots[next.count];
         char extra;
         if(sscanf(row,"%20[A-Z0-9/],%8[A-Z0-9.],%16[0-9.]%c",spot.call,spot.band,spot.mhz,&extra)!=3){valid=false;break;}
         ++next.count;
       }
       n++;
     }
     ok=valid&&!ferror(f)&&n>=3&&*next.stamp&&*next.bands&&*next.solar;
     if(ok)pending=next;
     fclose(f);
   }
   Storage760::end();
 }
 status.store(ok?Ready:Failed);
}
inline bool request(){
 if(status.load()!=Empty||SdWorker::reserve()!=SdWorker::Slot::Ready)return false;
 status.store(Loading);
 SdWorker::dispatch(load,nullptr);
 return true;
}
}
