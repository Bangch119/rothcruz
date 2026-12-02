"""Sample code of Section 2.4 of the software paper; prints the values quoted there."""
import numpy as np
from rothcruz import BEHAVE_COMPAT, crown_fire, cruz2005_crown_ros

np.set_printoptions(precision=1)
wind10 = np.array([20.0, 30.0, 44.0])           # 10-m open wind (km/h)
site = dict(fuel=165,                           # standard fuel model 165 (TU5)
            m1=4, m10=5, m100=6, mlh=30, mlw=90,# fuel moistures (%)
            fmc=100, slope_pct=20.0,            # foliar moisture (%), slope (%)
            cbh_m=2.0, cbd_kgm3=0.15,           # base height (m), CBD (kg/m3)
            canopy_cover_pct=50, canopy_height_m=15.0)
u20 = wind10 / 1.15                             # 20-ft open wind (km/h)
out = crown_fire(wind20_kmh=u20, **site)        # published mode (default)
print(out["surface_ros"], out["crown_ros"])     # m/min: [1.2 1.6 2.1], [10.1 16.7 27.6]
c05 = cruz2005_crown_ros(wind10, 0.15, 4.0)     # Cruz et al.: wind, CBD, moisture
print(c05["active"])                            # m/min: [57.7 83.1 117.3]
# As the BehavePlus engine computes it (Table 3 of the paper):
# here the crown fire rate omits the slope
eng = crown_fire(wind20_kmh=u20, **site, options=BEHAVE_COMPAT)
print(eng["crown_ros"])                         # m/min: [9.4 16.0 26.8]
