# Developer guide

## Layout

```
engine/
  config.py       column names (f_*), input field names, constants, Settings
  errors.py       exceptions
  network.py      Network: sections, nodes, shortest paths
  demand.py       Demand: OD nodes, matrix, profiles
  curves.py       SpeedCurves, FlowDensityCurves
  routes.py       Routes: route choice, manual paths, static assignment
  cells.py        CellNetwork: cells and (cell, path) entries
  simulation.py   Simulation (cell transmission model) and DynamicResult (indicators)
  scenario.py     Scenario and Results
  project.py      Project: scenarios of a study, batch runs
  sense.py        reading of SENSE scenario folders
tests/            unit tests and SENSE validation scenarios
```

The repository is the plugin folder (`...\QGIS3\profiles\default\python\plugins\q_dyna_flow`), so
QGIS loads the working copy (use the *Plugin Reloader* plugin after a change).

## Tests

```bat
run_tests.bat
```

or `python -m unittest discover -s q_dyna_flow/tests -t .` from the plugins folder, with the Python of
QGIS. `tests/test_engine.py` checks the model on small in-memory networks; `tests/test_validation.py`
runs the SENSE validation scenarios (`tests/data/validation`) and checks their clearance times.

## Conventions

* The engine never imports QGIS; plugin code (interface, layers, tasks) lives outside `engine/`.
* Prefer pandas / geopandas / shapely / scipy operations to hand-written loops; the time loop of the
  simulation is vectorised with numpy.
* Column names only through the `config.f_*` variables (``cfg.f_width``), never as literal strings.
* Use the libraries shipped with QGIS (numpy 1.26 in QGIS 3.40: no numpy 2-only API).
* Columns are accessed with brackets: `length`, `area` or `type` are also geometry properties of GeoDataFrames.
