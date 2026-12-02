"""R3, R4: run time for scalar and array inputs (median of repeated runs)."""
import platform, time, numpy as np, pandas as pd, rothcruz
from rothcruz import fuel_model, rothermel, crown_fire, scott_reinhardt
def t(fn, reps):
    out = []
    for _ in range(reps):
        a = time.perf_counter(); fn(); out.append(time.perf_counter() - a)
    return float(np.median(out))
rng = np.random.default_rng(1); fm = fuel_model(165)
rows = []
for n in (1, 100, 10_000, 1_000_000):
    m1 = rng.uniform(3, 12, n); w = rng.uniform(0, 1500, n); s = rng.uniform(0, 0.6, n)
    reps = 50 if n <= 10_000 else 5
    rows.append(("Rothermel surface (rothermel)", n, t(lambda: rothermel(fm, m1/100, (m1+1)/100, (m1+2)/100, 0.6, 0.9, w, s), reps)))
    if n <= 10_000 or True:
        u = rng.uniform(0, 60, n)
        rows.append(("surface + crown, Rothermel 1991 (crown_fire)", n, t(lambda: crown_fire(165, m1, m1+1, m1+2, 60, 90, 100, u, s*100, 2.0, 0.15, 50, 15.0), reps)))
        rows.append(("Scott & Reinhardt chain (scott_reinhardt)", n, t(lambda: scott_reinhardt(165, m1, m1+1, m1+2, 60, 90, 100, u, s*100, 2.0, 0.15, 50, 15.0), reps)))
T = pd.DataFrame(rows, columns=["function", "n_cases", "seconds"]); T["microseconds_per_case"] = 1e6 * T.seconds / T.n_cases
T.to_csv("performance.csv", index=False)
print(f"Python {platform.python_version()}, NumPy {np.__version__}, rothcruz {rothcruz.__version__}, {platform.processor() or platform.machine()}, {platform.system()}")
print(T.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
