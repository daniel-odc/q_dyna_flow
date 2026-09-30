# Q Dyna Flow

Macroscopic **dynamic assignment of pedestrian flows** on a GIS network, as a QGIS plugin.

Given a network of sections with capacities, OD nodes, an OD matrix and demand time profiles,
Q Dyna Flow computes:

1. the **route choice**: shortest paths in travel time, optionally several paths per OD pair and
   manual paths;
2. the **dynamic assignment**: a cell transmission model giving at each time step, for every cell
   of the network, population, density, flows, speeds and queues per direction (uni/bi-directional
   capacities, flow/density curves, stop and go sections);
3. **indicators**: clearance times, peak time, maxima, time at each Fruin level of service, queues.

Q Dyna Flow is the Python successor of SENSE (2015–2019, C++ engine). It reads SENSE scenario
folders and gives the same clearance times on the SENSE validation scenarios. The version reproducing
SENSE outputs exactly is kept on the `legacy_checks` branch.

## Status

| Part | Status |
|---|---|
| Engine (`engine/`) | ✅ |
| Reading SENSE scenario folders | ✅ |
| GeoPackage outputs (with a time layer for the QGIS temporal controller) | ✅ |
| Command line | ✅ |
| QGIS user interface | 🚧 to do |

## Quick start

With the Python of QGIS, from the QGIS plugins folder:

```bash
python -m q_dyna_flow.engine "path/to/project/sense_scenarios/sc_01" --search "path/to/project/_shapes"
```

From Python (e.g. the QGIS Python console):

```python
from q_dyna_flow.engine import read_sense_scenario

results = read_sense_scenario("path/to/sc_01").run()
results.summary                       # clearance time, peak time, queues, levels of service
results.cells                         # GeoDataFrame of cells with their indicators
results.to_geopackage("results.gpkg")
```

## Documentation

* [Engine guide](docs/engine_guide.md): inputs, API, command line, outputs
* [Model](docs/model.md): route choice and cell transmission model
* [Developer guide](docs/dev_guide.md): layout, tests, conventions

## Requirements

Only the libraries shipped with QGIS 3.34+ (numpy, pandas, scipy, shapely 2, geopandas).

## Licence

To be defined before publication.
