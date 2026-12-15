# Engine guide

The engine (`q_dyna_flow/engine`) never imports QGIS: it runs in QGIS, scripts or notebooks, with the
Python of QGIS and the QGIS plugins folder on the Python path (automatic inside QGIS).

## Classes

```
Project                    folder, CRS, layers, scenarios, batch runs, result files
└── Scenario               name, type, network, demand, curves, manual paths, stop and go, Settings
    ├── Network            sections (GeoDataFrame) and nodes, shortest paths
    ├── Demand             OD nodes, OD matrix, profiles
    ├── SpeedCurves        route choice speed factors
    ├── FlowDensityCurves  dynamic flow / speed factors
    └── run() → Results
                ├── Routes          paths and static assignment
                ├── CellNetwork     cells and (cell, path) entries
                └── DynamicResult   time series, indicators, summary (from Simulation)
```

Column names are the `f_*` variables of `engine/config.py`; input field names are mapped in
`config.FIELDS`. Always refer to columns through these variables (`sections[cfg.f_size]`).

## Scenario types and units

The type of a scenario (`pedestrians`, `cars`; `abstracts` as pedestrians for now, engine only: the plugin offers `cfg.UI_SCENARIO_TYPES`) sets the fields read from
the network layer (`config.SECTION_FIELDS`, `REQUIRED_FIELDS`) and their units (`config.UNITS`). Only
`engine/units.py` depends on the type:

* `Network.from_layer` reads the fields of the type and converts them once (`units.sections_to_internal`) into
  the engine columns, in internal units: m, s, m/s and a cross-section **size** per section (`f_size`): the
  width (m) for pedestrians, the number of lanes for cars. Densities are then units per m per size unit
  (ppl/m², veh/m/lane) and flow rates units per s per size unit: the cell transmission model is the same for
  people and vehicles;
* cars: `nb_lanes` gives the size, `throughput` (veh/h/lane) the flow rate, the max density is one vehicle per
  `Settings.vehicle_length` per lane (7 m by default, `config.VEHICLE_LENGTH`), every section is one way;
* `Results.tables()` converts the results back to the fields and units of the type (`units.to_type`): the
  result files are in ppl/m², ppl/m/min, m/s, or veh/km/lane, veh/h/lane, km/h;
* curves and levels of service are given in the density unit of the type (`units.to_internal`,
  `from_internal`); the default levels of service of cars are `config.CARS_LOS` (`Settings.for_type`).

A new unit needs its factor to internal units in `config.UNIT_FACTORS`.

The field labels are `config.FIELD_ALIASES` (`short_label` for the tables, `full_label` for the tooltips,
translated when shown); the link types (`type`, `config.CONNECTOR_TYPE` = 0 for the connectors) are
`config.LINK_TYPES` by scenario type. `Scenario.link_defaults` (`{link type: {field: value}}`, saved in
`scenario.json`, initial values `config.DEFAULT_VALUES` of the type) gives the default values of the
section fields by link type.

