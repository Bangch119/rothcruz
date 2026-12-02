"""R1.1: how much each documented divergence changes spread rate, fireline intensity and fire type.
Each divergence is switched on alone, starting from PUBLISHED; the last row switches all (BEHAVE_COMPAT)."""
import sys, numpy as np, pandas as pd
from rothcruz import PUBLISHED, BEHAVE_COMPAT, fuel_model, rothermel, scott_reinhardt
REF = sys.argv[1]
S = pd.read_csv(f"{REF}/behave_surface_reference.csv")
C = pd.read_csv(f"{REF}/behave_crown_sr_reference.csv")
cases = [("D1 curing", dict(curing="behaveplus")), ("D2 crown ratio", dict(override_crown_ratio=True)),
         ("D3/D4/D8 engine constants", dict(engine_constants=True)), ("D5 Van Wagner limits", dict(van_wagner_limits=True)),
         ("D6 wind limit (effective wind)", dict(wind_limit="effective")), ("D7 slope factor cap", dict(cap_slope_factor=True)),
         ("D9 FM7 live SAV", dict(fuel_table="engine")), ("D10 slope in crown rate", dict(crown_slope=False)),
         ("all (BEHAVE_COMPAT)", None)]
def surf(o):
    ros, ib = [], []
    for fm, g in S.groupby("fm", sort=True):
        r = rothermel(fuel_model(fm, o), g.m1/100, g.m10/100, g.m100/100, g.mlh/100, g.mlw/100, g.wind_mph*88.0, g.slope_pct/100, options=o)
        ros.append(np.asarray(r["ros"])); ib.append(np.asarray(r["ib"]))
    return np.concatenate(ros), np.concatenate(ib)
def crown(o):
    out = {k: [] for k in ("final_ros", "final_ib", "fire_type")}
    for fm, g in C.groupby("fm", sort=True):
        r = scott_reinhardt(fm, g.m1, g.m10, g.m100, g.mlh, g.mlw, g.fmc, g.wind20_kmh, g.slope_pct, g.cbh_m, g.cbd, g.cc_pct, g.ch_m, g.cr, options=o)
        for k in out: out[k].append(np.asarray(r[k]))
    return {k: np.concatenate(v) for k, v in out.items()}
def rel(a, b):
    m = np.abs(b) > 1e-9
    return np.abs(a[m] - b[m]) / np.abs(b[m])
s0r, s0i = surf(PUBLISHED); c0 = crown(PUBLISHED)
rows = []
for name, ch in cases:
    o = BEHAVE_COMPAT if ch is None else PUBLISHED.replace(**ch)
    sr, si = surf(o); c = crown(o)
    d_sr, d_cr = rel(sr, s0r), rel(c["final_ros"], c0["final_ros"])
    rows.append(dict(divergence=name,
        surface_ros_cases_changed_gt_1pct=int((d_sr > 0.01).sum()), surface_ros_max_pct=100*d_sr.max(),
        surface_ib_max_pct=100*rel(si, s0i).max(),
        final_ros_cases_changed_gt_1pct=int((d_cr > 0.01).sum()), final_ros_median_changed_pct=100*np.median(d_cr[d_cr > 1e-9]) if (d_cr > 1e-9).any() else 0.0,
        final_ros_max_pct=100*d_cr.max(), final_ib_max_pct=100*rel(c["final_ib"], c0["final_ib"]).max(),
        fire_type_changes=int((c["fire_type"] != c0["fire_type"]).sum())))
T = pd.DataFrame(rows); T.to_csv("divergence_effect_sizes.csv", index=False)
print(f"surface grid {len(S)} cases, Scott & Reinhardt grid {len(C)} cases")
print(T.round(3).to_string(index=False))
