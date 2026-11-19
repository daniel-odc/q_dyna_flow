# Q Dyna Flow

## TO DO

- Bug sc Triangle de Bellesmes QGIS 3.44
- check if the curves are not inverted (speeds drops more for highway than local)
- Warning inputs might have changed when they did not...
- reorder scenarios in sider
- what does take so long when selecting the `sc04_cars_small` scenario on the UI?
- only number of paths in UI (force % in advanced settings)
- compute automatically time step and simulation time (force it in advanced settings)
- Create base models examples in France and UK
- Documentation as github doc
- Make sure snapping is on when editing network
- Add icon to UI
- Change font of project path
- Create dedicate folder on QGIS layer panel for QDynaFlow inputs and outputs and only load layers to these folders
- Pro version:
  - Routes selection, stop and go and batch export
  - custom styles per scenario
  - create a dynamic style with dots moving

------------------------------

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

| Part                                                                   | Status |
|------------------------------------------------------------------------|--------|
| Engine (`engine/`)                                                     | ✅      |
| Reading SENSE scenario folders                                         | ✅      |
| Parquet outputs (GeoParquet layers, dynamic table)                     | ✅      |
| Command line                                                           | ✅      |
| Project folders (CRS, layers, scenarios with their inputs and results) | ✅      |
| Interface in English and French (others to come)                       | ✅      |
| QGIS user interface (dock widget, one tab per step)                    | ✅      |

## Quick start

In QGIS: *Plugins > Q Dyna Flow*, then *Project > New project* (or *Import a SENSE project*), see the
[user guide](docs/user_guide.md).

Without the interface, with the Python of QGIS, from the QGIS plugins folder:

```bash
python -m q_dyna_flow.engine "path/to/sense/project"
```

From Python (e.g. the QGIS Python console):

```python
from q_dyna_flow.engine import Project

project = Project.from_sense_folder('path/to/sense/project')
outcomes = project.run()  # {scenario: Results}, written to <project>/scenarios/<scenario>/results/
outcomes['sc_01'].summary  # clearance time, peak time, queues, levels of service
```

## Documentation

* [User guide](docs/user_guide.md): the QGIS interface, tab by tab
* [Engine guide](docs/engine_guide.md): inputs, API, command line, outputs
* [Model](docs/model.md): route choice and cell transmission model
* [Developer guide](docs/dev_guide.md): layout, tests, conventions

## Requirements

Only the libraries shipped with QGIS 3.34+ (numpy, pandas, scipy, shapely 2, geopandas, pyogrio;
matplotlib for the time series plots).

## Licence

To be defined before publication.
