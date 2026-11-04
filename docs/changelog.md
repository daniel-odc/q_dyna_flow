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
- Scenario tab: name, type (read only once created) and the *New scenario* frame: empty or copied scenario,
  network and OD-node layers taken from the project, copied, imported from a file (fields matched to the
  standard fields or given a default value of their type, `config.FIELD_TYPES`; reprojected) or created from
  the templates. Standard field names: those of the templates
  (`od_id` for the OD nodes); SENSE names only in `engine/sense.py`. Tab files renumbered.
- Scenario tab: *Update* of the name and of the network / OD-node layers (project layer or import); checks
  of the layers (`engine/checks.py`) in a foldable box under each layer. Scenarios read their layers in the
  layers folder of their project (runs of scenarios not built yet). OD nodes closer than the tolerance named.
  Duplicated OD ids reported apart from close nodes, and dropped with *Drop duplicates* once confirmed.
  Import: *Keep field* column (standard fields left out of the layer). Update buttons with an icon.
- Network tab rebuilt: zoom to the network of the scenario, properties of the selected links, defaults of
  the missing values by link type (`Scenario.link_defaults`, saved in `scenario.json`); changes written to
  the layer at once. Field labels `config.FIELD_ALIASES` (short and full labels), link types
  `config.LINK_TYPES`, translated. *Settings > Simulation settings* (node tolerance).
  Show network attributes: base styles `styles/network_<field>.qml` (`zDeclarations.attribute_styles`),
  applied by `qgis_layers.apply_attribute_style` (classes from the layer values) or the raw style; labels
  with value and unit below the scale `max_zoom_labels` (user setting, *Settings > Symbology settings*).
  Confirmation of the properties lists the values written. Count of the links with missing mandatory values.
  Empty cells instead of "none" in the value tables (`ui_utils.SpinBox`, `DoubleSpinBox`).
  Network labels on the right-hand side of the links in their drawing direction (all network styles);
  `static_per_direction.qml`: two labels, d1 on the right, d2 on the left. Attribute labels not shown on
  connectors (except the width); type labels "1 (Flat ground)".
- Connector sections: type 0 (`config.CONNECTOR_TYPE`, was the boundary type 1 of SENSE, converted when
  SENSE data is read or imported, with the curves of type 1); the type is an integer of 0 or more, required on
  every section. "Boundary" renamed "connector" (cells result column `connector`). Network style rules on the
  standard fields.
- OD pairs without route, and demand from an OD node to itself: warning and the other pairs assigned
  (error only when no pair has a route); summary indicators of the demand not assigned. Status messages
  selectable.
- Scenarios sorted by name (natural order); wait boxes during the operations taking time; progress box with
  *Cancel* during runs.
- *Settings > Plugin settings*: light / dark mode and language of the plugin, saved in
  `<QGIS profile>/q_dyna_flow/user_settings.json` (with the last folder of the file dialogs).
