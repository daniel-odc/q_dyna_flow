# User guide

*Plugins > QDynaFlow* opens a dock widget: the project name at the top, the **scenario list** on the
left, one **tab per step** on the right and the **log** at the bottom. Every change is saved to the
project folder at once: there is no *Save* button.

The modelling concepts (sections, connector sections, OD matrix and profiles, curves) are described in
the [model](model.md) and the [engine guide](engine_guide.md).

## Settings

*Settings > Plugin settings* sets, for every project:

* **Mode**: *Same as QGIS* (default), *Light* or *Dark*: colours of the QDynaFlow panel only (QGIS keeps
  its own theme), applied at once;
* **Language**: *Same as QGIS* (default: the language of *QGIS Settings > Options > General > Locale* if the
  plugin is translated in it, else English), *English* or *Français*. Applied at the next start of the
  plugin (QGIS restart, or *Plugin Reloader*);
* *Settings > Network settings*: the link types of each scenario type (tabs *Cars* and *Pedestrians*): the table lists
  the types and their description (the description can be changed). The **+** button adds a row where the type (a whole
  number from 1: 0 is the connector) and the description are to be set; *Raw new type* gives the new type the default
  values of the plugin and curves with a ratio of 1 everywhere (the density has no effect), *Copy from type* gives it
  the default values and the curves (static and dynamic) of the type chosen. *Apply* checks that no type and no
  description is used twice, then saves the types in the plugin settings (they are used by the new projects) and in the
  project file (`project.json` and its `curves/` folder: the types go with the project when it is copied), adds their
  curves and default values to the scenarios of the project that have the scenario type, and refreshes the tabs
  (the type lists of the Network tab...). The last column deletes a type (not the connector) once confirmed, with its
  curves and default values (also in the scenarios of the project, applied with *Apply*; the links of the network keep
  their type value). A wait box shows while the changes are saved. The *Default values* column opens the table of
  the *Add links* frame for the type of the row (the type is shown, not editable): the free speed, throughput... given
  to the links of this type, kept with *Apply* for the new scenarios and written to the scenarios of the project (the
  values of the Network tab tables when the type is chosen);
* **Layers group**: the group of the QGIS layers panel where the plugin loads its layers (`QDynaFlow` by default),
  created if it is not in the project. It has two subgroups, also created when needed: `inputs` (the network and
  OD-node layers) and `results` (the result layers, the video layer, the routes). Applies to the layers loaded from
  now on; those already on the map stay where they are.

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
            od_matrix.csv           OD matrix (or od_matrix.parquet), profiles, curves, manual paths, stop and go...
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

Scenarios are sorted by name (numbers in order: `sc_2` before `sc_10`) until you move one: right-click a scenario
and choose *Move up* or *Move down*; the order is saved in the project file (`order`), new scenarios come last and a
copy right after its source. *Add* and *Copy* open the
*New scenario* frame of the Scenario tab; *Rename*, *Remove* scenarios; the selected scenario is the one
edited by the tabs. Operations taking time (loading a project or a scenario, importing, building the
network, computing routes, loading results) show a wait box; runs show a progress box with *Cancel* (the
runs stop after the scenario running).
Drag the splitter to resize or collapse the list, or hide / show it with *View > Scenario list*; the
list is never wider than its longest scenario name.
Selecting a scenario adds its network and OD-node layers to the map (if not loaded yet), with their
own style (`.qml` next to the file, or style saved in the GeoPackage) or else the plugin styles
(`styles/network.qml`, `styles/od_nodes.qml`).
Removing a scenario deletes its folder, with its results. Copying a scenario copies its inputs, not its
results.

## Tabs

1. **Project**: name, client and description of the study; folder and CRS are shown but cannot be
   changed. Projects are created and opened from the *Project* menu:
   * *New project* closes the current project and opens a frame in this tab to choose the CRS, the name
     (the folder name by default) and the (empty) folder of the project;
   * *Open project* opens a folder with a `project.json` (a project without CRS takes the CRS of its
     layers);
