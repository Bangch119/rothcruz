# rothcruz

[![DOI](https://zenodo.org/badge/1420286932.svg)](https://doi.org/10.5281/zenodo.23387345)

Rothermel surface fire spread model and crown fire models in Python, verified case by case against the
official BehavePlus calculation engine ([firelab/behave](https://github.com/firelab/behave)).

**Version 0.3.0.** Python >= 3.9, NumPy >= 1.21. Documentation is this README and `docs/divergences.md`; the analyses
added for the software paper are in `paper/revision/`. `python examples/snippet.py` prints the values of the code
example in the paper.

## What it computes

* Surface fire: Rothermel (1972) with the revisions of Albini (1976), the 53 standard fuel models, dynamic curing
  (Scott and Burgan 2005), wind adjustment factor.
* Crown fire: Van Wagner (1977) initiation and active-crown criteria; crown fire spread rate of Rothermel (1991) and of
  Cruz et al. (2005) (active and passive); crown fraction burned and final spread rate of Scott and Reinhardt (2001).
* Dead fuel moisture from temperature and relative humidity (equilibrium moisture content of Simard 1968).
* Diagnostics for comparing models with an observed spread rate: the required fraction of time in active crown spread
  `required_crown_fraction` and the wind multiplier `wind_multiplier` (e.g. the surface-only multiplier m_s).
* All functions take scalars or NumPy arrays.

`python examples/uiseong_2025_interval.py` reproduces the worked example of the software paper (one interval of the
2025 Uiseong fire, Korea).

## Install and use

```
pip install -e .            # from a clone of this repository
```

```python
import numpy as np
from rothcruz import BEHAVE_COMPAT, crown_fire, cruz2005_crown_ros

wind10 = np.array([20.0, 30.0, 44.0])            # 10-m open wind (km/h)
site = dict(fuel=165,                            # fuel model TU5
            m1=4, m10=5, m100=6, mlh=30, mlw=90, # fuel moisture (%)
            fmc=100, slope_pct=20.0,             # foliar moisture, slope (%)
            cbh_m=2.0, cbd_kgm3=0.15,            # canopy base height, CBD
            canopy_cover_pct=50, canopy_height_m=15.0)
u20 = wind10 / 1.15                              # 20-ft wind (km/h)
out = crown_fire(wind20_kmh=u20, **site)         # published mode (default)
r91 = out["crown_ros"]                           # Rothermel (1991), m/min
c05 = cruz2005_crown_ros(wind10, 0.15, 4.0)["active"]  # Cruz et al. (2005)
eng = crown_fire(wind20_kmh=u20, **site, options=BEHAVE_COMPAT)  # as the engine
```


## Two modes

Every function takes `options=`. `PUBLISHED` (the default) follows the original equations and tables; `BEHAVE_COMPAT`
reproduces the BehavePlus engine. Single differences can be switched with `ModelOptions`; each field is one entry of
[docs/divergences.md](docs/divergences.md).

```python
from rothcruz import BEHAVE_COMPAT, PUBLISHED, crown_fire

out_engine = crown_fire(165, 4, 5, 6, 30, 90, 100, 25.0, 20.0, 2.0, 0.15, 50, 15.0, options=BEHAVE_COMPAT)
out_limit  = crown_fire(165, 4, 5, 6, 30, 90, 100, 25.0, 20.0, 2.0, 0.15, 50, 15.0,
                        options=PUBLISHED.replace(wind_limit="effective"))   # Rothermel (1972) wind limit
```

| Field | Engine behaviour reproduced when set | ID |
|---|---|---|
| `curing="behaveplus"` | rounded curing coefficients | D1 |
| `override_crown_ratio=True` | a user crown ratio is replaced by (CH - CBH)/CH | D2 |
| `engine_constants=True` | the engine's unit constants and classification order | D3, D4, D8 |
| `van_wagner_limits=True` | FMC at least 30 %, CBH at least 0.1 m | D5 |
| `wind_limit` | `"none"` (both presets), `"midflame"`, `"effective"` (Rothermel 1972), `"effective_andrews2013"` (96.8 I_R^(1/3)) | D6 |
| `cap_slope_factor=True` | slope factor capped at 0.9 I_R (very steep slopes) | D7 |
| `fuel_table="engine"` | live SAV of fuel model 7 is 1500, not Albini's 1550 | D9 |
| `crown_slope=False` | crown fire spread rate without slope (also Rothermel's rule for runs across uneven terrain) | D10 |

## Verification against the engine

`pip install -e ".[test]" && pytest` compares the code with outputs of the engine at two pinned commits, d4acc8a and
836a0ed (`tests/reference/README.md` explains how they were generated). Every output must satisfy
|a - b| <= 1e-6 |b| + 1e-9, where b is the engine value; the absolute term covers zero references. The reference data,
drivers and build commands are archived as a dataset: https://doi.org/10.5281/zenodo.23386397

| Set | Cases | Largest relative difference in spread rate |
|---|---|---|
| Surface fire grid | 7,632 | 4.9e-9 |
| Crown fire grid (Rothermel 1991) | 5,265 | 6.1e-9 |
| Scott and Reinhardt grid (final spread rate) | 33,696 | 1.8e-7 |
| Surface boundary cases (836a0ed) | 954 | within tolerance |
| Crown fire thresholds (836a0ed) | 11,700 | within tolerance |
| Wind limit enabled (836a0ed) | 9,540 | within tolerance |
| Fire type (surface, torching, conditional, crowning) | 50,661 | identical in all cases |
| Slope factor cap at very steep slopes | 18 | within 1e-3 (the reference prints two decimals) |

All of these use `BEHAVE_COMPAT` (the wind-limit set with `wind_limit="effective"`). Values near 5e-9 are the nine
significant digits of the reference files. Published mode is checked against Andrews (2018, Table 8) and the worked
examples of Cruz et al. (2005); see `paper/revision/README.md`.

## AI assistance

Parts of the code, tests and documentation were developed with the assistance of an AI model (Claude, Anthropic).
The authors reviewed the code, verified it against the engine outputs above, and are responsible for it.

## Citation and license

Cite all versions: https://doi.org/10.5281/zenodo.23387345 (the DOI of each version is on its Zenodo record; metadata in `CITATION.cff`). BSD 3-Clause, see `LICENSE.txt`.
