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
- Project layout: `project.json` (every `Project` attribute: name, CRS, client, description), GIS layers
  in `layers/` (referred to by file name in `scenario.json`), results in the scenario folder
  (`scenarios/<scenario>/results/<scenario>_<kind>.parquet`, GeoParquet; `_dynamic` without geometry).
- Project CRS, chosen in the *New project* frame of the Project tab
  (opened from the *Project* menu; default CRS from the QGIS project or the regional settings); layers
  checked against the project CRS. The Project tab only edits the project information.
- Scenario list never wider than its longest name; the tabs cannot be collapsed.
- Scenario names checked (not `results`, no `< > : " / \ | ? *`); SENSE layers imported to `layers/`.
- Scenario types (`config.SCENARIO_TYPES`: pedestrians, cars, abstracts) saved in `scenario.json`
  (pedestrians by default); the project has no type any more.
- Translatable interface and engine messages (`tr()`, Qt Linguist files in `i18n/`, compiled by
  `i18n/update_translations.bat`), in the language of QGIS: English and French.
- Scenario types with their fields and units (`config.UNITS`, `engine/units.py`): the engine computes in
  internal units, the same model for pedestrians and cars (`nb_lanes`, `throughput` in veh/h/lane, speed in
  km/h, one way, max density from the vehicle length of the scenario settings); results in the units of the
  type. Cars are not validated yet. `capa` removed.
- *Settings > Plugin settings*: light / dark mode and language of the plugin, saved in
  `<QGIS profile>/q_dyna_flow/user_settings.json` (with the last folder of the file dialogs).
