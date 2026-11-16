#include <cassert>
#include <cstdio>
#include <string>
#include <cmath>
#include <ctime>
#include <cstdlib>
#include <initializer_list>
#include "local_forecast_message.h"

static const char* CONFIG="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
static constexpr int64_t NOW=1794794400;
static std::string sample() {
  char s[1024];
  std::snprintf(s,sizeof(s),"{\"v\":2,\"scope\":\"local_defense\",\"station_id\":\"STATION_001\",\"source_class\":\"physical_bench\","
    "\"advisory_only\":true,\"publication_eligible\":false,\"station1_qualified\":false,\"status\":\"available\",\"config\":\"%s\","
    "\"model\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"published_at\":%lld,\"generated_at\":%lld,"
    "\"input_at\":%lld,\"valid_until\":%lld,\"ttl_s\":60,\"points\":[[30,1.2,%lld],[60,1.3,%lld],[90,1.4,%lld]]}",CONFIG,
    static_cast<long long>(NOW),static_cast<long long>(NOW),static_cast<long long>(NOW-2),static_cast<long long>(NOW+60),
    static_cast<long long>(NOW-2+1800),static_cast<long long>(NOW-2+3600),static_cast<long long>(NOW-2+5400));
  return s;
}
static oled::ForecastView parse(const std::string& s,int64_t clock=NOW) {
  return forecast::parseLocal(reinterpret_cast<const uint8_t*>(s.data()),s.size(),"STATION_001",CONFIG,50000,clock,65);
}
static std::string change(std::string s,const std::string& a,const std::string& b) {
  auto at=s.find(a);assert(at!=std::string::npos);s.replace(at,a.size(),b);return s;
}
int main(int argc,char** argv) {
  int checks=0;
#define CHECK(v) do {assert(v);++checks;} while(0)
  auto s=sample();auto v=parse(s);
  CHECK(v.state==oled::ForecastState::AVAILABLE && v.localPointForecast && v.count==3);
  CHECK(v.points[0].depthCm==1.2F && std::isnan(v.points[0].lowerCm) && std::isnan(v.points[0].upperCm));
  CHECK(v.fresh(109999) && !v.fresh(110000));
  CHECK(parse(s,NOW+59).lifetimeMs==1000);
  CHECK(parse(s,NOW+60).state==oled::ForecastState::REJECTED);
  CHECK(parse(s,0).state==oled::ForecastState::REJECTED);
  CHECK(parse(s,NOW-6).state==oled::ForecastState::REJECTED);
  for (auto bad : {change(s,"local_defense","operational"),change(s,"STATION_001","STATION_002"),
       change(s,"physical_bench","synthetic"),change(s,"\"publication_eligible\":false","\"publication_eligible\":true"),
       change(s,"\"station1_qualified\":false","\"station1_qualified\":true"),
       change(s,"\"ttl_s\":60","\"ttl_s\":61"),change(s,"[30,1.2,","[30,66.0,"),
       change(s,"[60,1.3,","[30,1.3,"),change(s,"[30,1.2,","[30,-1.0,"),
       change(s,"\"advisory_only\":true","\"advisory_only\":false"),
       change(s,"\"v\":2","\"v\":1"),change(s,"[30,1.2,","[30,1.2,1.0,")}) {
    CHECK(parse(bad).state==oled::ForecastState::REJECTED && parse(bad).count==0);
  }
  CHECK(forecast::parse(reinterpret_cast<const uint8_t*>(s.data()),s.size(),"STATION_001",CONFIG,50000,NOW).state==oled::ForecastState::REJECTED);
  JsonDocument document;deserializeJson(document,s);
  document["status"]="invalid_data";document.remove("points");std::string withheld;serializeJson(document,withheld);
  CHECK(parse(withheld).state==oled::ForecastState::NOT_AVAILABLE && parse(withheld).count==0);
  oled::Inputs in;in.localTier=oled::Tier::NORMAL;in.forecast=v;
  in.nowMs=50000;in.sampleMs=49999;in.anySample=true;in.sampleValid=true;
  in.localForecastFeed=true;in.wifiUp=true;in.mqttUp=true;
  CHECK(oled::forecastVisible(in));
  in.mqttUp=false;CHECK(!oled::forecastVisible(in));in.mqttUp=true;
  in.wifiUp=false;CHECK(!oled::forecastVisible(in));in.wifiUp=true;
  in.sampleValid=false;CHECK(!oled::forecastVisible(in));in.sampleValid=true;
  in.forecast.state=oled::ForecastState::NOT_AVAILABLE;CHECK(!oled::forecastVisible(in));in.forecast=v;
  CHECK(in.localTier==oled::Tier::NORMAL && !oled::emergency(in));
  in.localTier=oled::Tier::EVACUATE;CHECK(oled::emergency(in));
  if(argc>=2 && argc<=4) {
    FILE* f=std::fopen(argv[1],"rb");assert(f);char body[1025];size_t n=std::fread(body,1,1024,f);std::fclose(f);
    auto real=forecast::parseLocal(reinterpret_cast<const uint8_t*>(body),n,"STATION_001",
      "198f54baa791602e1db4178dc104a229add527c35fe359d658dc4f6c389d7610",50000,
      argc>=3 ? std::strtoll(argv[2],nullptr,10) : static_cast<int64_t>(time(nullptr)),65);
    if(argc==4 && std::string(argv[3])=="expired") {
      CHECK(real.state==oled::ForecastState::REJECTED && real.count==0);
      in.forecast=real;in.localTier=oled::Tier::NORMAL;CHECK(!oled::forecastVisible(in));
    } else {
      CHECK(real.state==oled::ForecastState::AVAILABLE || real.state==oled::ForecastState::NOT_AVAILABLE);
    }
    const char* state=real.state==oled::ForecastState::AVAILABLE?"available":real.state==oled::ForecastState::NOT_AVAILABLE?"unavailable":"rejected";
    std::printf("decoded payload: %s, %u points\n",state,real.count);
  }
  std::printf("local OLED message tests: %d checks passed\n",checks);
}
