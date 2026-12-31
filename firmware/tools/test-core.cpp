#include "../IW1RMM_CW_Encoder/InstrumentCore.h"
#include "../IW1RMM_CW_Encoder/TouchCalibration.h"
#include "../IW1RMM_CW_Encoder/TrainerReception.h"
#include "../IW1RMM_CW_Encoder/MorseSpacing.h"
#include <cassert>
#include <string>

int main() {
  using namespace Instrument;
  History h;
  char row[43];
  std::string expected;
  for (int i=0;i<4600;++i) {
    char c='A'+i%26;
    expected += c;
    h.append(c);
  }
  assert(h.used==History::Capacity);
  for (unsigned width : {24,30,32,42}) {
    for (unsigned off=0;off<h.used+10;off++) {
      h.line(row,width,off);
      auto n=off>=h.used?0:std::min(width,h.used-off);
      assert(expected.substr(expected.size()-off-n,n)==row);
    }
  }
  h.clear();
  h.append('\n');
  h.line(row,32,0);
  assert(std::string(row)==" ");
  assert(offsetMinutes(5,30)==330 && offsetMinutes(-3,-30)==-210);
  assert(offsetMinutes(5,45)==345 && offsetMinutes(14,15)==840);
  assert(offsetMinutes(0,-15)==-15 && offsetMinutes(1,17)==60);

  Ultimatic u;
  assert(u.sample(true,false,true)==u.Dit);
  assert(u.sample(true,true,false)==u.Up);
  assert(u.sample(true,true,true)==u.Dah);
  assert(u.sample(true,true,true)==u.Dah);
  assert(u.sample(true,false,true)==u.Dit);
  assert(u.sample(true,true,false)==u.Up);
  assert(u.sample(false,false,true)==u.Dah);
  assert(u.sample(false,false,true)==u.Up);
  Rhythm r;
  for (int v : {180,60,60,120,180,60,60,900}) r.add(v);
  assert(r.count==7 && r.worst(60)==3 && r.error(3,60)==60);

  TouchBounds b{};
  int x[]={500,3500,3500,500},y[]={500,500,3500,3500};
  assert(extrapolateTouch(x,y,320,240,20,b) && touchBoundsValid(b));
  x[2]=4096;
  assert(!extrapolateTouch(x,y,320,240,20,b));
  auto gaps=MorseSpacing::weightedParisGaps(20,60,180,60,60);
  assert(gaps.character==180 && gaps.word==420);
  assert(MorseSpacing::farnsworth(10,1,20).word>420);

  using namespace TrainerReception;
  Alignment a{};
  align("CQ TEST","CQ TAST",a);
  Statistics stats{};
  Attempt attempt{};
  attempt.check(a,stats);
  attempt.check(a,stats);
  assert(stats.completed==1 && stats.overall.replaced==1 && stats.errors['E'-'A']==1);
  attempt={};
  attempt.revealed=true;
  attempt.check(a,stats);
  assert(stats.revealed==1 && stats.overall.checked==1);
  puts("Core checks passed");
}
