# Engine guide

The engine (`q_dyna_flow/engine`) never imports QGIS: it runs in QGIS, scripts or notebooks, with the
Python of QGIS and the QGIS plugins folder on the Python path (automatic inside QGIS).

## Command line

```bash
python -m q_dyna_flow.engine <SENSE scenario folder>... [--search <folder>] [--output results.gpkg] [--no-dynamic-layer]
```

A SENSE scenario folder holds `inputs/ARG_SP.arg` and `inputs/ARG_MESO.arg`. Files referenced in
the ARG files are also searched by name in the scenario folder and the `--search` folders; a layer
is read from its shapefile when there is one. The GeoPackage defaults to `<folder>/outputs/results.gpkg`.

## Python

```python
import geopandas as gpd
import pandas as pd
from q_dyna_flow.engine import Scenario, Settings, read_sections, read_od_nodes

scenario = Scenario(
    sections=read_sections(gpd.read_file("network.gpkg")),       # SENSE field names, see below
    od_nodes=read_od_nodes(gpd.read_file("od_nodes.gpkg")),      # field OD_ID
    matrix=pd.DataFrame([[0, 500], [300, 0]], index=[1, 2], columns=[1, 2]),   # origin ids x destination ids
    profiles=pd.DataFrame([[0.5, 0.5, 0.0]], columns=[0, 15, 30]),             # one row per profile, minutes
    settings=Settings(time_step=2, simulation_time=7200))
results = scenario.run()
```

| `Scenario` argument | Content |
|---|---|
| `sections` | `read_sections(layer, fields)` |
| `od_nodes` | `read_od_nodes(layer, id_field)` |
| `matrix` | demand, index = origin ids, columns = destination ids |
| `profiles` | one row per profile (numbered from 0), columns = interval start times (minutes) |
| `profile_ids` | profile of each OD pair (same layout as `matrix`, default 0) |
| `speed_curves` | route choice speed factors: index density, one column per section type |
| `flow_density` | `{type: DataFrame}`: index density, columns share of the direction (0–1) |
| `manual_paths` | DataFrame `origin, destination, share, profile, via` (list of (x, y) points) |
| `stop_and_go` | DataFrame `name, start, end, stop, go` (seconds), applied to sections by NAME |
| `settings` | `Settings` (see `engine/settings.py`) |

### Network fields

`read_sections` uses the SENSE field names (case insensitive), which can be overridden with
`fields={"width": "NB_LANES", ...}`:

| Column | Field | |
|---|---|---|
| `type` | TYPE | 1 = boundary (OD connector) |
| `width` | WIDTH | m |
| `max_density` | DENS_LIMIT | ppl/m² |
| `fr_1w`, `fr_2w` | FR_LIM_1W, FR_LIM_2W | ppl/m/min (2W defaults to 1W) |
| `speed` | FREE_SPEED | m/s |
| `area` | AREA | optional, m² |
| `pop_init` | POP_INIT | optional, people at time 0 |
| `one_way` | ONE_WAY | optional, non-empty = drawing direction only |
| `status` | STATUS | optional, non-empty = section ignored |
| `name` | NAME | optional, used by stop and go |
| `z_start`, `z_end` | ZBEG, ZEND | optional, m |

## Results

`scenario.run()` returns `Results`:

| Attribute | Content |
|---|---|
| `sections` | sections with `node_from`, `node_to`, `static`, `static_d1`, `static_d2` |
| `paths` | DataFrame of paths: OD, demand, share, profile, nodes, sections, directions, length, travel time |
| `cells` | GeoDataFrame of cells with their indicators (`clearance_time`, `pop_max`, `density_max`, `time_los_A`...) |
| `dynamic` | `DynamicResult`: arrays (steps, cells, direction) of `population`, `flow`, `speed`, and `queue`, `density`, `flow_rate` |
| `summary` | network indicators |
| `routes()` | GeoDataFrame, one line per path |
| `dynamic_layer()` | cells at each time step with a `time` field |
| `to_geopackage(path)` | layers `sections`, `routes`, `cells`, `dynamic` |

The `dynamic` layer can be animated with the QGIS temporal controller (layer properties → Temporal →
single field `time`).

Errors derive from `QDynaFlowError`: `InputDataError`, `NoRouteError` (with the OD pairs),
`SimulationTimeTooShortError` (with the partial result in `error.result`).