2. **Scenario**: name, type and layers of the selected scenario.
   * The update button (*Change scenario name*) next to the name renames the scenario (its folder and result
     files); next to a layer (*Change source*), it replaces the layer by another layer of the project or by a
     file imported (see below).
   * Under each layer, **Checks** lists its errors (the network cannot be built: required field missing,
     values not positive, sections in several parts, duplicated OD ids, OD nodes closer than the node
     tolerance, CRS...) and warnings (duplicated section ids, sections ignored by their status, no
     connector section...). Unfolded when there are errors. When OD ids are duplicated, the *Drop duplicates*
     button (wrench icon) keeps the first node of each OD id in the layer, once confirmed (the confirmation
     lists the duplicated ids found at different locations, whose other nodes would be lost).

   *Add* or *Copy* in the scenario list opens the *New scenario* frame:
   * name, type (pedestrians, cars or abstracts: read only once created, the layers depend on it) and start:
     an empty scenario, or a copy of a scenario (inputs and settings, not its results; its type is kept);
   * the network layer (lines) and the OD-node layer (points), each:
     * a **layer of the project** (GeoPackages of the `layers` folder; the layer of the copied scenario by
       default): shared with the scenarios using it;
     * a **copy** of a layer of the project, as a new layer;
     * **imported from a file** (shapefile, GeoPackage, GeoJSON, GeoParquet...): the dialog checks the
       geometry and the CRS (reprojected in the project CRS; the project CRS is assumed when the file has
       none) and matches the fields of the file with the standard fields (by name, required fields in bold; a
       field of the file can give several standard fields). A standard field missing from the file takes
       its **default value** (pre-filled with the defaults of the scenario type, e.g. type 2; an empty cell
       leaves it empty). Untick *Keep field* to leave a standard field out of the layer, with the field of the file
       matched to it (required fields are always kept). The layer is copied to `layers/` with the standard
       fields first, the other fields of the file kept;
     * a **new empty layer** with the standard fields of the type (`templates/`), in the project CRS.

   The standard fields are those of the templates: `id`, `name`, `status`, `type`, `width`,
   `max_density`, `fr_1w`, `fr_2w`, `speed`, `area`, `pop_init`, `one_way`, `z_start`, `z_end` for
   pedestrians; `nb_lanes` and `throughput` instead of the width, densities and flow rates for cars;
   `od_id` and `name` for the OD nodes. *Create* adds the scenario and opens the Network tab.
