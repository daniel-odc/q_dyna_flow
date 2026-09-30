# Developer guide

## Layout

```
engine/
  settings.py     Settings and exceptions
  network.py      sections (standard columns) and nodes
  demand.py       demand profiles per time step
  curves.py       speed/density and flow/density curves
  routing.py      shortest paths, route choice, manual paths
  cells.py        cells and (cell, path) entries
  simulation.py   cell transmission model
  analysis.py     indicators
  scenario.py     Scenario (inputs) and Results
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
* Use the libraries shipped with QGIS (numpy 1.26 in QGIS 3.40: no numpy 2-only API).
* DataFrame columns named `length`, `area` or `type` are accessed with brackets (they are also
  geometry properties of GeoDataFrames).
