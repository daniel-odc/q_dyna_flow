# QDynaFlow

## TO DO
- remove abstract scenario from UI
- remove warnings `N sections share their id with another one (fid: ...` and check it is ok, always `fid` is used and never `id`
- dots default in scenario creation
- add spindialog while simulation is running
- check bug on routes tab after shortest path without route on oto scenario
- add max zoom column to network settings and apply to layer
- optimise simulation time for large networks
- Create base models examples in France and UK
- Documentation as github doc: help buttons open webpages
- Define Plugin License
- Pro version:
    - Routes selection, stop and go and batch export
    - custom styles per scenario
    - cordon extraction
    - Demand calibration
    - Closest exits identifications

------------------------------

Macroscopic **dynamic assignment of pedestrian flows** on a GIS network, as a QGIS plugin.

Given a network of sections with capacities, OD nodes, an OD matrix and demand time profiles,
QDynaFlow computes:

1. the **route choice**: shortest paths in travel time, optionally several paths per OD pair and
   manual paths;
2. the **dynamic assignment**: a cell transmission model giving at each time step, for every cell
   of the network, population, density, flows, speeds and queues per direction (uni/bi-directional
   capacities, flow/density curves, stop and go sections);
3. **indicators**: clearance times, peak time, maxima, time at each Fruin level of service, queues.


## Status

| Part                                                                   | Status |
|------------------------------------------------------------------------|--------|
| Engine (`engine/`)                                                     | ✅      |
| Parquet outputs (GeoParquet layers, dynamic table)                     | ✅      |
| Command line                                                           | ✅      |
| Project folders (CRS, layers, scenarios with their inputs and results) | ✅      |
| Interface in English and French (others to come)                       | ✅      |
| QGIS user interface (dock widget, one tab per step)                    | ✅      |

## QGIS versions

Tested on Windows 11 (QGIS standalone installers), 20/11/2026:

| QGIS              | Python / main libraries                              | Result                                                                     |
|-------------------|------------------------------------------------------|----------------------------------------------------------------------------|
| 3.44.15 LTR       | 3.12, pandas 3.0, numpy 2.4, pyogrio 0.13, GDAL 3.13 | ✅ engine tests (43) and interface checked (headless), with the limit below |
| 3.40.4 LTR        | 3.12, pandas 2.2, pyogrio 0.9, GDAL 3.10             | ✅ full: engine tests (43), interface checked, developed on this version    |
| 3.34.12           | 3.12, pandas 2.2, pyogrio 0.9                        | ✅ engine tests (43) and interface checked (headless)                       |
| 3.28.11 and older | pyogrio is not in the QGIS package                   | ❌ not supported: `pyogrio` is required                                     |

**QGIS 3.44.15 for Windows: GDAL cannot write Parquet files.** Writing a Parquet file with more than a few columns fails
in
this package ("Couldn't serialize thrift: Internal buffer size overflow", with `ogr2ogr` too: it is a defect of the
package, not of the plugin). When it happens, the plugin writes the results as **GeoPackage files**
(`<scenario>_sections.gpkg`...) instead of GeoParquet ones (`<scenario>_sections.parquet`...): same fields, same
styles, a warning in the log. The results of the other versions are unchanged. The tests that write a Parquet input
file are skipped there.

The plugin needs `pandas`, `geopandas`, `pyogrio`, `shapely`, `scipy` and `matplotlib` (all in the QGIS packages of the
versions above, see `requirements.txt`).

## Quick start

In QGIS: *Plugins > QDynaFlow*, then *Project > New project* (or *Open project*), see the
[user guide](docs/user_guide.md).

Without the interface, with the Python of QGIS, from the QGIS plugins folder:

```bash
python -m q_dyna_flow.engine "path/to/qdynaflow/project"
```

From Python (e.g. the QGIS Python console):

```python
from q_dyna_flow.engine import Project

project = Project.load('path/to/qdynaflow/project')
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