3. **Network**: edits the network layer of the scenario (the changes are saved in the layer at once). The
   fields and their units depend on the scenario type: width (m), max density (ppl/m²), flow rates
   (ppl/m/min) and speed (m/s) for pedestrians; number of lanes, throughput per lane (veh/h/lane) and speed
   (km/h) for cars, whose sections are all one way. Results are written in the same units (densities in
   ppl/m² or veh/km/lane, flow rates in ppl/m/min or veh/h/lane). The link types (field `type`, 0 =
   connector) are listed in `LINK_TYPES` of `engine/config.py`.
   * *Zoom to current network* shows only the network of the scenario among the networks of the project
     loaded in QGIS (the others are unticked) and zooms to it;
   * The foldable box *Checks* above *Show network attributes* shows the checks of the network layer of the Scenario tab (same
     messages and colours), so they can be seen while the network is edited, and the result of *Check*. *Add links*, *Set
     properties for selected links* and *Set default for missing values* are foldable boxes too (the last one folded, with the
     number of links with missing values in its title);
   * *Check* (the `query` button, right of *Zoom to current network*): checks the network layer saved and adds the issues to the box: **errors** (red) when a required attribute is not
     filled in or when a link connected to an OD node is not a connector (type 0), **warnings** (orange) for the links split
     for no reason: the cells of a link have the length of a time step, so the shorter the links, the larger the rounding
     error; a link should end only at a crossroad (at least 3 links, connectors included, meet there; cars, whose links are
     one way: at least 3 neighbouring nodes) or where its attributes change (type, speed, width / lanes, density, flow
     rates, one way), and at the OD nodes. When there are issues the radio *Links to check* is added to *Show network
     attributes* and selected: the links with errors in red, with warnings in orange, the others thin and grey (the
     result is forgotten when the network is changed from the tab). The links are identified by their `fid` (the feature id
     of the layer: *Select by expression* `$id` in QGIS). In the attributes shown on the map, the links without value keep
     the symbology of the raw network (legend entry *No value*);
   * *Add links* (below *Show network attributes*): *Edit* (pencil), *Add* and *Save* are on the row of the table (the one of *Set properties for
     selected links*: the values of the links added): *Edit* puts the network layer in edit mode, switches
     the snapping on to the network and the OD nodes, and makes the pointer a **+** that is highlighted over the first
     or last vertex of a link and over an OD node (not over the vertices in between). *Add* (+) makes the map digitize a link:
     left click for each vertex, right click for the last one (Escape cancels the link, Backspace removes the last
     vertex); the link gets the values of the table and the next free id and stays in the edit buffer. *Save* (disk)
     saves the changes and leaves the edit mode (the snapping and the map tool are restored); it is red while changes
     are not saved, and the comment below lists them (added, deleted, modified: also when made on the canvas). The
     edit button also gives the edition up, once confirmed if changes were not saved;
   * *Set properties for selected links*: one value per field (the type chosen in its list fills the
     others with the defaults of the link type); *Apply* writes them to the links selected on the map in
     the network of the scenario, once the values to write are confirmed (empty cells: fields not changed);
   * *Set default for missing values*: the default value of each field for each link type, saved with the
     scenario (`scenario.json`, initial values `DEFAULT_VALUES` of `engine/config.py`); *Apply* sets them on
     every missing value of the network, by link type. Next to it, the number of links with a missing value
     in a mandatory field (`REQUIRED_FIELDS` of `engine/config.py`; links ignored by their status left out),
     green when there is none, red otherwise;
   * *Opposite direction* (cars scenarios only, whose links are all one way): *Generate opposite direction for
     selected links* adds, for each link selected on the map, a link with the same attribute values and all its
     vertices reversed (the layer is saved). A link that already has its opposite gets none; the id of a new link is
     the next free one (left empty if the source link has none);
   * *Show network attributes*: the network of the scenario on the map styled by one attribute (line width
     for the width, lanes and throughput, colours for the others, categories for the type; classes computed
     from the values of the layer, again after each change) or its *Raw style* (an arrow head at the end of each
     link; for cars, `styles/network_cars.qml`: a plain half arrow on the right-hand side of the direction of the link (also on the connectors and
     the links ignored by their status), and
     the link drawn slightly to the right so that the two links of a two-way road are side by side). Each link is labelled with
     its value and unit (the name of its type), when zoomed in beyond the scale set in *Settings >
     Symbology settings* (1:10000 by default). The same dialog sets whether a layer shown by the plugin unticks the
     other layers of the QDynaFlow group of the layers panel **with the same geometry type** (`untick_other_layers`, on by
     default): showing a network attribute unticks the other network layers and results lines, not the OD nodes (points);
     the layers shown by the same action stay ticked). The styles are the `styles/network_<field>.qml` files (their
     renderer, colours or sizes and number of classes, and the look of their labels, are used).

   In the tables, an empty cell is no value. The node tolerance is set in *Settings > Simulation settings*.
