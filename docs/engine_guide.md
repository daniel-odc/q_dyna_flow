# Engine guide

The engine can be used without the QGIS interface: from the command line, a script, a notebook or
the QGIS Python console. Use the Python shipped with QGIS, and make sure the QGIS plugins folder
(`...\QGIS3\profiles\default\python\plugins`) is on the Python path (it is automatically inside QGIS).

## Command line

```bash
python -m q_dyna_flow.engine <scenario folder> [<scenario folder> ...] [options]
```

| Option | Effect |
|---|---|
| `--search <folder>` | extra folder where inputs are searched by name (repeatable), e.g. the project `_shapes` folder |
| `--output <folder>` | output folder (default: `<scenario>/outputs`) |
| `--corrected` | corrected algorithms instead of reproducing SENSE (see [legacy_differences.md](legacy_differences.md)) |
| `--route-choice-only` | stop after the route choice |
| `--geopackage` | also write `results.gpkg` |
| `--no-dynamic-file` | skip `network_final_dynamic.csv` (can reach hundreds of MB) |
| `-v` | detailed log |

A scenario folder is a SENSE scenario: `<folder>/inputs/ARG_SP.arg` and `ARG_MESO.arg`. The paths
stored in the ARG files may point to old locations: files are also searched by name in the scenario
folder and in the `--search` folders. When a network or OD-node csv sits next to a shapefile of
the same name, the shapefile is used (as the SENSE plugin re-exported it before each run).

## Python: a legacy scenario

```python
from q_dyna_flow.engine import Scenario

scenario = Scenario.from_legacy_folder("project/sense_scenarios/sc_01",
                                       search_dirs=["project/_shapes"])
route_choice = scenario.run_route_choice()            # writes networkAfterSP, pathsListFile, routes
dynamic = scenario.run_dynamic(route_choice)          # writes peak, dynamic and summary files

dynamic.result.clearance_time        # seconds
dynamic.analysis.peak_time           # seconds
dynamic.result.population            # array (time steps + 1, cells)
dynamic.analysis.max_density         # array (cells,)
scenario.write_geopackage(route_choice, dynamic)
```

Settings can be changed before running:

```python
scenario.dynamic_settings = scenario.dynamic_settings.with_changes(time_step=5, simulation_time=7200)
scenario.output_names["dynamic"] = ""        # do not write the large dynamic csv
```

## Python: building a scenario in memory

Every object can be created without the legacy files, e.g. from GIS layers read with geopandas:

```python
import geopandas as gpd
from q_dyna_flow.engine import (Network, ODNodes, ODMatrix, DemandProfiles, SpeedDensityCurves,
                                RouteChoice, RouteChoiceSettings, CellNetwork, DynamicAssignment,
                                DynamicSettings, AssignmentMethod, PeakAnalysis)

network = Network.from_geodataframe(gpd.read_file("network.gpkg"))       # default SENSE field names
od_nodes = ODNodes.from_geodataframe(gpd.read_file("od_nodes.gpkg"))
matrix = ODMatrix(demand, profile_ids)                   # arrays (n_od, n_od) in OD-node order
profiles = DemandProfiles(times_minutes=[0, 15, 30], shares=[[0.5, 0.5, 0.0]])

route = RouteChoice(network, od_nodes, matrix, SpeedDensityCurves.constant(),
                    RouteChoiceSettings(split_coefficients=(0.6, 0.4))).run()

settings = DynamicSettings(simulation_time=3600, time_step=2)
net, paths = route.for_dynamic(settings.legacy)
cells = CellNetwork(net, paths, settings.time_step)
split = profiles.split(settings.time_step, settings.n_time_steps)
result = DynamicAssignment(cells, split, settings,
                           last_entry_time=profiles.last_entry_time([0])).run()
analysis = PeakAnalysis.compute(result, net.static_population, settings.los_density_steps)
```

Field names can be adapted with a `FieldMap`, e.g. `FieldMap(width="NB_LANES")` for a road
network.

## Settings

`RouteChoiceSettings`

| Parameter | Default | Meaning |
|---|---|---|
| `split_coefficients` | `(1.0,)` | shares of the demand assigned at each multi-path iteration |
| `boundary_type` | `1` | TYPE of boundary sections (OD connectors) |
| `node_tolerance` | `0.005` | distance (m) under which section ends are one node |
| `legacy` | `True` | reproduce SENSE exactly |

`DynamicSettings`

| Parameter | Default | Meaning |
|---|---|---|
| `simulation_time` | 3600 | maximum simulated time (s) |
| `time_step` | 1 | time resolution (s); cells are `free speed × time_step` long |
| `method` | `CONSTANT_SPEED` | or `SPEED_FUNCTION_OF_DENSITY` (flow/density curves) |
| `los_density_steps` | Fruin | upper densities of LoS A–F (ppl/m²) |
| `export_time_step` | 0 (= time step) | time step of the dynamic csv (s) |
| `clear_time_category` | 1 | clearance time classes of the peak file (s) |
| `smooth_profiles` | `False` | linear smoothing of the profiles |
| `offset_walk_time` | `False` | delay each path by its walk time (profiles = arrivals) |
| `legacy` | `True` | reproduce SENSE exactly |

## Errors

All errors derive from `QDynaFlowError`: `InputDataError` (missing field, bad value, missing file),
`NoRouteError` (with the unreachable OD pairs), `UTurnError` (manual path going back on itself),
`SimulationError` and `SimulationTimeTooShortError` (the partial result is in `error.result`).
Warnings (e.g. OD node connected to a non-boundary section) are logged with the standard `logging`
module (logger `q_dyna_flow`) and listed in `RouteChoiceResult.warnings` / `DynamicOutcome.warnings`.
