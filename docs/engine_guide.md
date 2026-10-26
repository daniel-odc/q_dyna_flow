# Engine guide

The engine (`q_dyna_flow/engine`) never imports QGIS: it runs in QGIS, scripts or notebooks, with the
Python of QGIS and the QGIS plugins folder on the Python path (automatic inside QGIS).

## Classes

```
Project                    folder + scenarios, batch runs, results/<scenario>.gpkg
└── Scenario               name, network, demand, curves, manual paths, stop and go, Settings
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
`config.FIELDS`. Always refer to columns through these variables (`sections[cfg.f_width]`).

## Command line

```bash
python -m q_dyna_flow.engine <SENSE project folder or scenario folder>... [--no-dynamic-layer]
```

Every scenario (`<project>/<any folder>/<scenario>/inputs/ARG_SP.arg`) is run and its results are
written to `<project>/results/<scenario>.gpkg`. Files referenced in the ARG files are searched by name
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

A scenario built from GIS layers:

```python
import geopandas as gpd
import pandas as pd
from q_dyna_flow.engine import Demand, Network, Scenario, Settings

od_nodes = Demand.od_nodes_from_layer(gpd.read_file('od_nodes.gpkg'))  # field OD_ID
network = Network.from_layer(gpd.read_file('network.gpkg'), od_nodes)  # fields of config.FIELDS
demand = Demand(od_nodes,
                matrix=pd.DataFrame([[0, 500], [300, 0]], index=[1, 2], columns=[1, 2]),  # origin x destination ids
                profiles=pd.DataFrame([[0.5, 0.5, 0.0]], columns=[0, 15, 30]))  # one row per profile
scenario = Scenario('base', network, demand, settings=Settings(time_step=2, simulation_time=7200))
results = scenario.run()
results.to_geopackage('base.gpkg')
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

| Column                 | Field                |                                              |
|------------------------|----------------------|----------------------------------------------|
| `f_type`               | TYPE                 | 1 = boundary (OD connector)                  |
| `f_width`              | WIDTH                | m                                            |
| `f_max_density`        | DENS_LIMIT           | ppl/m²                                       |
| `f_fr_1w`, `f_fr_2w`   | FR_LIM_1W, FR_LIM_2W | ppl/m/min (2W defaults to 1W)                |
| `f_speed`              | FREE_SPEED           | m/s                                          |
| `f_area`               | AREA                 | optional, m²                                 |
| `f_pop_init`           | POP_INIT             | optional, people at time 0                   |
| `f_one_way`            | ONE_WAY              | optional, non-empty = drawing direction only |
| `f_status`             | STATUS               | optional, non-empty = section ignored        |
| `f_name`               | NAME                 | optional, used by stop and go                |
| `f_z_start`, `f_z_end` | ZBEG, ZEND           | optional, m                                  |

Other field names can be given with `Network.from_layer(layer, od_nodes, fields={cfg.f_width: 'NB_LANES'})`.

## Results

| `Results`                 | Content                                                                                                          |
|---------------------------|------------------------------------------------------------------------------------------------------------------|
| `routes.paths`            | DataFrame of paths: OD, demand, share, profile, nodes, sections, directions, length, travel time                 |
| `routes.network.sections` | sections with nodes and static assignment (`f_static`, `f_static_d1`, `f_static_d2`)                             |
| `cells.cells`             | GeoDataFrame of cells                                                                                            |
| `dynamic`                 | `DynamicResult`: arrays (steps, cells, direction) `population`, `flow`, `speed`; `queue`, `density`, `flow_rate` |
| `summary`                 | network indicators                                                                                               |
| `cells_layer()`           | cells with their indicators (`f_clearance_time`, `f_pop_max`, `f_density_max`, time at each level of service...) |
| `to_geopackage(path)`     | layers `sections`, `routes`, `cells`, `dynamic`                                                                  |

The `dynamic` layer can be animated with the QGIS temporal controller (layer properties → Temporal →
single field `time`).

Errors derive from `QDynaFlowError`: `InputDataError`, `NoRouteError` (with the OD pairs),
`SimulationTimeTooShortError` (with the partial result in `error.result`).