4. **Demand**: the OD matrix (people from each origin, in rows, to each destination, in columns), the
   profile of each OD pair and the profiles (share of the demand per interval, columns labelled with the
   interval start in minutes). The help button (?) of the OD matrix tab opens its documentation
   (`docs/help/od_matrix.md`, `_fr` in French).
   * **OD matrix**: every OD node is an origin and a destination. A blank cell is an OD pair with no record, 0 a
     record of a null demand; a value typed in a blank cell creates the record, an emptied cell deletes it. Every
     change is saved at once, as records only: `od_matrix` (columns `origin`, `destination`, `volume`) and
     `od_profiles` (columns `origin`, `destination`, `profile_id`: the pairs that do not follow profile 0). The
     files are `.csv` below a number of OD pairs and `.parquet` (written with `fastparquet`) from it on: *Settings >
     Matrix settings*, *Use CSV format under [n] OD* (1000 by default). A scenario whose files are not in the format
     its size and this setting ask for is converted when it is opened (the old files are deleted once the new ones
     are written and checked; the older csv files laid out as a grid are read and converted too).
     * *Tables from OD nodes* (shown while the matrix is empty or has no volume): blank matrix with one row
       and one column per node of the OD-node layer.
     * *Restore previous matrix*: the matrix and OD profiles as saved before the last change, one change
       back per click (the last `MATRIX_HISTORY` changes of the session, per scenario).
     * *Import matrix file* replaces the matrix with the one of a csv, xls, xlsx or dbf file
       (`MATRIX_IMPORT_FORMATS` of `engine/config.py`). A dialog shows the first rows of the file and asks its
       layout: **columns** (one row per OD pair: *Field origin*, *Field destination*, *Field volume* chosen
       among the fields of the file, e.g. `DEPUIS`, `VERS`, `MATRICE2`; guessed from `MATRIX_COLUMNS`; a
       pair given twice is summed) or **square** (first column: origins, first row: destinations, cells:
       volumes). The OD ids must be integers and the volumes positive numbers (empty cells: 0; decimal
       comma accepted). The matrix is then saved in the QDynaFlow format.
     * *Ctrl+C* copies the selected cells (tab-separated, to paste in a spreadsheet); *Ctrl+V* pastes a block
       copied from a spreadsheet from the current cell (totals left out); *Delete* sets the selected cells
       to 0.
     * *Show nodes attributes* (below the matrix): the OD-node layer on the map in its *Raw style*, or from
       the totals of the matrix: *Emissions/Attractions* (pies of the emitted and attracted shares, area
       proportional to their total), *Origins* (nodes emitting), *Destinations* (nodes attracting). Styles
       `styles/od_nodes_totals.qml`, `_origins`, `_destinations`; the totals are joined to the layer
       (fields `qdf_emitted`, `qdf_attracted`, `qdf_total`, not written in the layer; the join is removed
       with the raw style).
     * *Add nodes* (below *Show nodes attributes*): *Edit*, *Add*, *Save* and *Increment node Ids*, then *Start node:* (the
       OD id of the next node: the next free one when the edition starts). *Edit* puts the OD-node layer in edit mode with the
       same snapping and **+** pointer as the network; *Increment node Ids*, when ticked, gives each node added the start node
       id and adds one to it; *Add* (+) makes a left click on the map add a node (not ticked: the attributes table of the
       node opens, as in the QGIS tool); *Save* saves the changes and leaves the edit mode (red while they are not saved;
       the comment lists the nodes added, deleted or modified, also on the canvas). An orange box lists the OD nodes of the layer
       that are not connected to a connector section of the network.
     * *Total emitted* above the matrix: the sum of its cells, in pedestrians or cars.
     * An orange box (click it to unfold) lists the origins and destinations not in the OD-node layer, and
       those not connected to the network (no end of a connector section within the node tolerance).
     * The first column gives the total emitted by each origin and the first row the total attracted by each
       destination (blue). Editing a total scales the cells of its row or column to reach it (a row of zeros
       gets it evenly, the pair from the node to itself left out); the total turns green if it was
       decreased, red if increased.
     * Right click on an OD id: *Zoom to centroid* (the map centred on the OD node), *Add row* / *Add
       column* (a new OD id, of zeros) and *Delete row* / *Delete column* (once confirmed).
     * A large matrix (more than `MATRIX_MAX_ROWS` origins or `MATRIX_MAX_CELLS` cells) is shown as a
       window of `MATRIX_SUBSET` origins and destinations, the first ones in ascending order of OD id (also right after
       an import): type an OD id (shown from it) or ids and ranges (`12, 20-35`) in *Origins* and *Destinations*,
       then *Show*. The totals are those of the whole matrix. The OD profiles tab has its own search boxes.
   * **Profiles** (dynamic assignment only: ignore them for static assignments): how the demand of an OD pair
     is spread over time. Help: `docs/help/profiles.md`.
     * *Departures* or *Arrivals*: profiles of the departures, or of the arrivals at the destinations (each
       path then leaves earlier by its walk time: Run tab option *Profiles given as arrivals*).
     * *Departures (Arrivals) over* a duration and *Time step*, each in hours, minutes or seconds (the time step
       in the unit of the duration or a smaller one): one column per interval (`PROFILE_OPTIONS`, saved in
       `scenario.json`, `MAX_PROFILE_STEPS` intervals at most). Changing them resamples the profiles (each share
       spread evenly over its interval; demand beyond a shorter duration is lost: its profile then sums to less
       than 100 %).
     * *Add profile* of a *Profile type* (`PROFILE_TYPES` of `engine/config.py`, generators in
       `engine/profiles.py`): ASAP, uniform, exponential (decreasing) or gaussian (bell); its values can then be
       edited.
     * The table: one row per profile (its id, numbered automatically; profile 0 is always ASAP, not editable),
       the *Sum* of the row (green at 100 %, red otherwise), then the shares of the intervals, typed in %
       (20 = 20 %, 0.5 = 0.5 %). *Ctrl+C* / *Ctrl+V* copy and paste percentages (spreadsheets), *Delete* sets
       cells to 0 %. Right click on a profile id: *Set to 100 %* (scaled, same distribution), *Move up*, *Move
       down*, *Delete profile* (the OD pairs following it follow profile 0); the OD profiles follow the new ids.
     * A chart of the profiles (profile 0 left out) against the time, below a splitter, and the warnings:
       profiles used by OD pairs but not defined (red), profiles defined but used by no OD pair (orange).
   * **OD profiles** (dynamic assignment only): the profile followed by each OD pair (shape of the OD matrix),
     with the same warnings as the Profiles tab: cells edited, copied
     (*Ctrl+C*), pasted (*Ctrl+V*) or set to 0 (*Delete*); undefined profiles in red; *Restore previous OD
     profiles* undoes the last changes (10 in the session). Help: `docs/help/od_profiles.md`.
