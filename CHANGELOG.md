# Changelog

## 0.3.0
- Fuel loads of the 53 standard fuel models are stored at full precision (from the engine's own conversion of the
  published tables). The largest difference from the engine fell from 2.6e-6 to 1.8e-7 (Scott and Reinhardt) and to
  the precision of the reference files (about 5e-9) for surface and crown fire spread rates.
- New wind-limit option `wind_limit="effective_andrews2013"`: the corrected limit U = 96.8 I_R^(1/3) of Andrews et al.
  (2013). The limits of Rothermel (1972) are now tested against the engine, which can enable the limit since commit
  836a0ed (firelab/behave pull request 79).
- `required_crown_fraction` returns NaN when the crown fire rate does not exceed the surface fire rate; new
  `classify_crown_fraction` labels f < 0, 0-1 and > 1. The moisture damping coefficient is 0 at or above the moisture
  of extinction (no negative values).
- Verification: 68,787 engine cases (was 46,593). New targeted sets against commit 836a0ed: 954 surface boundary cases
  (moisture of extinction, curing limits, winds to 80 mi/h, slopes to 150 %), 11,700 crown fire cases at the initiation
  and active-crowning thresholds and 9,540 cases with the wind limit enabled. One tolerance for all outputs:
  |a - b| <= 1e-6 |b| + 1e-9.
- Supported versions: Python >= 3.9 and NumPy >= 1.21 (tested 3.9-3.13; NumPy 1.21.6 to 2.x); CI includes an
  oldest-dependencies job.
- `examples/snippet.py` prints the values of the code example in the paper; `paper/revision/` holds the analyses added
  in revision (effect of each divergence, sensitivity of the worked example, run time, Andrews 2018 Table 8 check,
  pyflam cross-check).

## 0.2.0
- New option `crown_slope` (D10). Rothermel (1991, Table 1a) and Scott & Reinhardt (2001, Eq. 8, 19, 20) include the slope
  factor of fuel model 10 in the crown fire spread rate and in O'active; the BehavePlus engine uses zero slope.
  `PUBLISHED` now includes the slope (`crown_slope=True`); `BEHAVE_COMPAT` keeps zero slope. Results on sloped ground change
  in published mode. Rothermel (1991, p. 25) recommends zero slope for the average rate of a run across uneven terrain;
  use `PUBLISHED.replace(crown_slope=False)` for that, as the worked example does.
- O'active is 0 (instead of undefined) when the slope alone makes the crown fire rate reach R'active.

## 0.1.0
- First release: surface fire, crown fire (Van Wagner, Rothermel 1991, Cruz et al. 2005, Scott & Reinhardt 2001),
  PUBLISHED and BEHAVE_COMPAT modes (D1-D9), dead fuel moisture, diagnostics, verification against the engine.
