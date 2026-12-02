"""
Threshold-free diagnostics for comparing models with an observed spread rate over an interval.

required_crown_fraction  f = (R_obs - mean R_s) / (mean R_c - mean R_s). If the fire spread at the mean surface rate for a
                         fraction 1 - f of the interval and at the mean active crown rate for a fraction f, it would cover the
                         observed distance; f is that fraction. It is a diagnostic conditional on the chosen models and inputs,
                         not a measured time in crown fire, and it differs from the crown fraction burned (CFB) of Scott and
                         Reinhardt, which is a modelled fraction of the canopy involved at one moment.
                         f < 0: the surface rate alone already exceeds the observation. 0 <= f <= 1: a mix of the two rates
                         can match it. f > 1: the selected calculations cannot reach the observation even with continuous
                         crowning; this does not identify the missing mechanism. Undefined (nan) if mean R_c <= mean R_s.
wind_multiplier          the factor z on the wind for which a model's mean spread rate equals the observation,
                         e.g. the surface-only multiplier m_s.
"""
from __future__ import annotations

import math

import numpy as np


def required_crown_fraction(ros_obs, ros_surface, ros_crown):
    """Hourly (or per-record) surface and active crown spread rates are averaged over the interval first."""
    rs = float(np.mean(np.asarray(ros_surface, float)))
    rc = float(np.mean(np.asarray(ros_crown, float)))
    return (float(ros_obs) - rs) / (rc - rs) if rc > rs else math.nan


def classify_crown_fraction(f):
    """Plain-language reading of a value of required_crown_fraction()."""
    if f is None or (isinstance(f, float) and math.isnan(f)):
        return "undefined: the active crown rate is not above the surface rate"
    if f < 0:
        return "surface spread alone exceeds the observation"
    if f <= 1:
        return "a mix of surface and active crown spread can reproduce the observation"
    return "the selected calculations cannot reach the observation, even with continuous active crowning"


def wind_multiplier(ros_obs, mean_ros_at, lo=0.02, hi=1000.0, rtol=1e-10, max_iter=200):
    """Solve mean_ros_at(z) = ros_obs for z in [lo, hi] by bisection in log(z).

    mean_ros_at : function of the multiplier z returning the interval-mean spread rate; it must increase with z.
    Returns nan if there is no solution in the bracket (the model already exceeds the observation at `lo`, or stays
    below it at `hi`). The default bracket 0.02-1000 matches the evaluation in Bang and Bang."""
    g = lambda z: float(mean_ros_at(z)) - float(ros_obs)
    glo, ghi = g(lo), g(hi)
    if glo > 0 or ghi < 0:
        return math.nan
    a, b = math.log(lo), math.log(hi)
    for _ in range(max_iter):
        m = 0.5 * (a + b)
        if g(math.exp(m)) < 0: a = m
        else: b = m
        if b - a < rtol: break
    return math.exp(0.5 * (a + b))