5. **Advanced modules** (menu *Advanced modules*, for specific users): each entry shows its tab when ticked (and
   hides it when unticked; the choice is kept in the plugin settings). They are hidden by default.
   * **Static behaviour**: speed / density curves (route choice, per section type);
   * **Dynamic behaviour**: flow / density curves (dynamic assignment, one table per section type);
     for the cars scenarios, ready-made curves (speed / density and flow / density, with their sources) are in
     `templates/curves/` (`cars` and `pedestrians`, each with `static` and `dynamic`): see *Cars: density curves* in `docs/model.md`;
   * **Routes** (help button: `docs/help/routes.md`): the route choice algorithm of the scenario, then *Current routes*
     (*Compute routes* runs the route choice with the algorithm chosen in the Run tab: the paths are listed and drawn in a
     temporary layer; search an OD pair, browse them with previous / next, or select a row of the table: its routes are
     drawn on the map, as in the *Routes* output of the Results tab) and *Forced routes* (paths forced through via points,
     replacing the paths of the algorithm for their OD pair: shown one by one on the map with previous / next or by clicking
     their number; origin, destination and via points picked on the map with a right-click; share in %, profile chosen
     among the profiles; warning boxes for the OD pairs whose shares do not sum to 100 %, with *Complete share on
     shortest path* to give the missing share to the algorithm, and for the paths without route). OD pairs without route (OD nodes not connected), and the demand from an OD node to
   itself (diagonal of the OD matrix), are not assigned: a warning gives their number and people (pairs
   listed in the log), the run goes on with the other pairs, and the results show *OD pairs without
   route*, *OD pairs with the same origin and destination* and *People not assigned*. It fails only when
   no pair has a route. The status messages can be selected and copied.
   * **Stop and go**: sections periodically closed (traffic lights, gates). Each rule applies to the
     sections with the given name, from *start* to *end* (minutes, `inf` = until the end): closed during
     *stop* minutes then open during *go* minutes.
