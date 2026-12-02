"""R2, R4: sensitivity of the Uiseong worked example to its main inputs (one factor at a time)."""
import runpy, sys, numpy as np, pandas as pd
from rothcruz import (PUBLISHED, crown_fire, cruz2005_crown_ros, dead_fuel_moisture, required_crown_fraction,
                      scott_reinhardt, wind_multiplier)
ex = runpy.run_path(sys.argv[1]); H = ex["HOURS"]; OBS = ex["ROS_OBS"]; BASE = dict(ex["SITE"]); OPT = ex["OPTIONS"]
def run(wind_f=1.0, dm=0.0, opt=OPT, hours=None, **site):
    hh = H if hours is None else [h for h in H if hours(h)]
    w = np.array([h[2] for h in hh]) * wind_f; t = np.array([h[3] for h in hh]); rh = np.array([h[4] for h in hh])
    m1, m10, m100 = (np.asarray(x) + dm for x in dead_fuel_moisture(rh, t))
    s = {**BASE, **site}; u20 = w * 3.6 / 1.15
    cf = crown_fire(m1=m1, m10=m10, m100=m100, wind20_kmh=u20, options=opt, **s)
    c05 = cruz2005_crown_ros(w * 3.6, s["cbd_kgm3"], m1)["active"]
    sr = scott_reinhardt(m1=m1, m10=m10, m100=m100, wind20_kmh=u20, options=opt, **s)
    sat = lambda z: np.mean(crown_fire(m1=m1, m10=m10, m100=m100, wind20_kmh=z * u20, options=opt, **s)["surface_ros"])
    return dict(n=len(hh), R_s=np.mean(cf["surface_ros"]), R91=np.mean(cf["crown_ros"]), C05=np.mean(c05), SR_final=np.mean(sr["final_ros"]),
                f_R91=required_crown_fraction(OBS, cf["surface_ros"], cf["crown_ros"]), f_C05=required_crown_fraction(OBS, cf["surface_ros"], c05),
                m_s=wind_multiplier(OBS, sat), torch=int((sr["fire_type"] == 1).sum()), active=int((sr["fire_type"] == 3).sum()))
cases = [("base case", {}), ("wind x 0.8", dict(wind_f=0.8)), ("wind x 1.2", dict(wind_f=1.2)),
         ("dead fuel moisture -2 points", dict(dm=-2)), ("dead fuel moisture +2 points", dict(dm=2)),
         ("CBH 1 m", dict(cbh_m=1.0)), ("CBH 4 m", dict(cbh_m=4.0)), ("CBD 0.10 kg/m3", dict(cbd_kgm3=0.10)), ("CBD 0.20 kg/m3", dict(cbd_kgm3=0.20)),
         ("FMC 80 %", dict(fmc=80)), ("FMC 120 %", dict(fmc=120)), ("canopy cover 30 %", dict(canopy_cover_pct=30)), ("canopy cover 70 %", dict(canopy_cover_pct=70)),
         ("zero slope for surface fire too", dict(slope_pct=0.0)), ("slope 18.8 % in crown rate too", dict(opt=PUBLISHED)),
         ("measured hours only (no interpolation)", dict(hours=lambda h: not (h[0] == "Cheongsong" and h[1] >= "2025-03-25 21:00")))]
T = pd.DataFrame([dict(case=n, **run(**k)) for n, k in cases]); T.to_csv("uiseong_sensitivity.csv", index=False)
print(f"observed {OBS:.2f} m/min"); print(T.round(2).to_string(index=False))
# common wind factor at which Cruz et al. (2005) matches the observation
lo, hi = 1.0, 3.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if run(wind_f=mid)["C05"] < OBS: lo = mid
    else: hi = mid
print(f"common wind factor for Cruz et al. (2005) to reach the observation: {mid:.3f}")
