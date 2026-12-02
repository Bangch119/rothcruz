// Fine sweep of canopy base height and wind so that many cases lie close to the crown fire initiation
// (Van Wagner) and active crowning thresholds; Scott & Reinhardt outputs and fire type.
#include <cstdio>
#include "behaveRun.h"
#include "fuelModels.h"
int main(){
  FuelModels fm; SpeciesMasterTable sp; BehaveRun b(fm, sp);
  int models[]={2,8,9,10,102,122,145,161,165,183,186,188,189};
  double w20s[]={10,20,30,40,60}; double cbds[]={0.05,0.15,0.3};
  double m1=4, mlh=60, fmc=100, slope=0, cc=50, ch=15, cr=0.5;
  printf("fm,m1,m10,m100,mlh,mlw,fmc,wind20_kmh,slope_pct,cbh_m,cbd,cc_pct,ch_m,cr,surf_ros_mmin,crown_ros_mmin,cfb,final_ros_mmin,final_ib_kwm,o_active_kmh,fire_type\n");
  for(int m: models) for(double w: w20s) for(double cbd: cbds) for(int k=1;k<=60;k++){
    double cbh=0.2*k, m10=m1+1, m100=m1+2, mlw=mlh+30;
    b.crown.updateCrownInputs(m,m1,m10,m100,mlh,mlw,fmc,FractionUnits::Percent,w,SpeedUnits::KilometersPerHour,
      WindHeightInputMode::TwentyFoot,0,WindAndSpreadOrientationMode::RelativeToUpslope,slope,SlopeUnits::Percent,0,
      cc,FractionUnits::Percent,ch,cbh,LengthUnits::Meters,cr,FractionUnits::Fraction,cbd,DensityUnits::KilogramsPerCubicMeter);
    b.crown.doCrownRunScottAndReinhardt();
    printf("%d,%g,%g,%g,%g,%g,%g,%g,%g,%.6g,%g,%g,%g,%g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%d\n",m,m1,m10,m100,mlh,mlw,fmc,w,slope,cbh,cbd,cc,ch,cr,
      b.crown.getSurfaceFireSpreadRate(SpeedUnits::MetersPerMinute), b.crown.getCrownFireSpreadRate(SpeedUnits::MetersPerMinute),
      b.crown.getCrownFractionBurned(), b.crown.getFinalSpreadRate(SpeedUnits::MetersPerMinute),
      b.crown.getFinalFirelineIntesity(FirelineIntensityUnits::KilowattsPerMeter),
      b.crown.getCriticalOpenWindSpeed(SpeedUnits::KilometersPerHour), (int)b.crown.getFireType());
  }
}
