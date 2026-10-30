# Changelog

## Unreleased

- Python engine (`engine/`): route choice with multi-path split and manual paths, cell transmission
  model with flow/density curves and stop and go, indicators.
- Reading of SENSE scenario folders; results as GeoPackage (with a time layer for the temporal
  controller); command line `python -m q_dyna_flow.engine`.
- Project folders: `project.json`, one folder per scenario (`scenario.json` and csv tables), results
  (`results/<scenario>.gpkg` and `.json` summary).
- QGIS interface: dock widget with the scenario list and one tab per step (project, network, demand,
  behaviour, routes, stop and go, run, results); runs in the background; results styled with the levels
  of service, animated with the temporal controller, time series of the selected cells.
- Static assignment only runs; static assignment layers (total and per direction, styles of SENSE).
- Tests on in-memory networks and on the SENSE validation scenarios.
- The version reproducing SENSE outputs exactly is on the `legacy_checks` branch.
- Project layout: `project.json` (every `Project` attribute: name, type, client, description), GIS layers
  in `layers/` (referred to by file name in `scenario.json`), results in the scenario folder
  (`scenarios/<scenario>/results/<scenario>_<kind>.parquet`, GeoParquet; `_dynamic` without geometry).
- Project types (`config.PROJECT_TYPES`) and CRS, chosen in the *New project* frame of the Project tab
  (opened from the *Project* menu; default CRS from the QGIS project or the regional settings); layers
  checked against the project CRS. The Project tab only edits the project information.
- Scenario list never wider than its longest name; the tabs cannot be collapsed.
- Scenario names checked (not `results`, no `< > : " / \ | ? *`); SENSE layers imported to `layers/`.
