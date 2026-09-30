# User guide

*Plugins > Q Dyna Flow* opens a dock widget: the project name at the top, the **scenario list** on the
left, one **tab per step** on the right and the **log** at the bottom. Every change is saved to the
project folder at once: there is no *Save* button.

The modelling concepts (sections, boundary sections, OD matrix and profiles, curves) are described in
the [model](model.md) and the [engine guide](engine_guide.md).

## Project folder

```
<project>/project.json                      name, client, description
<project>/scenarios/<scenario>/scenario.json  layers, fields and settings of the scenario
<project>/scenarios/<scenario>/*.csv        OD matrix, profiles, curves, manual paths, stop and go
<project>/results/<scenario>.gpkg           result layers (sections, routes, cells, dynamic)
<project>/results/<scenario>.json           network indicators
```

The GIS layers stay where they are; their paths are stored relative to the project folder when they are
inside it (keep them in the project folder to move or share a project).

## Scenario list

*Add*, *Copy*, *Rename*, *Remove* scenarios; the selected scenario is the one edited by the tabs.
Drag the splitter to resize or collapse the list, or hide / show it with *View > Scenario list*.
Selecting a scenario adds its network and OD-node layers to the map (if not loaded yet), with their
own style (`.qml` next to the file, or style saved in the GeoPackage) or else the plugin styles
(`styles/network.qml`, `styles/od_nodes.qml`).
Removing a scenario deletes its folder and its results.

## Tabs

1. **Project**: *New* (empty folder), *Open* (folder with a `project.json`) or *Import SENSE project*
   (a SENSE project folder: every scenario with an `inputs/ARG_SP.arg` file is imported, then saved in
   the new project folder). Name, client and description of the study.
2. **Network**: the line layer of the sections and the point layer of the OD nodes (both saved on
   disk), the OD id field, the node tolerance and the field of each attribute (found automatically when
   named as in SENSE). *Apply and check* builds the network and reports sections, boundaries and nodes;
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
   after the running scenario) and writes the results to the `results` folder (previous results of the
   scenario are replaced). *Static assignment only* runs the route choice alone (quick: to check the
   routes and volumes before the dynamic assignment). The *dynamic layer* holds every cell at every time
   step: uncheck it for large networks if the animation is not needed.
8. **Results**: the scenarios with results and their network indicators (paths, people, max static
   assignment; after a dynamic assignment: clearance time, peak time, queues, share of the people × time
   at each level of service). *Load layers* adds:
   * the **static assignment** (people on each section, line width by class) and the **static assignment
     per direction** (one line on each side of the section, labelled with its volume);
   * after a dynamic assignment, the **cells** layer, styled with the chosen indicator (densities with the level of service colours);
   * the **dynamic** layer, animated with the QGIS *Temporal Controller* (*View > Panels > Temporal
     Controller*, then play).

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
