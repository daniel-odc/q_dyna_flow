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

q_dyna_flow.py          QGIS plugin entry point (toolbar action, dock widget)
q_dyna_flow_dialog.py   dock widget (q_dyna_flow_dialog_base.ui: header, scenario frame, tabs, log, footer)
q_dyna_flow_code.py     UiLogic: project and current scenario, menu, log, refresh of the list and the tabs
scenario_list.py        ScenarioList: add, copy, rename, remove, select scenarios
tab_00_base.py          TabBase: loads ui/<UI_FILE>, gives access to the project and current scenario
tab_01_project.py ... tab_08_results.py   one class (and one ui/*.ui file) per tab
table_editor.py         TableEditor: editable table bound to a DataFrame (grid or records), csv import/export
qgis_layers.py          layer sources, memory layers from GeoDataFrames, styles, temporal settings, point picker
tasks.py                RunTask: runs of scenarios in the QGIS task manager
ui_utils.py             dialogs, table filling, formatting
zDeclarations.py        interface constants (icons, footer, file filters, colours, labels)
ui/                     Qt Designer files of the tabs and widgets
styles/                 .qml styles (network, OD nodes, static assignment), converted from the SENSE ones
```

## Interface

`UiLogic` holds the `Project`, the name of the current scenario and the routes / results computed in the
session. The scenario list and every tab get it as `_parent`:

* a tab edits `self.scenario` then calls `self.save()` (the scenario is written to the project folder
  at once: there is no "save" button);
* `UiLogic.update_project(names, current, refresh)` saves and refreshes, `update_all_tabs(exclude)`
  refreshes the other tabs after a change affecting them (e.g. a new network);
* every tab implements `refresh_ui()` (and `_reset_ui()` when there is no scenario).

Runs happen in a `QgsTask` (`tasks.py`): the engine must not touch Qt objects, it logs with `logging`,
sent to the QGIS message log (tab *Q Dyna Flow*) and to the log panel of the dock widget.

The repository is the plugin folder (`...\QGIS3\profiles\default\python\plugins\q_dyna_flow`), so
QGIS loads the working copy (use the *Plugin Reloader* plugin after a change).

## Tests

```bat
run_tests.bat
```

or `python -m unittest discover -s q_dyna_flow/tests -t .` from the plugins folder, with the Python of
QGIS and its GDAL environment (`bin\python-qgis-ltr.bat` of the QGIS installation). `tests/test_engine.py` checks the model on small in-memory networks; `tests/test_validation.py`
runs the SENSE validation scenarios (`tests/data/validation`) and checks their clearance times.
The interface has no automated tests: check it in QGIS (or headless with `QT_QPA_PLATFORM=offscreen`
and a `QgsApplication`).

## Conventions

* The engine never imports QGIS; plugin code (interface, layers, tasks) lives outside `engine/`.
* Prefer pandas / geopandas / shapely / scipy operations to hand-written loops; the time loop of the
  simulation is vectorised with numpy.
* Column names only through the `config.f_*` variables (``cfg.f_width``), never as literal strings.
* Use the libraries shipped with QGIS (numpy 1.26 in QGIS 3.40: no numpy 2-only API).
* Never use `pyarrow` (e.g. `DataFrame.to_parquet`): it cannot be imported in QGIS (DLL conflict with
  GDAL). Read and write Parquet files with `pyogrio` (driver `Parquet`).
* Columns are accessed with brackets: `length`, `area` or `type` are also geometry properties of GeoDataFrames.
