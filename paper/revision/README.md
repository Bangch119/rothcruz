# Analyses added in response to the reviews (SoftwareX, revision 1)

Run from the repository root with the package importable (`pip install -e .` or `PYTHONPATH=src`):

| script | output | question |
|---|---|---|
| `python paper/revision/effect_sizes.py tests/reference` | `divergence_effect_sizes.csv` | how much each documented divergence (D1-D10) changes spread rate, intensity and fire type |
| `python paper/revision/sensitivity.py examples/uiseong_2025_interval.py` | `uiseong_sensitivity.csv` | sensitivity of the worked example to wind, fuel moisture, canopy, slope and gap filling |
| `python paper/revision/performance.py` | `performance.csv` | run time for scalar and array inputs (machine-dependent) |

`pyflam_cross_check.csv`: maximum relative difference in surface spread rate per fuel model between pyflam (commit f3fd8f0),
the engine and rothcruz in published mode, over the 7,632 surface cases. `fig2_peaks_absolute.csv`: absolute fireline
intensities at the peaks of Fig. 2.

`andrews2018_table8.py <text of RMRS-GTR-371>` → `andrews2018_table8_check.csv`: published mode against the
characteristic SAV, bulk density and relative packing ratio printed for the 53 standard fuel models in Andrews (2018,
Table 8a-8e). Published mode reproduces 52 of 53 to the printed precision; the exception is fuel model 7, for which
Andrews (2018) lists a live woody SAV of 1,500 ft-1 (as the engine) and Albini (1976) 1,550 ft-1 (divergence D9).
The report text is not redistributed; download RMRS-GTR-371 and convert it to text (e.g. pdftotext) to rerun.
