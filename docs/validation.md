# Validation

The Python engine was validated against the original SENSE C++ executables (rebuilt on 2026-09-23
from the last sources), on two sets of scenarios:

* the **17 SENSE validation scenarios** (MS 01–13, NIST 02/09/16/17, SFP 01) of the SENSE
  documentation, appendix A, each designed to test one feature against an analytical calculation;
* **20 scenarios of real projects** (Centaure, Eiffel Tower, Pietons TDB, THFC, Wembley,
  Olympic Park, Japan Rugby World Cup, Disney...).

## Method

1. `tools/legacy_reference.py` runs `sense_static.exe` and `sense_dyna.exe` on a copy of each
   scenario (network and OD-node shapefiles exported to the legacy csv format as the SENSE plugin
   did before each run).
2. Q Dyna Flow runs the same scenario in legacy mode.
3. `tests/support/compare.py` compares every output file: paths, network after route choice,
   routes, peak indicators per cell, full dynamic time series per cell, summary. Text must be
   identical; numbers must be equal to the printed precision (one unit of the last digit).
4. Values depending on ties between time steps (time of maximum population, values at the peak time)
   are checked with a tie-aware test: the reference time must also be a maximum of our series (see
   [legacy_differences.md](legacy_differences.md#not-reproduced)).

## Results

All 37 scenarios are identical. MS 04 stops in both engines with *simulation time too short*.
For THFC 03 only the route choice was compared: its `ARG_MESO.arg` comes from an older SENSE version
that the C++ dynamic module cannot read (Q Dyna Flow reads it).

Five other project scenarios could not be run by the original engine and were not used as references:
canary wharf and THFC TA (OD pairs without route), THFC full stadium (U-turns in manual paths),
THFC 02 and 06 (ARG files of an older SENSE version).

The validation scenarios and their reference outputs are part of the test suite
(`tests/data/validation`); the project scenarios are too large for the repository and are checked
with the same tools on demand.

## Performance

Route choice + dynamic assignment + all output files, same machine:

| Scenario | Sections | Paths | Cells | Steps | SENSE (C++) | Q Dyna Flow | Speed-up |
|---|---|---|---|---|---|---|---|
| SFP 01 | 120 | 16 | 1015 | 1532 | 78.6 s | 9.2 s | ×8.6 |
| Centaure sc 00 | 22 | 4 | 81 | 650 | 3.7 s | 0.6 s | ×6.2 |
| Eiffel Tower sc 02 | 493 | 713 | 1197 | 298 | 30.4 s | 2.7 s | ×11.1 |
| Wembley | 134 | 240 | 770 | 286 | 18.6 s | 2.0 s | ×9.2 |
| Japan Rugby WC | 76 | 32 | 511 | 431 | 8.2 s | 1.1 s | ×7.7 |
| THFC 04 | 297 | 1514 | 384 | 269 | 21.7 s | 2.1 s | ×10.2 |
| Disney | 132 | 16 | 336 | 1154 | 12.9 s | 1.8 s | ×7.2 |

The dynamic time loop is vectorised over all (cell, path) pairs with numpy; most of the remaining
time is spent writing `network_final_dynamic.csv`.

## Corrected mode

In corrected mode (`legacy=False`), every scenario runs and gives the same clearance times; the only
visible change on these projects is the route choice on the Eiffel Tower networks, where the exact
Dijkstra chooses a different route for 48 of 713 paths (legacy selection rule, see
[legacy_differences.md](legacy_differences.md)).

## Re-running the validation

```bash
# with the Python of QGIS, from the plugins folder
python -m unittest discover -s q_dyna_flow/tests -t .

# reference outputs of another scenario with the original executables
python q_dyna_flow/tools/legacy_reference.py <scenario> <work folder> --exe-dir <folder with sense_*.exe> --shapes <project _shapes>
python -m q_dyna_flow.engine <work folder> --output <python outputs>
python -m q_dyna_flow.tests.support.compare <work folder>/outputs <python outputs>
```
