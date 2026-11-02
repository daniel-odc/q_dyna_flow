# User guide

*Plugins > Q Dyna Flow* opens a dock widget: the project name at the top, the **scenario list** on the
left, one **tab per step** on the right and the **log** at the bottom. Every change is saved to the
project folder at once: there is no *Save* button.

The modelling concepts (sections, boundary sections, OD matrix and profiles, curves) are described in
the [model](model.md) and the [engine guide](engine_guide.md).

## Settings

*Settings > Plugin settings* sets, for every project:

* **Mode**: *Same as QGIS* (default), *Light* or *Dark*: colours of the Q Dyna Flow panel only (QGIS keeps
  its own theme), applied at once;
* **Language**: *Same as QGIS* (default: the language of *QGIS Settings > Options > General > Locale* if the
  plugin is translated in it, else English), *English* or *Français*. Applied at the next start of the
  plugin (QGIS restart, or *Plugin Reloader*).

The settings are kept in `q_dyna_flow/user_settings.json` of the QGIS profile folder (e.g.
`%APPDATA%\QGIS\QGIS3\profiles\default\q_dyna_flow\user_settings.json`), with the last folder of the file
dialogs: they are kept when the plugin is updated.

## Project folder

Names in [brackets] are free, the others are fixed:

```
[project]/
    project.json                    name, crs, client, description
    layers/
        [network].gpkg              GIS layers of the project, one layer per GeoPackage
        [od_nodes].gpkg
    scenarios/
        [scenario]/
            scenario.json           type, settings, layer file names (in layers/) and fields of the scenario
            od_matrix.csv           OD matrix, profiles, curves, manual paths, stop and go...
            results/
                [scenario]_sections.parquet   sections with the static assignment (GeoParquet)
                [scenario]_routes.parquet     paths (GeoParquet)
                [scenario]_cells.parquet      cells with their indicators (GeoParquet)
                [scenario]_dynamic.parquet    cell id, time (s) and indicators at each step (no geometry)
                [scenario]_summary.json       network indicators
```

A project folder is self-contained (it can be moved or shared), and a scenario folder holds its inputs
and its results (it can be copied at once). Each scenario has a **type** (`pedestrians`, `cars`,
`abstracts`, listed in `SCENARIO_TYPES` of `engine/config.py`; `pedestrians` for now, the choice will be
added to the scenario creation): it will set the standard flow rates, curves...

The project **CRS** is also chosen at creation and cannot be changed. The network and OD-node layers of a
scenario must have this CRS: a layer without CRS, in another CRS, or a network and OD nodes in different
CRSs, are refused when the network is built. By default, the CRS of a new project is the CRS of the QGIS
project if it is projected, else the official CRS of the country of the Windows regional settings
(`OFFICIAL_CRS` of `engine/config.py`), else EPSG:3857.

Scenario names are folder names: they cannot be `results`, contain `< > : " / \ | ? *` or end with a
space or a dot.

## Scenario list

*Add*, *Copy*, *Rename*, *Remove* scenarios; the selected scenario is the one edited by the tabs.
Drag the splitter to resize or collapse the list, or hide / show it with *View > Scenario list*; the
list is never wider than its longest scenario name.
Selecting a scenario adds its network and OD-node layers to the map (if not loaded yet), with their
own style (`.qml` next to the file, or style saved in the GeoPackage) or else the plugin styles
(`styles/network.qml`, `styles/od_nodes.qml`).
Removing a scenario deletes its folder, with its results. Copying a scenario copies its inputs, not its
results.

## Tabs

1. **Project**: name, client and description of the study; folder and CRS are shown but cannot be
   changed. Projects are created, opened and imported from the *Project* menu:
   * *New project* closes the current project and opens a frame in this tab to choose the CRS, the name
     (the folder name by default) and the (empty) folder of the project;
   * *Open project* opens a folder with a `project.json` (a project without CRS takes the CRS of its
     layers);
   * *Import a SENSE project* imports every scenario with an `inputs/ARG_SP.arg` file of a SENSE project
     folder, copies its layers to `layers/` as GeoPackages and saves them in the new project folder (CRS
     of the first network having one, else EPSG:3857; layers without CRS are imported in it).
2. **Network**: the line layer of the sections and the point layer of the OD nodes (GeoPackages of the
   project `layers` folder), the OD id field, the node tolerance and the field of each attribute (found automatically when
   named as in SENSE). The attributes and their units depend on the scenario type: width (m), max density
   (ppl/m²), flow rates (ppl/m/min) and speed (m/s) for pedestrians; number of lanes, throughput per lane
   (veh/h/lane) and speed (km/h) for cars, whose sections are all one way. Results are written in the same
   units (densities in ppl/m² or veh/km/lane, flow rates in ppl/m/min or veh/h/lane). *Apply and check* builds the network and reports sections, boundaries and nodes;
   *Load layers* adds the scenario layers to the map; *Show nodes* adds the network nodes (temporary
   layer) to check the connections.
3. **Demand**: the OD matrix (people from each origin, in rows, to each destination, in columns), the
   profile of each OD pair and the profiles (share of the demand per interval, columns labelled with the
   interval start in minutes). *Tables from OD nodes* creates the rows and columns of the OD nodes.
   Tables can be edited, or imported from / exported to csv files.
4. **Behaviour**: speed / density curves (route choice, per section type) and flow / density curves
   (dynamic assignment, one table per section type).
5. **Routes**: split coefficients (e.g. `0.5, 0.3, 0.2` for up to 3 paths per OD pair), manual paths
   (via points typed as `x y; x y` or picked on the map with *Pick via points*). *Compute routes* runs
   the route choice: the paths are listed and drawn in a temporary layer; selecting rows selects the
   routes on the map.
6. **Stop and go**: sections periodically closed (traffic lights, gates). Each rule applies to the
   sections with the given name, from *start* to *end* (minutes, `inf` = until the end): closed during
   *stop* minutes then open during *go* minutes.
7. **Run**: dynamic assignment settings of the current scenario (time step, maximum simulated time,
   levels of service, density-dependent speeds, smoothed profiles, arrival profiles). *Run current
   scenario* or *Run checked scenarios* runs in the background (QGIS task manager, *Cancel* stops
   after the running scenario) and writes the results to the `results` folder of the scenario (previous
   results of the scenario are replaced). *Static assignment only* runs the route choice alone (quick: to
   check the routes and volumes before the dynamic assignment). The *dynamic layer* (the `_dynamic` table)
   holds every cell at every time step: uncheck it for large networks if the time series are not needed.
8. **Results**: the scenarios with results and their network indicators (paths, people, max static
   assignment; after a dynamic assignment: clearance time, peak time, queues, share of the people × time
   at each level of service). *Load layers* adds:
   * the **static assignment** (people on each section, line width by class) and the **static assignment
     per direction** (one line on each side of the section, labelled with its volume);
   * after a dynamic assignment, the **cells** layer, styled with the chosen indicator (densities with the level of service colours).

   The loading of the results (one by one, animation of the dynamic table) is being redesigned.

   Select cells on the map (cells layer), then *Plot selected cells* for their population, density or
   queue over time.

## Log

Messages of the engine (layers read, clearance times, errors) are shown at the bottom of the dock widget
and in the *Q Dyna Flow* tab of the QGIS *Log Messages* panel.

## Tips

* The time step sets the cell length (`free speed × time step`): smaller steps give finer results but
  longer runs, and counter flows are more likely to block (as in SENSE, a blocked network has no
  clearance time).
* A scenario can be run without the interface: see the [engine guide](engine_guide.md).