6. **Run**: the parameters of the current scenario, then the runs (help button: `docs/help/run.md`).
   * **Static parameters**: *Route choice algorithm* (`config.ROUTE_ALGORITHMS`, help button on its row):
     *Shortest path* (*by travel time* or *by distance*), *Multi-paths* (*Max number of paths per OD*, the table
     following it, and the % of the demand on each path: the first x % on the shortest path, the second y % on the
     next one...; the *Sum* column is green at 100 %, red otherwise, and the *100 %* button scales the shares) or
     *Equilibrium* (not implemented yet: greyed in the list, `config.ROUTE_ALGORITHMS_UNAVAILABLE`); *Save route file*
     (`Settings.save_routes`, ticked by default): the routes file of the results, shown by the *Routes* output of the Results
     tab; above `config.ROUTES_GEOMETRY_MAX` (10,000) routes it is a table without geometry (lighter, not shown on the
     map); unticked, no file and the *Routes* output is disabled.
   * **Dynamic parameters**: *Use Stop && Go*, and the settings button (gear, *Advanced simulation settings*): *Simulation time
     step* and *Max simulation time*, each *Automatic* (ticked by default: computed at each dynamic run, see below) or set by
     hand; the *ratio* of the automatic max simulation time; levels of service, blocked after (steps), speeds and flow rates
     depending on the density, smoothing of the profiles, profiles given as arrivals, vehicle length (cars). The automatic
     *max simulation time* is (max static clearance time + longest travel time + end of the last interval of the profiles
     used) x ratio (1.5), the routes being computed first; if the network is not empty at its end, the dynamic assignment is run
     again with a time 50 % longer (4 times at most). The automatic *time step* is the largest round step (0.1 ... 60 s) that
     divides the profile interval, does not exceed the time to cross the short sections (5th percentile) and keeps the mean
     rounding error of the sections under 5 %, never shorter than 1 s (a shorter step is set by hand), with no upper limit (30
     minutes for trains across a continent), larger if the run would have more than 20 million cells x steps. The *Default* button
     next to each of the two (advanced settings, at the top) computes the automatic value now and ticks *Automatic*; the 5 % and the
     20 million are at the top of `engine/time_settings.py`. The log
     says what was computed and why; the values are kept with the scenario (shown in the advanced settings).
   * **Runs**: *Run multiple scenarios?* gives the scenario list a tick box per scenario (the buttons then
     run the ticked scenarios, else the current one, each with its own parameters, those of its
     `scenario.json`). *Run static* writes the static assignment layers, *Run dynamic* runs the static
     assignment then the dynamic one and writes all the layers. They run in the background (QGIS task manager, *Cancel* stops after
     the running scenario) and write the results to the `results` folder of the scenario (previous results of
     the scenario are replaced). The *dynamic layer* (the `_dynamic` table) holds every cell at every time
     step. The Run tab stays shown at the end of the runs.
7. **Results**: the results of the scenario selected in the scenario list. Choosing an output loads its
   layer on the map (if not loaded yet), styles it and shows it alone among the result layers:
   * **Static outputs**: *Static assignment* (people on each section, line width by class), *Static per
     direction* (one line on each side of the section, labelled with its volume) and *Static clearance time*
     (time to clear the people assigned to a section at its flow rate capacity, in classes). The **Routes**
     frame (shown by the *Routes* radio button, which hides the other outputs) shows the routes of one OD pair (search its origin and destination, or browse the OD pairs one by
     one with the previous / next buttons): red lines with an arrow head at the destination, labelled with
     the people taking each path;
   * **Dynamic outputs** (after a dynamic assignment), tab *Aggregated*: *Max density* and *Peak time
     density* (level of service colours), *Max queue*, *Max flow rate* (*Max throughput* for cars) and
     *Clearance time*, by cell. The *Animated* tab plays the density along the simulation on the map (*Video*) and
     plots the outputs of the cells selected on the map along the simulation (*Time series*). The *Dots* box of the video settings (gear; off by
     default, a setting of the scenario) adds dots moving along the links beside the colours, faster when the flow is free,
     nearly still in a jam: schematic, see the help of the dynamic outputs.

   The result layers are labelled with the value shown, below the scale of the Network tab labels (symbology
   settings). Each frame has a help button (top right) explaining its outputs.

   The frames are greyed only when the scenario has no static or dynamic results. Results written in a previous
   session are shown; if an input changed after them (the content of a file of the scenario, or the network or OD-node
   layer: the run keeps a fingerprint of its inputs in its summary, `inputs`; the video speed and rewriting a file
   without changing it do not count), a warning says they may be out of date. Results written before the fingerprint
   existed are compared by modification time: run the scenario again. The warnings of the last run (OD pairs without route, network blocked by
   opposite flows, run failed: the results are those of the run before) are shown in the frame concerned.

## Log

The log console at the bottom of the dock widget (button at its top right to clear it) and the *QDynaFlow* tab
of the QGIS *Log Messages* panel show the messages of the engine (layers read, clearance times, errors) and the
feedback of the actions made in the tabs (cells pasted, profile added, links updated, runs started...), instead of
messages in the frames; warnings are orange and errors red.

## Tips

* The time step sets the cell length (`free speed × time step`; automatic by default, see the Run tab): smaller steps give finer results but
  longer runs, and counter flows are more likely to block (a blocked network has no
  clearance time).
* A scenario can be run without the interface: see the [engine guide](engine_guide.md).
