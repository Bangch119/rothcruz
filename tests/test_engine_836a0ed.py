"""Further cases against the BehavePlus engine (firelab/behave, commit 836a0ed, which adds the option to enable the
wind speed limit). Drivers and outputs are in tests/reference/*_836a0ed.*; the engine output for the original surface
grid is byte-identical at d4acc8a and 836a0ed.

Errors are checked with a combined tolerance |a - b| <= rtol |b| + atol, so that values whose reference is zero
(no spread above the moisture of extinction) are compared in absolute terms instead of a meaningless relative error."""
import os
import numpy as np
import pandas as pd
from rothcruz import BEHAVE_COMPAT, fuel_model, rothermel, scott_reinhardt

REF = os.path.join(os.path.dirname(__file__), "reference")


def _check(a, b, rtol, atol):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return bool(np.all(np.abs(a - b) <= rtol * np.abs(b) + atol))


def _surface(path, options):
    ref = pd.read_csv(os.path.join(REF, path))
    out = []
    for fm, g in ref.groupby("fm"):
        r = rothermel(fuel_model(fm, options), g.m1 / 100, g.m10 / 100, g.m100 / 100, g.mlh / 100, g.mlw / 100,
                      g.wind_mph * 88.0, g.slope_pct / 100, options=options)
        out.append((g, r))
    return ref, out


def test_wind_limit_enabled_matches_engine():
    """Published wind limit (effective wind speed capped at 0.9 I_R, Rothermel 1972) against the engine with the limit on."""
    opt = BEHAVE_COMPAT.replace(wind_limit="effective")
    ref, out = _surface("behave_windlimit_reference_836a0ed.csv", opt)
    assert len(ref) == 9540 and ref.limit_exceeded.sum() > 2000
    for g, r in out:
        assert _check(r["ros"], g.ros_ftmin, 1e-6, 1e-9)
        assert _check(r["ib"], g.ib_btufts, 1e-6, 1e-9)
        assert np.array_equal(np.asarray(r["wind_limited"], bool), g.limit_exceeded.astype(bool).values)


def test_surface_boundary_cases_match_engine():
    """Moisture at extinction, herbaceous curing limits, extreme wind and slope, very dry calm conditions."""
    ref, out = _surface("behave_surface_boundary_reference_836a0ed.csv", BEHAVE_COMPAT)
    assert set(ref.group) == {"dead_extinction", "herb_curing_limit", "extreme_wind_slope", "very_dry_calm"}
    assert (ref.ros_ftmin == 0).sum() > 150                          # cases with no spread are included
    for g, r in out:
        for k, c in [("ros", "ros_ftmin"), ("ib", "ib_btufts"), ("ir", "ir_btuft2min"), ("flame", "fl_ft")]:
            assert _check(r[k], g[c], 1e-6, 1e-9), (int(g.fm.iloc[0]), k)


def test_crown_transitions_match_engine():
    """Fine canopy base height sweep: many cases lie close to the initiation and active crowning thresholds."""
    ref = pd.read_csv(os.path.join(REF, "behave_crown_transition_reference_836a0ed.csv"))
    assert len(ref) == 11700 and ref.fire_type.nunique() == 4
    for fm, g in ref.groupby("fm"):
        r = scott_reinhardt(fm, g.m1, g.m10, g.m100, g.mlh, g.mlw, g.fmc, g.wind20_kmh, g.slope_pct, g.cbh_m, g.cbd,
                            g.cc_pct, g.ch_m, None, options=BEHAVE_COMPAT)
        assert np.array_equal(r["fire_type"], g.fire_type.values), fm
        assert _check(r["cfb"], g.cfb, 0, 1e-6)
        assert _check(r["final_ros"], g.final_ros_mmin, 1e-6, 1e-9)
        assert _check(r["o_active_kmh"], g.o_active_kmh, 1e-6, 1e-9)
