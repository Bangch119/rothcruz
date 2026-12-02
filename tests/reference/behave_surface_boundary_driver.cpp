// Targeted surface fire cases at boundaries: dead moisture at extinction, herbaceous curing limits (30 and 120 %),
// very dry fuel, extreme wind and slope, no wind and no slope.
#include <cstdio>
#include <vector>
#include "behaveRun.h"
#include "fuelModels.h"
int main(){
  FuelModels fm; SpeciesMasterTable sp; BehaveRun b(fm, sp);
  int models[] = {1,2,3,4,5,6,7,8,9,10,11,12,13,101,102,103,104,105,106,107,108,109,121,122,123,124,
    141,142,143,144,145,146,147,148,149,161,162,163,164,165,181,182,183,184,185,186,187,188,189,201,202,203,204};
  printf("group,fm,m1,m10,m100,mlh,mlw,wind_mph,slope_pct,ros_ftmin,ib_btufts,fl_ft,ir_btuft2min\n");
  auto run=[&](const char* g,int m,double m1,double m10,double m100,double mh,double mw,double w,double s){
    b.surface.updateSurfaceInputs(m,m1,m10,m100,mh,mw,FractionUnits::Percent,w,SpeedUnits::MilesPerHour,
      WindHeightInputMode::DirectMidflame,0,WindAndSpreadOrientationMode::RelativeToUpslope,s,SlopeUnits::Percent,0,
      0,FractionUnits::Percent,0,LengthUnits::Feet,0,FractionUnits::Fraction);
    b.surface.doSurfaceRunInDirectionOfMaxSpread();
    printf("%s,%d,%.6g,%.6g,%.6g,%.6g,%.6g,%g,%g,%.9g,%.9g,%.9g,%.9g\n",g,m,m1,m10,m100,mh,mw,w,s,
      b.surface.getSpreadRate(SpeedUnits::FeetPerMinute), b.surface.getFirelineIntensity(FirelineIntensityUnits::BtusPerFootPerSecond),
      b.surface.getFlameLength(LengthUnits::Feet), b.surface.getReactionIntensity(HeatSourceAndReactionIntensityUnits::BtusPerSquareFootPerMinute));
  };
  for(int m: models){
    double mx = fm.getMoistureOfExtinctionDead(m, FractionUnits::Percent);
    for(double d: {-1.0,-0.1,-0.01,0.0,0.01,0.1,1.0}) { double v=mx+d; run("dead_extinction",m,v,v,v,60,90,5,30); }
    for(double h: {29.9,30.0,30.1,119.9,120.0,120.1}) run("herb_curing_limit",m,6,7,8,h,h+30,5,0);
    for(double w: {50.0,80.0}) for(double s: {100.0,150.0}) run("extreme_wind_slope",m,3,4,5,30,60,w,s);
    run("very_dry_calm",m,1,1,1,30,60,0,0);
  }
}
