"""R4: independent check of published mode against Andrews (2018, RMRS-GTR-371, Table 8a-8e): characteristic SAV,
bulk density and relative packing ratio of the 53 standard fuel models, as printed (rounded) in the report."""
import re, sys, numpy as np, pandas as pd
from rothcruz import FUEL_MODELS, PUBLISHED, BEHAVE_COMPAT, fuel_model, rothermel
lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
a = next(i for i, l in enumerate(lines) if "Table 8a—Standard fuel model" in l); b = next(i for i, l in enumerate(lines) if "Table 9—" in l)
toks = " ".join(lines[a:b]).replace(",", "").split()
num = lambda t: t == "--" or re.fullmatch(r"\d+(\.\d+)?", t) is not None
rows = []
for i, t in enumerate(toks):
    if t in ("S", "D") and i + 13 < len(toks) and all(num(x) for x in toks[i + 1:i + 14]):
        fm = next(int(x) for x in reversed(toks[max(0, i - 25):i]) if x.isdigit() and int(x) in FUEL_MODELS)
        v = toks[i + 1:i + 14]
        rp = v[12][:4] if v[12].count(".") == 1 and len(v[12].split(".")[1]) > 2 else v[12]   # "0.336" = 0.33 run into the next code "6"
        rows.append(dict(fm=fm, type=t, sav_lw=None if v[7] == "--" else float(v[7]), sigma_pub=float(v[10]), rhob_pub=float(v[11]), relpack_pub=float(rp)))
T = pd.DataFrame(rows).drop_duplicates("fm")
assert len(T) == 53, len(T)
for name, o in (("published", PUBLISHED), ("engine", BEHAVE_COMPAT)):
    s, rb, rp = [], [], []
    for fm in T.fm:
        f = fuel_model(int(fm), o); r = rothermel(f, .06, .07, .08, 2.0, 2.0, 0.0, 0.0, options=o)   # herbaceous 200 %: no load transfer
        s.append(float(r["sigma"])); rp.append(float(r["rel_packing"])); rb.append(float(r["beta"]) * 32.0)   # bulk density = beta * particle density
    T[f"sigma_{name}"], T[f"rhob_{name}"], T[f"relpack_{name}"] = s, rb, rp
T.to_csv("andrews2018_table8_check.csv", index=False)
for name in ("published", "engine"):
    ds = (T[f"sigma_{name}"].round() - T.sigma_pub).abs(); dr = (T[f"rhob_{name}"].round(2) - T.rhob_pub).abs(); dp = (T[f"relpack_{name}"].round(2) - T.relpack_pub).abs()
    print(f"{name:9s}: char. SAV equal after rounding {int((ds == 0).sum())}/53 (max diff {ds.max():.0f} ft2/ft3), "
          f"bulk density {int((dr < 0.005).sum())}/53, relative packing ratio {int((dp < 0.005).sum())}/53")
    bad = T[(ds > 0) | (dr >= 0.005) | (dp >= 0.005)]
    if len(bad): print(bad[["fm", "sigma_pub", f"sigma_{name}", "rhob_pub", f"rhob_{name}", "relpack_pub", f"relpack_{name}"]].round(3).to_string(index=False))
