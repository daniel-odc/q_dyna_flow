# Q Dyna Flow

## TO DO
- Change font of project path + add current scenario + add icon cars or pedestrian depending on the selected sc
- make the video speed a parameter per scenario, not global
- compute automatically time step and simulation time (force it in advanced settings):
  - Simuation time:
    - run routes and
    - get max ratio `static demand` / `throughput`
    - get longest travel time
    - get last entry time from profiles
    - ==> max simulation time = sum of the 3 values * 1.5?
  - Time step:
    - get min ratio section length / free speed
    - TO CONTINUE
- untick QDynaFlow layers when one layer is shown (to be defined in Symbology settings)
- dyna style with dots moving
- check if the curves are not inverted (speeds drops more for highway than local)
- Warning inputs might have changed when they did not...
- only number of paths in UI (force % in advanced settings)
- use parquet format for OD matrices and profiles for large models
- Tests on OTO model
- Create base models examples in France and UK
- Documentation as github doc: help buttons open webpages
- Make sure snapping is on when editing network
- Add icon to UI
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

## QGIS versions

Tested on Windows 11 (QGIS standalone installers), 20/11/2026:

| QGIS                   | Python / main libraries                               | Result |
|------------------------|--------------------------------------------------------|--------|
| 3.40.4 LTR             | 3.12, pandas 2.2, pyogrio 0.9, GDAL 3.10               | ✅ full: engine tests (43), interface checked, developed on this version |
| 3.44.15 LTR            | 3.12, pandas 3.0, numpy 2.4, pyogrio 0.13, GDAL 3.13   | ✅ engine tests (43) and interface checked (headless), with the limit below |
| 3.34.12                | 3.12, pandas 2.2, pyogrio 0.9                          | ✅ engine tests (43) and interface checked (headless) |
| 3.28.11 and older      | pyogrio is not in the QGIS package                     | ❌ not supported: `pyogrio` is required |

**QGIS 3.44.15 for Windows: GDAL cannot write Parquet files.** Writing a Parquet file with more than a few columns fails in
this package ("Couldn't serialize thrift: Internal buffer size overflow", with `ogr2ogr` too: it is a defect of the
package, not of the plugin). When it happens, the plugin writes the results as **GeoPackage files**
(`<scenario>_sections.gpkg`...) instead of GeoParquet ones (`<scenario>_sections.parquet`...): same fields, same
styles, a warning in the log. The results of the other versions are unchanged. The tests that write a Parquet input
file are skipped there.

The plugin needs `pandas`, `geopandas`, `pyogrio`, `shapely`, `scipy` and `matplotlib` (all in the QGIS packages of the
versions above, see `requirements.txt`).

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
