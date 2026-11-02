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

The type of a scenario (`pedestrians`, `cars`; `abstracts` as pedestrians for now) sets the fields read from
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

Messages are in English unless a translator is set with `engine.translation.set_translator(function)`
(the plugin sets Qt's): see the [developer guide](dev_guide.md#translations).

## Command line

```bash
python -m q_dyna_flow.engine <SENSE project folder or scenario folder>... [--no-dynamic-layer]
```

Every scenario (`<project>/<any folder>/<scenario>/inputs/ARG_SP.arg`) is run and its results are
written to `<project>/scenarios/<scenario>/results/`. Files referenced in the ARG files are searched by name
in the project folder when their stored path is outdated; a layer is read from its shapefile when
there is one.

## Python

```python
from q_dyna_flow.engine import Project

project = Project.from_sense_folder('path/to/project')
outcomes = project.run()  # {scenario name: Results, or the error raised}
results = outcomes['sc_01']
results.summary  # clearance time, peak time, queues, levels of service
```

A project folder (layout in the [user guide](user_guide.md#project-folder)):

```python
project = Project.create('path/to/folder', 'Stadium egress', 'EPSG:2154')  # name, CRS
project.import_layer('network.shp')  # copied to layers/network.gpkg (project CRS if it has none)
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

od_nodes = Demand.od_nodes_from_layer(gpd.read_file('od_nodes.gpkg'))  # field OD_ID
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
| `speed_curves`       | `SpeedCurves(DataFrame)`: index density, one column per section type                                        |
| `flow_density`       | `FlowDensityCurves({type: DataFrame})`: index density, columns share of the direction (0–1)                 |
| `manual_paths`       | DataFrame `f_origin, f_destination, f_share, f_profile, f_via` (list of (x, y) points)                      |
| `stop_and_go`        | DataFrame `f_name, f_start, f_end, f_stop, f_go` (seconds), applied to sections by name                     |
| `settings`           | `config.Settings`                                                                                           |

### Network fields (`config.FIELDS`)

| Column                 | Field                | Pedestrians                                  | Cars                      |
|------------------------|----------------------|----------------------------------------------|---------------------------|
| `f_type`               | TYPE                 | 1 = boundary (OD connector)                  | same                      |
| `f_width`              | WIDTH                | m                                            | —                         |
| `f_nb_lanes`           | NB_LANES             | —                                            | lanes                     |
| `f_max_density`        | DENS_LIMIT           | ppl/m²                                       | — (vehicle length)        |
| `f_fr_1w`, `f_fr_2w`   | FR_LIM_1W, FR_LIM_2W | ppl/m/min (2W defaults to 1W)                | —                         |
| `f_throughput`         | THROUGHPUT           | —                                            | veh/h/lane                |
| `f_speed`              | FREE_SPEED           | m/s                                          | km/h                      |
| `f_area`               | AREA                 | optional, m²                                 | —                         |
| `f_pop_init`           | POP_INIT             | optional, people at time 0                   | optional, vehicles        |
| `f_one_way`            | ONE_WAY              | optional, non-empty = drawing direction only | — (always one way)        |
| `f_status`             | STATUS               | optional, non-empty = section ignored        | same                      |
| `f_name`               | NAME                 | optional, used by stop and go                | same                      |
| `f_z_start`, `f_z_end` | ZBEG, ZEND           | optional, m                                  | same                      |

Other field names can be given with `Network.from_layer(layer, od_nodes, fields={cfg.f_width: 'LARGEUR'})`; the
type with `scenario_type=cfg.k_cars` (and `vehicle_length`).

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

Errors derive from `QDynaFlowError`: `InputDataError`, `NoRouteError` (with the OD pairs),
`SimulationTimeTooShortError` (with the partial result in `error.result`).