Messages are in English unless a translator is set with `engine.translation.set_translator(function)`
(the plugin sets Qt's): see the [developer guide](dev_guide.md#translations).

## Command line

```bash
python -m q_dyna_flow.engine <project folder>... [--no-dynamic-layer]
```

Every scenario of the project is run and its results are written to
`<project>/scenarios/<scenario>/results/`.

## Python

```python
from q_dyna_flow.engine import Project

project = Project.load('path/to/project')
outcomes = project.run()  # {scenario name: Results, or the error raised}
results = outcomes['sc_01']
results.summary  # clearance time, peak time, queues, levels of service
```

A project folder (layout in the [user guide](user_guide.md#project-folder)):

```python
project = Project.create('path/to/folder', 'Stadium egress', 'EPSG:2154')  # name, CRS
project.import_layer('network.shp')  # copied to layers/network.gpkg, in the project CRS
project = Project.load('path/to/folder')
project.run_scenario('base')  # results in scenarios/base/results/
```

Every attribute of `Project` is written in `project.json`, except those declared with
`field(metadata=NOT_SAVED)` (`folder`, `scenarios`): a new attribute is saved by default. A `Scenario`
has a `type` (`config.SCENARIO_TYPES`, `pedestrians` by default) saved in `scenario.json`. In
`scenario.json`, the network and OD-node layers are given by their file name in `layers/`; when they are
read (`Scenario.load_sources`), `network.check_crs` checks that they have the project CRS.

A scenario built from GIS layers:

```python
import geopandas as gpd
import pandas as pd
import pyogrio
from q_dyna_flow.engine import Demand, Network, Scenario, Settings

od_nodes = Demand.od_nodes_from_layer(gpd.read_file('od_nodes.gpkg'))  # field od_id
network = Network.from_layer(gpd.read_file('network.gpkg'), od_nodes)  # fields of config.FIELDS
demand = Demand(od_nodes,
                matrix=pd.DataFrame([[0, 500], [300, 0]], index=[1, 2], columns=[1, 2]),  # origin x destination ids
                profiles=pd.DataFrame([[0.5, 0.5, 0.0]], columns=[0, 15, 30]))  # one row per profile
scenario = Scenario('base', network, demand, settings=Settings(time_step=2, simulation_time=7200))
results = scenario.run()
for kind, table in results.tables().items():
    pyogrio.write_dataframe(table, f'base_{kind}.parquet', driver='Parquet')
```

| `Scenario` attribute | Content                                                                                                     |
|----------------------|-------------------------------------------------------------------------------------------------------------|
| `network`            | `Network.from_layer(layer, od_nodes, fields)`                                                               |
| `demand`             | `Demand(od_nodes, matrix, profiles, profile_ids)`; profiles numbered from 0, columns = interval start (min) |

Route choice algorithms are chosen with `Settings.route_algorithm` (`shortest_path`, `multi_paths`,
`equilibrium`), `shortest_by` (`time` or `distance`), `split_coefficients` (multi-paths: the shares of the demand
on the 1st, 2nd... path) and `max_paths`. They are the functions of `engine/route_algorithms.ALGORITHMS`
(`Routes.compute(..., algorithm=, by_distance=, max_paths=)`); the equilibrium one raises
`NotImplementedYetError`. To add one: a function with the same arguments there (arrays of the demand and of the
origin and destination nodes of the OD pairs, returning `route_algorithms.PathArrays`) and its label in
`config.ROUTE_ALGORITHMS`. `Routes.paths` has one row per path; the sections of the paths are in the flat arrays
`route_sections` / `route_directions` (`Routes.section_lists()`, `Routes.legs()`). `Project.run_scenario(..., static_layers=False)` leaves out the static assignment
layers.

`Demand.profile_ids` always has the shape of `Demand.matrix` (new pairs: profile 0).
`Demand.load_from_file(path, layout=None, columns=None)` reads a matrix file with `engine/matrix_files_import.py`
(csv, xls, xlsx, dbf; a new format: a reader `path -> raw grid` in `READERS` and its extension in
`config.MATRIX_IMPORT_FORMATS`): layout `COLUMNS` with `columns={'from': i, 'to': j, 'volume': k}` (numbers of the
columns of the file) or `SQUARE`, guessed when not given (`guess_layout`). `read_grid`, `column_names` and
`grid_to_matrix` (`Demand.load_from_grid`) split the reading for the import dialog.
`emitted`, `attracted`, `total`, `set_total(total, origin=… | destination=…)` (row or column scaled), `add_od` and
`remove_od` work on the matrix; `checks.check_demand(matrix, od_nodes, network, tolerance)` lists the OD ids not in
the OD-node layer or not connected (`checks.unconnected_od_ids`).
| `speed_curves`       | `SpeedCurves(DataFrame)`: index density, one column per section type                                        |
| `flow_density`       | `FlowDensityCurves({type: DataFrame})`: index density, columns share of the direction (0–1)                 |
| `manual_paths`       | DataFrame `f_origin, f_destination, f_share, f_profile, f_via` (list of (x, y) points)                      |
| `stop_and_go`        | DataFrame `f_name, f_start, f_end, f_stop, f_go` (seconds), applied to sections by name                     |
| `settings`           | `config.Settings`                                                                                           |

### Network fields (`config.SECTION_FIELDS`)

Fields are named as the engine columns (case insensitive), as in the templates of `templates/`:

| Field                  | Pedestrians                                  | Cars                      |
|------------------------|----------------------------------------------|---------------------------|
| `type`                 | integer, 0 = connector (OD node - network)   | same                      |
| `width`                | m                                            | —                         |
| `nb_lanes`             | —                                            | lanes                     |
| `max_density`          | ppl/m²                                       | — (vehicle length)        |
| `fr_1w`, `fr_2w`       | ppl/m/min (2W defaults to 1W)                | —                         |
| `throughput`           | —                                            | veh/h/lane                |
| `speed`                | m/s                                          | km/h                      |
| `area`                 | optional, m²                                 | —                         |
| `pop_init`             | optional, people at time 0                   | optional, vehicles        |
| `one_way`              | optional, non-empty = drawing direction only | — (always one way)        |
| `status`               | optional, non-empty = section ignored        | same                      |
| `name`                 | optional, used by stop and go                | same                      |
| `z_start`, `z_end`     | optional, m                                  | same                      |

OD-node layers have the fields `od_id` (ids of the OD matrix) and `name`. Other field names can be given
with `Network.from_layer(layer, od_nodes, fields={cfg.f_width: 'LARGEUR'})`; the type with
`scenario_type=cfg.k_cars` (and `vehicle_length`).

### Checks of the input layers

`engine/checks.py` reports every issue of a layer, as `(level, message)` with level `checks.ERROR` or
`checks.WARNING`, without stopping (`Network.from_layer` stops at the first error):

```python
from q_dyna_flow.engine import checks
checks.check_input_network(gpd.read_file('network.gpkg'), cfg.k_cars, crs='EPSG:2154')
checks.check_input_od_nodes(gpd.read_file('od_nodes.gpkg'), crs='EPSG:2154', tolerance=0.005)
checks.od_id_duplicates(layer)  # (nodes to drop, {od_id: [(x, y), ...]} of the ids at several locations)
project.drop_duplicate_od_nodes('od_nodes.gpkg')  # keeps the first node of each OD id
```

### Project layers

`Project` manages the GeoPackages of `layers/` (one layer per file, in the project CRS):

```python
project.layer_names(cfg.k_network)  # line layers ('network.gpkg', ...); cfg.k_od_nodes: point layers
project.import_layer('roads.shp', 'roads', {cfg.f_throughput: 'CAPA'}, {cfg.f_type: 2, cfg.f_nb_lanes: 1})
# standard fields from fields of the file (one may give several), else default values; others kept, unless in
# drop=[fields of the file]; reprojected
project.copy_layer('roads.gpkg', 'roads v2')
project.layer_from_template(cfg.k_network, cfg.k_cars, 'new roads')  # empty, fields of templates/network_cars.gpkg
```

## Results

| `Results`                 | Content                                                                                                          |
|---------------------------|------------------------------------------------------------------------------------------------------------------|
| `routes.paths`            | DataFrame of paths: OD, demand, share, profile, nodes, sections, directions, length, travel time                 |
| `routes.network.sections` | sections with nodes and static assignment (`f_static`, `f_static_d1`, `f_static_d2`)                             |
| `cells.cells`             | GeoDataFrame of cells                                                                                            |
| `dynamic`                 | `DynamicResult`: arrays (steps, cells, direction) `population`, `flow`, `speed`; `queue`, `density`, `flow_rate` |
| `summary`                 | network indicators                                                                                               |
| `cells_layer()`           | cells with their indicators (`f_clearance_time`, `f_pop_max`, `f_density_max`, time at each level of service...) |
| `tables()`                | `{kind: table}` of the result files, in the units of the type: `sections`, `routes`, `cells`, `dynamic`          |

`Project` writes these tables as Parquet files (GeoParquet with geometry, plain table for `dynamic`: cell
id, time in s and indicators; join it to the cells by `cell`). They are written with GDAL (`pyogrio`,
driver `Parquet`), not with `pyarrow`: in the QGIS builds, `pyarrow` and GDAL load conflicting DLLs, so
`pyarrow` cannot be imported in QGIS. For the same reason `engine/__init__.py` imports `pyogrio` first,
so scripts behave as in QGIS; read the files with `gpd.read_file` or `pyogrio.read_dataframe`.

OD pairs without route, and the demand from an OD node to itself, are not assigned: a warning is logged,
`routes.no_route` and `routes.same_od` give `{(origin, destination): demand}`, and the summary
`no_route_pairs`, `same_od_pairs`, `people_not_assigned`.

Errors derive from `QDynaFlowError`: `InputDataError`, `NoRouteError` (no OD pair has a route, with the pairs),
`SimulationTimeTooShortError` (with the partial result in `error.result`).
