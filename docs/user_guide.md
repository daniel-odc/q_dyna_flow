# QDynaFlow user guide

*[Français](user_guide_fr.md) · [Español](user_guide_es.md) · [Italiano](user_guide_it.md) ·
[Português (Brasil)](user_guide_pt.md)*

# Introduction

`QDynaFlow` is a static and dynamic simulation tool for **pedestrian and car flows**.

It is a free and open source alternative to commercial software such as
[PTV Visum](https://www.ptvgroup.com/en/products/ptv-visum), [Aimsun](https://www.aimsun.com/),
[Legion](https://www.bentley.com/software/legion/) or [Pathfinder](https://www.thunderheadeng.com/pathfinder). It does
not aim to replace these complete and well-established tools: it is a simpler option for users who want light,
low-cost models whose assumptions and outputs are easy to share.

`QDynaFlow` is designed mostly for pedestrians, to model crowd movements:

* in closed environments: buildings, stadiums, train stations...
* in open environments: amusement parks, neighbourhoods, tourist areas...

It is not optimised for very large models such as strategic regional models. It can also model cars, with a few
differences in the network editing compared with pedestrian models.

The inputs are those of traditional static modelling tools:

* a **network** layer;
* an **OD nodes** layer (the origins and destinations);
* an **OD matrix**, giving the demand between each pair of OD nodes.

The dynamic part comes from **demand profiles**: the departures (or arrivals) of each OD pair over time.

The tool runs inside QGIS to make the most of its editing and mapping capabilities. The engine can also be used
without QGIS, with another front-end or from the command line (see the [engine guide](engine_guide.md)).

This guide contains:

* a [quickstart overview](#quickstart-overview): a video showing how to create a project from scratch, build a
  pedestrian model and analyse its outputs;
* the [main features](#main-features) and the [advanced modules](#advanced-modules) of the plugin;
* [how it really works](#how-it-really-works);
* the [settings](#settings).

# Quickstart overview

Watch the quickstart video on YouTube (13 min, subtitles in English, French, Spanish, Italian and Portuguese):

[![QDynaFlow quickstart video](https://img.youtube.com/vi/Psk9GFKJVvI/maxresdefault.jpg)](https://www.youtube.com/watch?v=Psk9GFKJVvI)

In short, a model is built in six steps, one tab each:

1. **Project**: *Project > New project...*, choose a CRS[^crs] and an empty folder.
2. **Scenario**: add a scenario (pedestrians or cars) with a network layer and an OD nodes layer.
3. **Network**: draw or import the links, fill in their attributes, then *Check*.
4. **Demand**: fill in the OD matrix and, for a dynamic run, the profiles.
5. **Run**: choose the route choice algorithm, then *Run static* or *Run dynamic*.
6. **Results**: show the static assignment, the routes, the dynamic indicators and the animation on the map.

# Main features

*Plugins > QDynaFlow* opens the plugin window:

* the menus at the top;
* the **scenario list** on the left;
* **one tab per step** on the right;
* the **messages** at the bottom.

Every change is saved to the project folder at once: there is no *Save* button.

![The plugin window](images/en/02_scenario.png)

The messages panel (and the *QDynaFlow* tab of the QGIS *Log Messages* panel) shows what the plugin and the engine do:
layers read, cells pasted, links updated, runs started... Warnings are in orange and errors in red. The brush button
at its top right clears it.

Long operations show a wait box; runs show a progress bar with a *Cancel* button.

## Project creation

**Project > New project...** opens a frame in the Project tab to choose:

* the **CRS**: choose a projected CRS (in metres). It cannot be changed later. By default it is the CRS of the QGIS
  project if it is projected, else the official CRS of the country of your Windows regional settings, else
  EPSG:3857;
* the **name** (by default, the name of the folder);
* an **empty folder**.

**Project > Open project...** opens a folder that holds a `project.json`.

The **Project** tab shows:

* the name, client and description of the study (editable);
* the folder and the CRS (read only).

![Project tab](images/en/01_project.png)

A project is a self-contained folder that can be moved or shared. Names in [brackets] are free:

```
[project]/
    project.json                    name, CRS, client, description, link types
    layers/
        [network].gpkg              GIS layers of the project, one layer per GeoPackage
        [od_nodes].gpkg
    scenarios/
        [scenario]/
            scenario.json           type, settings and layers of the scenario
            od_matrix.csv           OD matrix (.parquet for large matrices), profiles, curves, forced routes...
            results/
                [scenario]_sections.parquet   static assignment per section
                [scenario]_routes.parquet     routes
                [scenario]_cells.parquet      dynamic indicators per cell
                [scenario]_dynamic.parquet    every cell at every time step
                [scenario]_summary.json       network indicators
```

A scenario folder holds its inputs and its results, so it can be copied as a whole.

## Scenarios

A scenario is one set of inputs (network, OD nodes, demand, parameters) and its results.

The **scenario list** on the left selects the scenario that the tabs edit. Its buttons:

* **add** a scenario;
* **copy** a scenario: its inputs, not its results;
* **rename** a scenario;
* **remove** a scenario: its folder is deleted, results included.

Scenarios are sorted by name until you move one with a right-click (*Move up*, *Move down*). Drag the splitter to
resize the list, or hide it with *View > Scenario list*.

Selecting a scenario adds its network and OD nodes layers to the map, in the `QDynaFlow > inputs` group of the layers
panel. They keep their own style if they have one, else they get the plugin style.

Each scenario has a **type**, chosen at creation and read only afterwards:

|                      | Pedestrians                                                                 | Cars                                     |
|----------------------|-----------------------------------------------------------------------------|------------------------------------------|
| Links                | two way (or one way)                                                        | one way: draw both directions            |
| Capacity             | width (m), max density (ppl/m²), flow rates one way and two way (ppl/m/min) | number of lanes, throughput (veh/h/lane) |
| Free speed           | m/s                                                                         | km/h                                     |
| Densities in results | ppl/m²                                                                      | veh/km/lane                              |

**New scenario** (*Add* or *Copy* in the list) asks for:

* a name;
* the type;
* the start: an empty scenario, or a copy of another scenario.

The network layer (lines) and the OD nodes layer (points) can each be:

* a **layer of the project** (the `layers` folder), shared with the other scenarios that use it;
* a **copy** of a layer of the project;
* **imported from a file** (shapefile, GeoPackage, GeoJSON, GeoParquet...): the file is reprojected into the project
  CRS and its fields are matched with the standard fields (required ones in bold). A standard field missing from the
  file takes a default value;
* a **new empty layer** with the standard fields.

The **Scenario** tab shows the type, the name and the layers of the scenario:

* the button next to the name renames the scenario;
* the button next to a layer replaces it;
* under each layer, **Checks** lists the errors that prevent a run (missing required field, non-positive values,
  multipart lines, duplicated OD ids, OD nodes too close, wrong CRS...) and the warnings;
* duplicated OD ids can be dropped with the wrench button.

Scenario names are folder names: they cannot be `results`, contain `< > : " / \ | ? *` or end with a space or a dot.

## Network edition

The network is made of **links** (lines):

* the **connectors** (type 0) join the OD nodes to the network: every link touching an OD node must be a connector;
* the other types are
    * **flat ground**, **ramp**, **stairs**, **escalator** and **lift** for *pedestrians*, and
    * **local road**, **urban road**, **main road** and **highway** for *cars*.

They are managed in

> *Settings > Network settings*.

The standard fields are:

| Field         | Type    | Scenario type | Description                                                                                                        | Required |
|---------------|---------|---------------|--------------------------------------------------------------------------------------------------------------------|----------|
| `type`        | `int`   | all           | Link type code: `0` connector, `1` flat ground, `2` ramp, `3` stairs, `4` escalator, `5` lift (cars: `1` local road, `2` urban road, `3` main road, `4` highway) | yes      |
| `speed`       | `float` | all           | Free speed: `m/s` for pedestrians, `km/h` for cars                                                                 | yes      |
| `width`       | `float` | pedestrians   | Width of the link, in `m`                                                                                          | yes      |
| `max_density` | `float` | pedestrians   | Maximum density, in `ppl/m²`: when it is reached, nobody can enter the link and the queue spreads back to the previous links | yes      |
| `fr_1w`       | `int`   | pedestrians   | Maximum flow rate when everybody walks in the same direction, in `ppl/m/min`                                       | yes      |
| `fr_2w`       | `int`   | pedestrians   | Maximum flow rate when people walk in both directions, in `ppl/m/min` (default: `fr_1w`)                           | no       |
| `nb_lanes`    | `int`   | cars          | Number of lanes                                                                                                    | yes      |
| `throughput`  | `int`   | cars          | Maximum throughput, in `veh/h/lane`                                                                                | yes      |
| `id`          | `int`   | all           | Identifier of your choice. Messages identify links by their `fid`, which QGIS sets and keeps unique                | no       |
| `name`        | `str`   | all           | Name of the link                                                                                                   | no       |
| `status`      | `str`   | all           | Empty: the link is available. Any value: the link is ignored and no route can use it                               | no       |
| `pop_init`    | `int`   | all           | People (vehicles) on the link at the start of the simulation                                                       | no       |
| `z_start`     | `float` | all           | Altitude of the start of the link, in `m` (with `z_end`, used for the length of the link)                          | no       |
| `z_end`       | `float` | all           | Altitude of the end of the link, in `m`                                                                            | no       |
| `area`        | `float` | pedestrians   | Area of the link, in `m²` (default: width x length)                                                                | no       |
| `one_way`     | `str`   | pedestrians   | Any value: the link can only be walked in its drawing direction. Empty: both directions                            | no       |

In every message, links are identified by their `fid` (in QGIS: *Select by expression* `$id`).

![Network tab](images/en/03_network.png)

The **Network** tab edits the network layer of the scenario; changes are saved in the layer at once.

**Zoom to current network** shows only this scenario's network and zooms to it.

**Check** (query button) lists the issues of the saved layer:

* **errors** (red): a required attribute is empty, or a link touching an OD node is not a connector;
* **warnings** (orange):
    * links split for no reason: a link should end only at a crossroad, at an OD node or where its attributes change;
    * links whose flow rate the dynamic assignment cannot reach (see
      [best modelling practices](#best-modelling-practices)).

The *Links to check* view then shows the links with errors in red and those with warnings in orange.

**Show network attributes** styles the network by one attribute (width, speed, type, flow rate...), with labels when
zoomed in, or in its *Raw style*:

* pedestrians: a dot at each end of the two-way links, an arrow at the end of the one-way links (`one_way` filled
  in), connectors dashed in grey;
* cars: a half arrow on the right-hand side of each link.

![Network attributes on the map](images/en/03_network_map.png)

**Add links**:

* *Edit* (pencil) starts editing, with snapping on the link ends and the OD nodes;
* *Add* (+) digitises a link: left click for each vertex, right click to finish, Escape to cancel, Backspace to remove
  the last vertex. The link gets the values of the table;
* *Save* (disk, red while changes are pending) saves and stops editing.

**Set properties for selected links** writes the values of the table to the links selected on the map (empty cells:
unchanged). Choosing a type fills in its default values.

**Set default for missing values** holds the default value of each field per link type. *Apply* fills in every missing
value. Its title gives the number of links with missing values.

**Opposite direction** (cars) creates the reverse link of each selected link, with the same attributes.

## Demand management

The **Demand** tab has three sub-tabs:

* the **OD matrix**, used by the static and dynamic assignments;
* the **Profiles** and the **OD profiles**, which add the time dimension of the dynamic assignment.

### OD matrix

The people (or vehicles) from each origin (rows) to each destination (columns).

![OD matrix](images/en/04_demand_od_matrix.png)

* A **blank cell** is an OD pair without demand; **0** is a recorded null demand. Every change is saved at once.
* *Tables from OD nodes* creates an empty matrix with one row and one column per OD node.
* *Import matrix file* reads a csv, xls, xlsx or dbf file, laid out in **columns** (origin, destination, volume) or as
  a **square** table.
* The blue first row and column are the **totals**: editing one scales its row or column.
* *Ctrl+C* / *Ctrl+V* copy and paste with a spreadsheet; *Delete* sets cells to 0.
* *Restore previous matrix* undoes the last changes (10 per session).
* Right-click an OD id to zoom to its node, or to add or delete a row or column.
* Large matrices are shown by windows of OD ids: type ids or ranges (`12, 20-35`) in *Origins* and *Destinations*.
* *Show nodes attributes* maps the emissions and attractions of the OD nodes.
* *Add nodes* digitises new OD nodes.
* Orange boxes list the OD ids that are not in the OD nodes layer or not connected to the network.

### Profiles

Dynamic assignment only: how the demand of an OD pair is spread over time.

* The profiles give the **departures**, or the **arrivals** at the destination (each path then leaves earlier by its
  walk time).
* Set the duration and the time step of the intervals.
* *Add profile* of a type: ASAP, uniform, exponential or gaussian.
* Shares are typed in % and must sum to 100 % (green).
* Profile 0 (ASAP: everyone at the start) cannot be edited.

![Profiles](images/en/06_demand_profiles.png)

### OD profiles

Dynamic assignment only: the profile followed by each OD pair, laid out like the OD matrix. Pairs without a value
follow profile 0.

![OD profiles](images/en/05_demand_od_profiles.png)

## Runs

The **Run** tab sets the parameters of the current scenario and runs it.

![Run tab](images/en/11_run.png)

**Static parameters**

* **Route choice algorithm**:
    * *Shortest path*, by travel time or by distance;
    * *Multi-paths*: the demand split between several paths (see [Multi-path](#multi-path---static-behaviour));
    * *Equilibrium*: not implemented yet.
* **Save route file**: writes the routes for the Results tab. Above 10,000 routes the file has no geometry (much
  lighter) and the routes cannot be shown on the map.
* **Use forced routes**: shown when forced routes exist (see [Routes selection](#routes-selection)).

**Dynamic parameters**

* **Use Stop & Go**: shown when stop and go is defined (see [Stop and go management](#stop-and-go-management)).
* The gear button opens the **advanced simulation settings**:
    * **simulation time step** and **max simulation time**, automatic by default (see
      [best modelling practices](#best-modelling-practices));
    * the densities of the **levels of service** A to F;
    * *Blocked after (steps)*: the simulation stops when nobody has moved for this many steps;
    * *Speeds and flow rates depending on the density*: the
      [flow / density curves](#flow-density-relationships---dynamic-behaviour);
    * *Smooth the demand profiles* and *Profiles given as arrivals*;
    * the *vehicle length* (cars).

**Running**

* *Run static* computes the routes and the static assignment.
* *Run dynamic* adds the dynamic assignment. It is limited to 1,000 OD pairs with a demand for now.
* Tick *Run multiple scenarios?* to run the scenarios ticked in the list, each with its own parameters.

Runs go in the background; *Cancel* stops after the scenario running. Results replace those of the previous run.

## Results

The **Results** tab shows the results of the selected scenario. Each output:

* loads its layer in the `QDynaFlow > results` group;
* styles it and shows it alone among the result layers;
* labels its values when zoomed in.

### Static outputs

* *Static assignment*: people per link.
* *Static per direction*: one line on each side of the link.
* *Static clearance time*: time to clear the people assigned to a link at its capacity.

![Static outputs](images/en/12_results_static.png)

![Static assignment on the map](images/en/12_results_static_map.png)

**Routes**: the paths of one OD pair, labelled with their people. Search the origin and destination, or browse the
pairs with previous / next. The map moves only if the routes are not all in view.

![Routes of an OD pair](images/en/13_results_routes_map.png)

### Dynamic outputs

**Aggregated** tab, per cell:

* *Max density* and *Peak time density*, in level of service colours;
* *Max queue*;
* *Max flow rate* (*Max throughput* for cars);
* *Clearance time*.

![Max density](images/en/14_results_dynamic_map.png)

**Animated** tab:

* **Video**: the density of every cell along the simulation, with play, previous / next and a time slider.
    * The gear button sets the video speed, the start time of the clock shown on the map, and the optional **dots**
      moving along the links (fast in free flow, almost still in a jam; ticked for a new scenario).
    * Closed stop and go links show a stop sign.
* **Time series**: the density, queue, population, flow rate and speed of the cells selected on the map, over time.

![Animated results](images/en/15_results_animated.png)

![A frame of the video](images/en/15_results_animated_map.png)

### Warnings

A warning shows when:

* the inputs changed after the run (the results may be out of date);
* OD pairs had no route;
* the network got blocked;
* the last run failed.

Each frame has a help button (?) describing its outputs.

# Advanced modules

The *Advanced modules* menu shows or hides four tabs for experienced users. They are hidden by default; the choice is
kept.

## Routes selection

The **Routes** tab shows the route choice algorithm of the scenario and two frames.

**Current routes**

* *Compute routes* runs the route choice and lists the paths: origin, destination, people, share, profile, length,
  travel time.
* Select an OD pair, or browse with previous / next, to draw its routes on the map.

**Forced routes**: paths forced through **via points**, which replace the paths of the algorithm for their OD pair.

* Pick the origin, the destination and the via points on the map (right-click a cell, *Pick on map*).
* Give each path a share and a profile.
* A warning shows the OD pairs whose shares do not sum to 100 %: *Complete share on shortest path* gives the missing
  share to the algorithm.

![Routes tab](images/en/09_routes.png)

![Routes on the map](images/en/09_routes_map.png)

## Multi-path - Static behaviour

With the *Multi-paths* algorithm (Run tab), the demand of each OD pair is split between several paths, for example
60 % / 30 % / 10 %:

1. the first share takes the shortest path;
2. the links it loads are slowed down;
3. the next share takes the new shortest path, and so on.

Identical paths are merged.

The **Static behaviour** tab holds the **speed / density curves** that slow the loaded links down: the share of the
free speed kept, per link type, as a function of the static density. The static density is the people assigned to a
link per m² (or the vehicles per km and lane), as if the whole demand were in the network at once. Without curves,
every share takes the same path.

* *Default* loads the curves of the scenario type (BPR curves for cars).
* *Import* and *Export* read and write csv files.

![Static behaviour](images/en/07_static_behaviour.png)

## Flow density relationships - Dynamic behaviour

The **Dynamic behaviour** tab holds the **flow / density curves** of the dynamic assignment. They are used when
*Speeds and flow rates depending on the density* is ticked in the advanced simulation settings.

For each link type, a factor multiplies the speed and the flow of a cell, as a function of:

* its density;
* for pedestrians, the share of people walking the opposite way.

Cars have one curve per road type: triangular diagram by default, Greenshields as an alternative (see
[model](model.md)).

![Dynamic behaviour](images/en/08_dynamic_behaviour.png)

## Stop and go management

The **Stop and go** tab closes and opens links in cycles, to model traffic lights or gates that let people through in
turns.

1. Select links on the map, type an id and click *Set id to selected links*: links with the same id open and close
   together.
2. Add a **cycle**: name, start, duration and end (empty: until the end of the simulation).
3. Add an id to a cycle. In the phasing chart, the **green** part is the go time and the **red** part the stop time:
   drag the green rectangle or its edges to set them.

A warning shows when an id is in two cycles running at the same time, or when no link has an id of the plan.

Tick *Use Stop & Go* in the Run tab to apply the plan.

![Stop and go](images/en/10_stop_and_go.png)

# How it really works

The formulas and references are in the [model](model.md) page.

## Static assignment

Each OD pair takes its **shortest path**, in travel time at free speed (length / speed, the slope included) or in
distance.

* With *Multi-paths*, the assignment is repeated for each share, the links loaded by the previous shares being slowed
  down by the speed / density curves.
* Forced routes replace the paths of their OD pair.

The whole demand is put on the paths at once, without time: the static assignment shows **where** people go, not when.

The **static clearance time** of a link is the time to let its assigned people through at its capacity:
`people / (flow rate × width)`. It ignores queues and interactions, so it is a lower bound.

## Dynamic assignment

The dynamic assignment is a **cell transmission model**. Each link is cut into **cells** of length
`free speed × time step`: someone walking at free speed crosses one cell per time step. A cell:

* holds at most `max density × width × length` people (connectors: unlimited);
* lets out at most `flow rate × width × time step` people per step.

At each time step:

1. people enter the network following their profile;
2. each cell sends its people to the next cell of their path, within its capacity and the space left in the next cell;
3. queues form where a cell cannot send everybody.

When people walk both ways on a link (more than 2 % in the minor direction), the two-way flow rate applies. The flow /
density curves and the stop and go cycles multiply these capacities.

The simulation stops when everybody has arrived, or when nobody has moved for a number of steps (the network is
blocked, for instance by opposite flows).

The results give, per cell, the maximum density, queue and flow, the clearance time and the time spent at each level
of service (Fruin for pedestrians, HCM for cars).

## Best modelling practices

**Link length and time step.** A link holds a whole number of cells, so its crossing time is rounded to the time step:
up to half a step of error per link.

* Avoid splitting links for no reason (the network check warns about them).
* Keep the automatic time step unless you need a finer one: a smaller step is more accurate, but the run time and the
  result files grow as 1 / step².

**Automatic time step.** The largest round step (1 s, 2 s, 5 s, 10 s, 15 s, 30 s, 1 min...) that:

* divides the profile intervals;
* is not longer than the time to cross the short links (5th percentile);
* keeps the mean rounding error under 5 %.

The log explains the value chosen.

**Automatic max simulation time.** (largest static clearance time + longest travel time + end of the profiles) × 1.5.
If people are still in the network at the end, the simulation runs again with 50 % more time (4 times at most).

**Capacity and storage.** A link passes its flow rate only if `max density × free speed ≥ 2 × flow rate` (cars:
`1 / vehicle length` per lane for the max density).

* Otherwise it passes at most `max density × free speed / 2`, and its densities alternate from one time step to the
  next.
* Example: stairs at 0.5 m/s with 3 ppl/m² pass at most 45 ppl/m/min, whatever the flow rate entered.
* The network check warns about these links: raise the max density or lower the flow rate.

**Opposite flows.** Narrow two-way links with heavy flows in both directions can block each other. The run then stops
and lists the blocked links and the OD pairs concerned.

**Connectors** should only link the OD nodes to the network. A connector is a single cell with no storage limit (it
stands for the outside), and its length is left out of path lengths and travel times.

**Unassigned demand.** OD pairs without a route and the demand from a node to itself are not assigned: the results
give their number.

# Settings

## Plugin settings

*Settings > Plugin settings...* applies to all projects:

* **Mode**: *Same as QGIS*, *Light* or *Dark* colours of the plugin window;
* **Language**: *Same as QGIS*, *English*, *Français*, *Español*, *Italiano* or *Português (Brasil)*, applied when the
  plugin restarts;
* **Layers group**: the group of the layers panel where the plugin loads its layers (`QDynaFlow` by default).

They are saved in the QGIS profile folder, so they are kept when the plugin is updated.

![Plugin settings](images/en/20_plugin_settings.png)

## Simulation settings

*Settings > Simulation settings...* sets the **node tolerance** of the scenario: link ends closer than this distance
(5 mm by default) are the same node.

The parameters of the dynamic assignment are in the Run tab (gear button).

![Simulation settings](images/en/21_simulation_settings.png)

## Network settings

*Settings > Network settings...* manages the **link types**, with a tab for cars and one for pedestrians.

* **+** adds a type:
    * *Raw new type*: the plugin defaults, with no effect of the density;
    * *Copy from type*: the default values and curves of an existing type.
* The *Default values* column sets the values given to new links of the type.
* The last column deletes a type (not the connector).
* *Apply* saves the types in the plugin settings (for new projects) and in the project, and updates its scenarios.

![Network settings](images/en/22_network_settings.png)

## Matrix settings

*Settings > Matrix settings...* sets the file format of the OD matrix and OD profiles:

* csv below a number of OD pairs (1,000 by default);
* Parquet above.

A scenario is converted the next time it is opened.

![Matrix settings](images/en/23_matrix_settings.png)

## Symbology settings

*Settings > Symbology settings...* sets:

* the scale below which links and results are labelled (1:10,000 by default);
* whether showing a layer unticks the other QDynaFlow layers of the same geometry type.

![Symbology settings](images/en/24_symbology_settings.png)

[^crs]: **CRS** (Coordinate Reference System): the system that links the coordinates of a layer to positions on the
Earth. It combines a model of the Earth (the datum) and, for a projected CRS, a projection onto a plane (see
[Spatial reference system](https://en.wikipedia.org/wiki/Spatial_reference_system) on Wikipedia). QDynaFlow measures
the lengths of the links in the units of the project CRS, so choose a *projected* CRS in metres, such as the
official CRS of your country. For example, EPSG:2154 (RGF93 / Lambert-93) in France and EPSG:27700 (OSGB36 /
British National Grid) in the United Kingdom. Avoid geographic CRSs in degrees, such as EPSG:4326 (WGS 84).
