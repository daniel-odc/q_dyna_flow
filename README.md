# Q Dyna Flow

Macroscopic **dynamic assignment of pedestrian (or vehicle) flows** on a GIS network, as a QGIS plugin.

Q Dyna Flow is the Python rewrite of SENSE, a tool developed between 2015 and 2019 (C++ engine +
QGIS plugin). Given a network of sections with capacities, OD nodes, an OD matrix and demand time
profiles, it computes:

1. **Route choice** (static assignment): shortest paths in free-flow travel time, optionally several
   paths per OD pair (multi-path split with speed/density curves) and manual paths;
2. **Dynamic assignment**: a population-based *cell transmission model* giving, at every time step
   and for every cell of the network, population, density, flows, queues and speeds per direction,
   with uni/bi-directional capacities, flow/density curves and stop-and-go sections;
3. **Indicators**: clearance times, peak time, maximum densities and flow rates, time at each Fruin
   level of service, queues.

## Status

| Part | Status |
|---|---|
| Engine (`engine/`): route choice, dynamic assignment, analysis | ✅ done, validated against the C++ engine |
| Legacy SENSE file formats (ARG files, csv inputs and outputs) | ✅ read and written identically |
| GeoPackage outputs | ✅ |
| Command line | ✅ `python -m q_dyna_flow.engine` |
| QGIS user interface | 🚧 to do (plugin template in place) |

The engine reproduces the outputs of the original engine on the 17 SENSE validation scenarios and
on 20 scenarios of real projects (see [docs/validation.md](docs/validation.md)), 6 to 11 times faster.

## Quick start

With the Python of QGIS (OSGeo4W shell, or `C:\Program Files\QGIS 3.x\apps\Python312\python.exe`),
from the QGIS plugins folder:

```bash
python -m q_dyna_flow.engine "path/to/project/sense_scenarios/sc_01" --geopackage
```

Or from Python (e.g. the QGIS Python console):

```python
from q_dyna_flow.engine import Scenario

scenario = Scenario.from_legacy_folder("path/to/project/sense_scenarios/sc_01")
route_choice, dynamic = scenario.run()
print(dynamic.result.clearance_time / 60, "minutes")
scenario.write_geopackage(route_choice, dynamic)
```

See [docs/engine_guide.md](docs/engine_guide.md) for the full API.

## Repository layout

```
q_dyna_flow/
├── engine/                 pure Python engine (no QGIS import)
│   ├── network.py          sections and their attributes
│   ├── demand.py           OD nodes, OD matrix, demand profiles
│   ├── curves.py           speed/density and flow/density curves
│   ├── graph.py            nodes, links, shortest paths (legacy and exact Dijkstra)
│   ├── route_choice.py     static assignment
│   ├── manual_paths.py     forced routes
│   ├── cells.py            discretisation into cells
│   ├── stop_and_go.py      periodically closed sections
│   ├── simulation.py       dynamic assignment (cell transmission model)
│   ├── analysis.py         peak time, maxima, levels of service, queues
│   ├── scenario.py         end-to-end orchestration
│   └── io/                 legacy SENSE files, GIS files
├── tests/                  unittest suite + validation scenarios with reference outputs
├── tools/                  generation of reference outputs with the original executables
├── docs/                   documentation
└── q_dyna_flow*.py, *.ui   QGIS plugin (user interface)
```

## Documentation

* [Engine guide](docs/engine_guide.md) - how to use the engine from Python or the command line
* [Architecture](docs/architecture.md) - how the engine is organised and the model equations
* [File formats](docs/file_formats.md) - inputs and outputs
* [Differences with SENSE](docs/legacy_differences.md) - legacy compatibility mode and known quirks
* [Validation](docs/validation.md) - how the rewrite was validated
* [Developer guide](docs/dev_guide.md) - tests, conventions

## Requirements

Only the libraries shipped with QGIS 3.34+ (numpy, pandas, scipy, shapely 2, geopandas).
See `requirements.txt`.

## Licence

To be defined before publication.
