# Changelog

One section per working day, the latest first.

## 16/12/2026

- Version 1.0.2 (`metadata.txt`). Start-up check of the libraries (`dependencies.py`): a user of QGIS 3.44.9, installed over QGIS 3.40.5, got a Python error when QGIS loaded the plugin (`cannot import name '_promote' from 'scipy.spatial.transform._rotation'`: a compiled `_rotation` module of the old scipy was left next to the new `_rotation.py` and loaded first). The check only looked the libraries up; `dependencies.broken()` now also imports them (and `scipy.sparse.csgraph`, `scipy.spatial`, `scipy.interpolate`): if one fails, the plugin loads as the button of the missing libraries, which names the damaged ones, gives the errors and advises reinstalling QGIS in a new folder. Test `test_all_import_in_qgis_and_a_broken_one_reported`.
- Plugin panel: opening it made the QGIS window larger than a laptop screen. A tab widget is at least as large as its largest tab, shown or not (Stop and go 963 x 786, Results 544 x 851 px), so the panel could not shrink below about 1320 x 1230 px. Each tab is now in a scroll area (`q_dyna_flow_code.UiLogic.build_ui`): it fills the panel as before when there is room and scrolls otherwise; minimum size of the panel about 460 x 380 px. The footer disclaimer wraps (on one line it set a minimum width of 733 px).

## 15/12/2026

- Version 1.0.1: the QGIS repository security scan (Bandit) blocked 1.0 for two SHA1 hashes (`engine/od_files.py`, `engine/scenario.py`); they only detect changed input files, now created with `usedforsecurity=False` (same values, so saved stamps stay valid).
- Version 1.0, no longer experimental (shown to every QGIS user): the version shown in the plugin footer is read from `metadata.txt` (one place to change it). Linux / macOS: removed the user name taken from a Windows path in `ui_config.py` (it raised an error at start-up on other systems) and the hard-coded project folder of the debugging start-up (now the `QDYNAFLOW_STARTUP_PROJECT` environment variable); checked that every file the plugin opens is referenced with the exact case of its name (Linux is case-sensitive).
- Publication on the QGIS plugin repository: licence GNU GPL v2 or later (`LICENSE`, README); `metadata.txt` rewritten (description, about, tags, homepage on the documentation site, changelog, experimental); `dependencies.py`: if a library the engine needs is missing (Linux, macOS), the plugin loads as a button that names it and explains how to install it, instead of a Python error (translated, test added); `make_package.py` builds the zip to upload (`dist/`, 0.8 MB) and checks it. Dev guide: *Publishing*.
- User guides (EN, FR, ES, IT, PT), *Quickstart overview*: the "video to come" note is replaced by the quickstart video on YouTube (thumbnail linking to it). The translated guides open it with the subtitles of their language; the subtitle files are in `docs/video/`.
- User guide, *Network edition*: the standard fields are a table (type, scenario type, description, required), the link types are listed by scenario type; same section in the French, Spanish, Italian and Portuguese guides.
- Video layer (Results tab, *Animated*): with the dots ticked, the legend of the Layers panel listed every level of service three times (one category per state of the flows: direction 1, 2, both). The legend order is now set before the renderer (`qgis_layers.style_los_or_empty`), so the panel lists A to Q once, then *Nobody*; test `test_legend_lists_each_level_once`. The user guide test now expects the Portuguese guide.
- Help pages (? buttons) in Spanish, Italian and Brazilian Portuguese: the 14 pages of `docs/help/` translated (`<topic>_es.md`, `_it.md`, `_pt.md`), with the names of the interface in each language; `help_dialog.help_text` picks them by the plugin language.
- User guide in Spanish (`docs/user_guide_es.md`), Italian (`user_guide_it.md`) and Brazilian Portuguese (`user_guide_pt.md`), with the screenshots of each language and a CRS footnote linking a Wikipedia page in that language. Every guide links the other four; the home page lists them; the side menu of the site gives its title and home link in the language of the page.
- Stop and go tab: the cycle units (*minutes*, *seconds*) are translated (they were passed to `tr()` as variables, so never extracted: now `QT_TR_NOOP`), in the unit list, the cycles table, the duration label and the time axis of the phasing. The labels and the column headers of the cycles are capitalized (*Unit*, *Name*, *Start time*, *Duration (unit)*, *End time*), as everywhere else; translations updated in the four languages, screenshots regenerated.
- Translations: the interface is translated to Brazilian Portuguese (`i18n/q_dyna_flow_pt.ts`), Spanish (`_es`) and Italian (`_it`), every text (1017). `pt` is the code of the QGIS locale `pt_BR` (first two letters); *Plugin settings > Language* shows it as *Português (Brasil)* (`plugin_settings.LANGUAGE_NAMES`). The help pages and the user guide stay in English for these languages. Terms: section = tramo / tratta / trecho, link = enlace / arco / link, flow rate = caudal / flusso / vazão, Run tab = Cálculo / Calcolo / Cálculo.
- Screenshots regenerated in English and French, and added in Portuguese, Spanish and Italian (`docs/images/<language>/`).
- Scenario types: *Abstracts* is no longer offered in the *New scenario* frame (`cfg.UI_SCENARIO_TYPES`: pedestrians, cars); the type stays in the engine (`cfg.SCENARIO_TYPES`), and its radio button only shows to copy an existing abstract scenario.
- Network checks: the warning *N sections share their id with another one* is removed (the sections are identified by their `fid`). The two section errors of `Network.from_layer` (type not an integer, value not positive) and the U-turn warning of the Routes tab now name the section by its `fid` (they gave the `id` field, or the row in the network). French translation updated.
- Animated results: a new scenario has the *Dots* of the video settings ticked (`video_dots=True` in a new `Scenario`); saved scenarios keep their value.
- Raw style of the pedestrian networks (`styles/network.qml`, renamed `styles/network_pedestrians.qml`; style key `network_pedestrians` in `ui_config.styles`): the default rule is split into *Two way* (the default: a dot at each end of the link) and *One way* (active, non-connector links with `one_way` not empty once trimmed, as the engine reads it: an arrow at the end), next to *Connectors*, *Ignored (status)* and *One way ignored (status)*; the cars keep `styles/network_cars.qml`. The style of the scenario type is given by `ui_config.network_style`, now also used by the Demand tab (*Add nodes* showed the network of a cars scenario with the pedestrian style). Tests in `tests/test_layers.py`.

## 14/12/2026

- User guides: the CRS footnote defines the CRS (datum and projection), links to Wikipedia (English and French pages) and gives the official CRS of France (EPSG:2154) and the United Kingdom (EPSG:27700); French guide: list items no longer end with a semicolon.
- Documentation site: a link to the home page (*Home page* / *Page d'accueil*) at the bottom of the section menu.
- User guides (English and French) made less compact: menu entries, options and steps on their own lines or in lists, sub-sections for the demand and results; footnote explaining the CRS (SCR in French).
- Documentation site: a menu of the sections of each page (h1 and h2 headings), fixed on the left on wide screens and folded at the top otherwise, with the section read highlighted (`docs/_includes/head-custom.html`, included by the theme; the home page, with few headings, has none).
- Screenshots made again (`docs/make_screenshots.py`): the project of the images has only the scenario shown, its Project tab is shown first without scenario (as just created), and the tabs of the advanced modules are hidden except in their own images.
- Documentation site on its own domain, https://qdynaflow.doc.opendc.app/ (`ui_config.docs_url`, opened by *Help > User guide*); `docs/_config.yml` gives the site its title (QDynaFlow) and description and leaves `make_screenshots.py` out of it.
- Home page of the documentation site (`docs/index.md`): links to the user guides (English, French), the model and the engine guide.
- Documentation on GitHub Pages (`docs/` folder, https://daniel-odc.github.io/q_dyna_flow/): *Help > User guide* opens the web page of the guide in the language of the plugin (`ui_config.docs_url`, `help_dialog.user_guide_url`) instead of the local Markdown file.
- *Help > User guide* opens the guide in the language of the plugin (`docs/user_guide_<language>.md`, else the English one: `help_dialog.user_guide_path`).
- French user guide (`docs/user_guide_fr.md`, screenshots of `docs/images/fr`, wording of the French interface); the two guides link to each other; the section *Demand settings* of the English guide renamed *Matrix settings* (the menu entry).
- User guide (`docs/user_guide.md`) rewritten: introduction, quickstart (video to come), main features (project, scenarios, network, demand, runs, results), advanced modules, how it really works (static and dynamic assignment, best modelling practices), settings; screenshots of `docs/images/en` added; outdated parts updated (stop and go cycles, scenario types), developer details left to the help pages and the dev guide.
- Network check (Network tab, *Check*): new warning for the links whose flow rate the dynamic assignment cannot reach, max density x free speed less than twice the flow rate (pedestrians: the larger of the one-way and two-way rates; cars: max density 1 / vehicle length per lane; connectors not checked). A cell accepts only its spare space at the start of a step, so such links pass at most max density x free speed / 2 and their populations alternate from a cell and a time step to the next (e.g. `my_project/sc1`, stairs fid 5: 3 ppl/sqm x 0.5 m/s, 66 ppl/m/min entered, 45 passed; 16.5 / 6 people per cell carried downstream). `checks.unreachable_flow_rate`, `check_network_links(..., vehicle_length)`; documented in `model.md` and the user guide. Test: `test_unreachable_flow_rate_check`. On the test models: sc1 fid 5, `sc03_cars_from OTO` 182 links (e.g. 50 km/h with 4200 veh/h/lane).
- Fix: *Project > New project* raised an `AttributeError` in the Stop and go tab (warnings of the plan checked with no scenario); the warnings are now hidden when there is no scenario. Test: `test_stop_and_go_tab_without_scenario` (`tests/test_demand_ui.py`).
- French translation: the outputs of the time series (Results tab, *Animated*: density, queue, population, flow rate, speed and their directions) were not translated (labels of `SERIES_OUTPUTS` now marked with `QT_TR_NOOP`); *Use Stop && Go* (Run tab) is *Utiliser le Stop && Go*. 1016 / 1017 texts translated (left: `HH:mm:ss`).
- Screenshots of the user interface in English and French (`docs/images/en`, `docs/images/fr`: the plugin panel for each tab and outputs of the Results tab, the settings dialogs, and the map apart where it shows something: network, routes, results), made by `docs/make_screenshots.py` (see the dev guide, *Screenshots*).
- Routes tab: the previous / next OD pair buttons are greyed until the routes are computed, with the tooltip *Compute the routes first (Compute routes).* (`PairBrowser.reset(reason)`; the Results tab keeps *No OD pair with a route.*).
- Routes of an OD pair (Routes tab and *Routes* output of the Results tab): the map moves to them only if they are not all in view, the zoom of the user is kept otherwise (`qgis_layers.ensure_visible`, also used for the forced paths; the Results tab never moved the map before). Tests: `tests/test_layers.py` (`EnsureVisibleTest`, `PairBrowserTest`).

## 08/12/2026

- Faster scenario selection and run end, measured with the whole plugin (headless QGIS, `sc03_cars_from OTO`: 14 s to select the scenario, now 3 s): `qgis_layers.count_missing` (links with missing values, called 3 times when a scenario is selected) filters with a QGIS expression instead of looping over the 97,000 features in Python (8.4 s -> 0.2 s); `read_layer` keeps the layers up to `network.CACHED_ROWS` features (600,000) instead of the last 4 (opening a project reads the layers of all its scenarios, which evicted the one selected later); `od_files.content_hash` is kept while the files do not change (the *out of date* check of the Results tab read the 10 MB matrix at each refresh). The Routes tab listed all the paths of a run in its table after the run (2.8 million rows: about 4 minutes): it lists the first `cfg.ROUTES_TABLE_MAX` (10,000) and says so. Test: `tests/test_layers.py` (new).
- Run tab: *Save route file* under the route choice algorithm (`Settings.save_routes`, per scenario, ticked by default, not an input of the run: the results do not become out of date). Unticked, the run writes no routes file (the old one is removed with the other results) and the *Routes* output of the Results tab is disabled. Above `cfg.ROUTES_GEOMETRY_MAX` (10,000) routes the file is a table without geometry (`Routes.to_layer(geometry=False)`: origin, destination, demand, share, profile, length, travel time per path): on `sc03_cars_from OTO` the 3.4 GB file (2.8 M routes, 177 s to write and 74 s to build) becomes a small one; the Results tab reads the geometry type of the file (`_routes_drawable`) and disables *Routes* with an explanation, and no longer reads the OD pairs of such a file when the scenario is selected. Test: `ProjectTest.test_routes_file_optional_and_lighter_above_the_limit`.
- Faster route choice for large models (`sc03_cars_from OTO`: 2.8 million OD pairs, about 30 minutes before; now about 90 s for the paths and 70 s for the routes layer): no Python loop or object per path any more. `Network.iter_shortest_paths` runs the shortest path trees a few origins at a time and follows them backwards from all the destinations of an origin at once (NumPy); the route algorithms receive and return arrays (`route_algorithms.PathArrays`: pair, share, number of sections, sections, directions; `run(algorithm, network, volumes, origins, destinations, ...)`); paths found by several iterations of the multi-paths are merged by a hash of their sections. `Routes` keeps the sections and directions of the paths as flat arrays (`route_counts`, `route_sections`, `route_directions`, `PathTable`; `Routes.paths` has no list columns and no `nodes` column any more: `Routes.section_lists()` gives the lists), the static assignment, the lengths and the times are `bincount`s per group of paths, and `to_layer` builds the lines from the coordinates of the sections. `Demand.od_pairs` and `same_od` no longer stack the whole matrix. The paths are identical to the previous ones (checked on 27 000 paths of the model). Tests: `RoutesTest` (routes layer, merged iterations).
- Faster scenario selection: `read_layer` keeps the last 4 layers read in memory until their files change (reading the 32 MB network of `sc03_cars_from OTO` took 2.5 s, and the engine, the Scenario tab, the Demand tab and the Network tab each read it again; now once). Test: `ReadLayerTest`.
- Demand tab: the *OD profiles* tab has its own *Origins* / *Destinations* search boxes, like the *OD matrix* (`OdProfilesEditor`: `_choose_shown`, `_show_subset`; it no longer follows the subset of the matrix); the window of a large matrix, in both tabs, is the first 100 x 100 ids in ascending order (`default_window`, `choose_ids` sorts too), also after a matrix file is imported (the widget is reset to it). Test: `tests/test_demand_ui.py`.
- Results tab: *Clear* (brush) and the closing of the plugin also remove the stop signs layer (`StopSigns.clear`).
- Scenario tab: the layer name suggested for a copy, an import or a new layer is the text of the box, editable in place (it followed the scenario name as a grey placeholder before); it follows the scenario name until the user edits it, and an erased box gives the default name (`LayerChoice.set_stem`).
- Run tab: *Run dynamic* is greyed (tooltip: the scenarios and their OD pairs) when a scenario to run has more than `cfg.DYNAMIC_MAX_OD` (1000) OD pairs with a demand (`Demand.n_pairs`; the pair from a node to itself left out); the limit is checked again when the button is pressed with several scenarios ticked. Temporary: the dynamic assignment of large models will be worked on.
- OD matrix and OD profiles for large models (`engine/od_files.py`): sparse files of records, `od_matrix` (`origin`, `destination`, `volume`) and `od_profiles` (`origin`, `destination`, `profile_id`, the pairs that do not follow profile 0; the zero pairs are not written), `.csv` below *Use CSV format under [n] OD* (number of OD pairs of the matrix, 1000 by default, *Settings > Matrix settings*, `matrix_settings.py`) and `.parquet` (`fastparquet`: pyarrow does not work in QGIS 3.34 and 3.44) from it on. `Scenario.load` converts the files that are not in the format wanted (the older csv grids too: the new files are written and checked before the old ones are deleted; a failure keeps them and logs a warning), `Scenario.save` writes the format wanted. Demand tab: every OD node is an origin and a destination (`Demand.od_nodes` expands the matrix, `fit_to_nodes`); a blank cell has no record (NaN), 0 is a record of a null demand, typing in a blank cell creates the record, emptying or *Delete* removes it (paste too); *Tables from OD nodes* gives a blank matrix; an imported matrix drops its zeros. The fingerprint of a run hashes the records, not the bytes: converting the files does not make the results out of date (the results of the runs before this version are shown out of date once). Tests: `tests/test_od_files.py`.
- The plugin is called QDynaFlow everywhere (code, texts, documentation, translations, styles, icon); the folder and module names (`q_dyna_flow`) are unchanged.
- The import of projects from the older versions is no longer part of the plugin: no menu entry *Import a project*, no `Project.from_*_folder`, no `read_*_scenario` in `engine`; the command line `python -m q_dyna_flow.engine` takes project folders. The reader module, its validation scenarios and its test are no longer tracked by Git (they stay in the working copy only). French translation updated (987 of 988 texts).

## 23/11/2026

- Video: the *Dots* box is in the video settings (gear), no longer next to the controls (`VideoSettings.checkDots`, `video_dots`; `TabResults._restyle_video` draws the video again once the settings are accepted). The stop signs and the layer of the stop and go sections vanished from the map once *Untick the other QDynaFlow layers* was on again: showing the OD nodes (points) or the network (lines) unticked them, and the signs were never ticked again. The overlays carry the custom property `ql.OVERLAY`, which `untick_others` respects; `StopSigns.show` makes its layer visible once, and hides the signs of another scenario.
- Results tab, video: optional moving dots (*Dots* box, setting `video_dots` of the scenario, not an input of a run). Native symbology, no Python call per cell beyond the one of the colour: the expression `qdf_video_level` returns the level + 10 x the state of the flows (1: direction 1, 2: direction 2, 3: both; the cars: 1) and each category of the renderer (`ql.style_los_or_empty(..., dots)`) holds the dotted line(s) of its state, offset 1.5 mm to the right (left for direction 2) of the link, with a dash pattern offset = `(@qdf_dots_t x speed of the level) % spacing` (QGIS has no `fmod`: an invalid expression is ignored without a message and the dots stayed still; the test checks the offsets), `@qdf_dots_t` being a layer variable set to the frame number at each step (layer variables hold scalars only: a list does not work in the symbology; the data-defined *dash pattern offset* of QGIS follows). The legend keeps one entry per level (`legend/node-order`). The pedestrians' states read `pop_d1` and `pop_d2` of the dynamic table. Parameters at the top of the block in `qgis_layers.py` (`DOTS_*`); test in `tests/test_video_dots.py`.
- Advanced run settings: *Simulation time step* and *Max simulation time* at the top, each with a *Default* button (`refresh-50.png`: computes the automatic value now from the routes and the profiles, and ticks *Automatic*); the durations are `H:mm:ss` line edits (hours without limit: a 30 minute time step for trains, simulations of days; `run_settings.format_duration` / `parse_duration`). `engine/time_settings.py`: the global parameters are at its top, the error is 5 % (was 3 %), the automatic step is never below `MIN_AUTOMATIC_STEP` (1 s; by hand 0.1 s) and `ROUND_STEPS` go up to a day, the max simulation time has no cap (24 h) either.
- Run tab, *Dynamic parameters*: only *Use Stop && Go* stays; the time step and the max simulation time are in the advanced settings, each *Automatic* or set by hand (`Settings.auto_time_step`, `auto_simulation_time`, `simulation_time_ratio`; new scenarios and those saved before are automatic, `Settings()` of the API is not). `engine/time_settings.py`: max simulation time = (max static clearance time + longest travel time + end of the last interval of the profiles used (+ the walk-time offset of arrivals)) x ratio (1.5), computed after the routes in `Results.run_dynamic`, and raised by 50 % (4 times) if the network is not empty at its end; time step = the largest round step (0.1 ... 60 s) dividing the profile interval, not longer than the 5th percentile of the crossing times of the sections used (nor shorter than needed: mean rounding error of the sections under 3 %), taken larger while the cells x steps are above 20 million. The values computed are kept in the scenario (written with the results: `Scenario.save_file`) and are not inputs of a run in the fingerprint when automatic.
- Layer checks: the sections are identified by their `fid` in every message of `check_input_network` too; a status is information (`checks.INFO`, text without colour, not counted in the title of the box) except when every section has one (warning); `IssuesPanel` keeps its content in one child widget (a `QgsCollapsibleGroupBox` shows all its direct children when it is unfolded, which showed the hidden fix button), and so does the *Add nodes* box (`widgetAddNodes`: the box of the OD nodes not connected showed "0 OD node(s)" when unfolded). The footer shows `ui_config.footer['disclaimer']` (`footerDisclaimer`).
- Foldable boxes start closed (`setSaveCollapsedState(False)`: QGIS otherwise remembers the fold state of a box by its object name in its settings); the *Checks* boxes open on their own only when *Check* is pressed; *Opposite direction* is a foldable box; Demand tab: *Show nodes attributes* has a limited height, a bottom spacer pushes everything up while *Demand management* is closed (the matrix takes the free height when it is open); the status warning of the layer checks says what a status is (sections ignored by the simulation) and lists the fid of the sections concerned (`read_layer(..., fid=True)` in the Scenario tab).
- Foldable boxes (`QgsCollapsibleGroupBox`, declared in the .ui files): Network tab *Add links*, *Set properties for selected links* and *Set default for missing values* (folded by default; the count of links with missing values is in its title, coloured by `ui_utils.set_box_status`); Demand tab *Add nodes*, and the new *Demand management* box holding the *OD matrix*, *Profiles* and *OD profiles* tabs. The list of issues is one shared widget, `issues_panel.IssuesPanel` (title coloured red / orange / green, text coloured by level, unfolded if there are errors): the Scenario tab uses it for the network and OD-node layers, and the Network tab shows the same checks (`TabScenario.layer_issues`, kept until the file changes) above *Show network attributes*, followed by those of the *Check* button, so the issues can be seen while the network is edited.
- *Untick the other QDynaFlow layers* (`ql.untick_others`): only the layers of the group with the same geometry type as the layer shown are unticked (lines with lines, points with points), so the OD nodes stay on the map when a network attribute is shown.
- Network checks name the links by their `fid` (not their `id` field). Attributes shown on the map: the links without value (NULL: a graduated class has no range for it, a categorized one no category) keep the raw network symbology: after the classes are computed, the renderer is converted to a rule based one (`QgsRuleBasedRenderer.convertFromRenderer`) with an ELSE rule, *No value*, holding the rules of the raw style (`ql.apply_attribute_style(..., base_style)`, `_with_raw_fallback`); the .qml files themselves are unchanged (their classes are computed from the layer).
- Network tab, *Check* button (`query-50.png`, right of *Zoom to current network*): `checks.check_network_links` (engine, tested) returns (level, message, feature ids): errors for the required attributes not filled in and for the links touching an OD node that are not connectors, warnings for the links split for no reason (a node that is neither an OD node nor a crossroad (3 links; cars: 3 neighbouring nodes, the links are one way) where two links have the same attributes, `COMPARED_FIELDS`). The tab lists them in a foldable `QgsCollapsibleGroupBox` above *Show network attributes* and adds the radio *Links to check* (`ql.style_links_to_check`: rule based renderer on `$id`, red / orange / grey). The *Generate opposite direction* button has `opposite-arrows-50.png`.
- *Network settings* fixes: the default values set for a type are written to the `link_defaults` of the scenarios of the project too (the Network tab tables read those, so they did not follow); *Apply* on the left and *Cancel* on the right edge of the dialog; the *Ok* buttons of the dialogs show `apply-67.png` (`ui_utils.cancel_icons` handles Cancel and Ok).
- *Network settings*: narrower *Apply* / *Cancel* buttons with a spacer between them; *Default values* column (`settings-50.png`): `DefaultsDialog` shows the table of the *Add links* frame (type read only, fields with a default value) for the type of the row, saved in the `defaults` of the configuration (`link_types.add_to_config(..., defaults)`, `add_to_scenario(..., values)`).
- *Network settings*: *Apply* shows a wait box and is quicker (7 scenarios were saved entirely, OD matrices included, 4.6 s: only the scenario file and the curves are written now, `Scenario.save(curves_only=True)`, 0.5 s); a *Delete* column (`remove-48.png`) deletes a type and its curves and defaults, once confirmed, in the templates (user, project) and the scenarios (`link_types.remove_from_templates`, `remove_from_scenario`; the plugin types deleted are listed in `removed` of the configuration); the *Cancel* buttons (buttons and dialog button boxes) show `cancel-50.png` instead of their text (`ui_utils.cancel_icons`, called by `TabBase` and the dialogs).
- Settings > *Network settings* (`network_settings.py`, `engine/link_types.py`): the link types of cars and pedestrians are configurable. They were defined in `config.LINK_TYPES` and `config.DEFAULT_VALUES`, in the template curves (`templates/curves/<type>/static|dynamic`), in the `link_defaults` of each scenario and in the Network tab combos; the plugin values stay the base, the types added are saved in the user folder (`link_types.json` and `curves/` in `<QGIS profile>/q_dyna_flow/`, for the new projects) and in the project (`link_types` of `project.json` and its `curves/` folder). Rows: type (new rows only) and description; *+* adds a row, raw (ratio 1 everywhere, defaults of the default link type) or copied from a type; *Apply* checks the duplicates, writes the template curves, adds the curves and defaults to the scenarios of the project and refreshes the tabs. `curves.template_folder` looks in the project, then the user folder, then the plugin; `Scenario`, `cars_type_values`, the layer import and `ui_config.link_types` read the types through `link_types`.
- *Add links* / *Add nodes*, second pass: Network: *Edit*, *Add*, *Save* and the table on one row, *Name* and *Initial population* swapped in the tables of the fields; Demand: *Edit*, *Add*, *Save*, *Increment node Ids* then *Start node:* (right aligned); a node is added by a left click; the comment follows the edits made on the canvas too (added / deleted / modified, from the edit buffer: `EditSession.summary`); the save button is red while changes are not saved; the *Apply* buttons (Network properties and defaults, Scenario rename and layer update) have the `apply-67.png` icon instead of their text.
- Network tab, frame *Add links*, and Demand tab, frame *Add nodes* (`edit_tools.py`, shared): *Edit* puts the layer in edit mode, snaps on the network and the OD nodes (`EditSession`: project snapping configuration, restored afterwards) and activates `DigitizeTool`, a map tool with a **+** pointer highlighted over the first or last vertex of a link and over an OD node, not over the vertices in between; Network: the table of *Set properties for selected links* (same builder, `_build_properties_table`) gives the values of the links added, *Add* digitizes a link (left click: vertices, right click: last vertex, Escape, Backspace), *Save* commits and leaves the edit mode; Demand: *Start node*, *Increment node Ids*, *Add* (right click adds a node, with the next id or the QGIS attributes form), *Save*, and a warning box for the OD nodes not connected to a network connector (`checks.unconnected_od_ids`).
- The tab folders are in `modules/` (`modules/project/`... `modules/results/`, `modules/stop_and_go/`), apart from `templates/`, `styles/`, `icons/`, `docs/`; `engine/` (no Qt) stays at the root.
- Code reorganisation: one folder per tab, like `stop_and_go/` (`project/`, `scenario/`, `network/`, `demand/`, `behaviour/`, `routes/`, `run/`, `results/`): `tab.py`, `tab_<name>.ui` and the widgets and dialogs of the tab with their .ui (`TabBase` finds the .ui next to the class; `tab_00_base.py` is `tab_base.py`; the widgets shared by several tabs stay at the root, `ui/` keeps the .ui of the shared dialogs); `zDeclarations.py` is `ui_config.py` (alias `uicfg`) and uses the names of `engine/config.py` (fields, and new keys of the summary of a run `cfg.s_*`).
- Header on one row: icon of the scenario type, scenario name, project name, project folder (small, grey, wraps); all the video settings are settings of the scenario (`video_speed`, `video_start_time`, `video_label_position`; the user settings of the project no longer have them, none is an input of a run); Results tab, cars scenarios: no *Static per direction* output and no per-direction output in the time series (one way links).
- Window: the icon of the plugin next to its name (custom title bar with the float and close buttons); header: project name, its folder small and grey, and the current scenario with the icon of its type (`car.png`, `pedestrian.png`) on every tab; the video speed is a setting of the scenario (`Settings.video_speed`, not an input of a run); Symbology settings: *Untick the other QDynaFlow layers when a layer is shown* (`untick_other_layers`; `qgis_layers.showing()` groups the layers shown by one action, overlays use `exclusive=False`); results out of date warning: the run keeps the fingerprint of its inputs (hash of the input files without the video speed, state of the layers) instead of comparing modification times, which every save of the scenario changed; cars curves checked: the highway loses more speed than the local road at the same density (test).

## 20/11/2026

- Demand tab: when an OD profile is changed, the profile of the forced routes (Routes tab) of that OD pair follows it (`tab_04_demand._sync_forced_profiles`).
- Stop and go, fourth pass: the eye tick box is on the row of the id (text in its tooltip); the circles and ids on the map have the colour of their cycle (also shown in the table of cycles); a phasing row can be go / stop / go as well as stop / go / stop (right-click, column `inverted` of `stop_and_go_phasing.csv`); Run tab: the by time / by distance radio buttons are on the row of the route choice algorithm.
- Stop and go, third pass: frame *Stop and go links* (id row and the tick box *Show stop and go sections*, with the `eye-50.png` icon: the network layer filtered on `stop_and_go_id`, styled by `styles/stop_and_go.qml`, a circle at the middle of each section with its id); cycles are removed by right-click (*Remove cycle*) instead of a button column; layers derived from an input file (`qgis_layers.DERIVED`) are ignored when looking for the layer of a file. Checked on `sc04_cars_small`: the cycle *Soufflot* (ids F10-F12) ends at 600 s and *Luco* (F1, F2) goes on, in the rules and in the simulation.
- Stop and go, second pass: cycles frame (unit before name, seconds by default, start time, duration, end time and the `+` button on one row; as narrow as needed), editable table of cycles with a remove button on each row; `+` icon instead of *Add links to the cycle*, label *Link:*; warning when the plan is not consistent (an id in several cycles running at the same time, an id no link has); icon in the right-click menu of the phasing; Run tab, *Dynamic parameters*: tick box *Use Stop & Go* (setting `use_stop_and_go`); animation: a stop sign (`stop-signage-40.png`) at the middle of the closed sections, removed during the go time (`stop_and_go/animation.py`).
- Stop and go tab redesigned and isolated in the folder `stop_and_go/` (see its README): field `stop_and_go_id` added to the
  network layer (*Set id to selected links*, only when the feature is used); cycles (name, unit minutes / seconds, start
  time, duration, end time or until the end of the simulation); phasing table with a green / red rectangle per id, moved
  and resized with the mouse; plan saved in `stop_and_go_cycles.csv` and `stop_and_go_phasing.csv`. The older rules by
  section name still work (warning and *Remove them* button). Help pages `stop_and_go` (EN / FR).
- Push buttons are as narrow as their text needs (tabs and editors: `ui_utils.shrink_buttons`); *Show route(s) for:* on the
  row of the OD pair boxes; the share of a forced path is shown as `70%` once edited.
- Routes tab, second pass: the frames can be resized (splitter and spacer); *Show route(s) for:* before the OD pair search;
  *Compute routes* has the `run-50.png` icon (so have the Run tab buttons); what an action shows on the map is always loaded
  and ticked, with its groups (`qgis_layers.make_visible`: OD pair routes, forced paths, network and OD-node attributes,
  results). Forced routes: icons in the right-click menu (`odc-stormy-favicon.png`, `remove-48.png`, `move-up-row-50.png`);
  column *Demand* (OD matrix, read only; right-click *Update demand* makes it editable once and updates the OD matrix);
  shares as `70%`; via points shown as `lat, lng` (WGS84; the points are kept in the CRS of the network and not changed
  unless their text is edited); a click on a path shows its route and the other routes of its OD pair (50 % transparent,
  labelled with their share, with the shortest path for the share missing when it is completed by the algorithm); a
  warning box and, when a via point is picked, a message box when the via points make a path go back through a section
  (U-turn, not allowed by the simulation). Run tab, *Static parameters*: tick box *Use forced routes* (shown when there
  are forced paths; setting `use_forced_routes` of the scenario, ticked by default).
- Routes tab: the route choice algorithm label follows the Run tab; help button; *Pick via points on the map* button removed
  (the picking is a right-click action of the forced paths); frame *Current routes* with the OD pair browser of the Results
  tab (`pair_browser.py`, now shared); frame *Forced routes*: previous / next and numbered rows show a forced path on the map
  (origin, destination, via points with their order, route: `styles/manual_path.qml`, `manual_route.qml`), share in %, profile
  list, right-click *Pick on map* (origin, destination, via), *Delete via points*, *Re-order via points*; warnings for the OD
  pairs whose shares do not sum to 100 % (tick box *Complete share on shortest path*: the missing share takes the paths of the
  algorithm; column `complete` of `manual_paths.csv`) and for the paths without route. Engine: `Routes.manual_routes`,
  `Routes.route_line`, `Scenario.manual_routes`.
- Selecting a scenario with results (Results tab on *Animated*) took about 4 s: the dynamic table (450 000 rows) was read
  whole by GDAL (3.4 s). Now the slider range comes from the summary of the run (`n_steps`, added to the summary; read
  once from the table for older results), the video reads the columns it needs (cell, time, density, population: 1 s, when
  the video is used) and the other columns (the chart) when asked.
- The dynamic table is not read when a scenario is selected (nor when a project is loaded): only by an action of the *Animated*
  tab (play, previous / next, slider, chart); it is released from the memory when another scenario is selected.
- QGIS 3.44.15 (Windows): GDAL cannot write Parquet files ("Couldn't serialize thrift", also with `ogr2ogr`). The results are
  then written as GeoPackage files (`<scenario>_<kind>.gpkg`), the plugin reads either. Plugin tested on 3.34.12 (engine),
  3.40.4 and 3.44.15 (README, *QGIS versions*); `qgisMinimumVersion` is 3.34.
- Scenario list: right-click a scenario to *Move up* / *Move down* in the list; the order is saved in the project file
  (`order`, new scenarios last, a copy next to its source). By default the list is still sorted by name. The right
  button does not select the scenario (the current one stays).

## 19/11/2026

- Cars, dynamic curves: one file `flow_density.csv` with one column per road type (no opposite flow between cars), instead
  one file per type with two identical columns. The Dynamic behaviour tab of a cars scenario looks like the static one
  (chart with one curve per road type, table with one column per type, no section type buttons). Scenarios saved with
  the older files (`flow_density_type_<type>.csv`) are read and written again in the new format. Templates:
  `templates/curves/cars/dynamic/flow_density.csv` (and `flow_density_greenshields.csv`). Pedestrians unchanged.
- Static / Dynamic behaviour: the tables are locked (the values can be edited, copied and pasted; no more add / remove row,
  column or curve): the curves are loaded with *Default* and *Import...* (several files at once for the dynamic ones, the
  section type being read in the name `flow_density_type_<type>.csv`). A click on the first cell selects the table. The
  section types are radio buttons (those of the network and of the curves; greyed without curve). Cars: no opposite flow,
  so one *Factor* column and one curve (the files keep two identical share columns, 0 and 1).
- Closing the plugin panel (or unloading the plugin) stops the video and removes its time label from the map canvas.
- Templates of the curves in `templates/curves/<cars|pedestrians>/<static|dynamic>` (the pedestrian ones: those of the
  `Triangle de Bellesmes` test project).
- Static and Dynamic behaviour tabs redone: *Default* (template of the scenario type), *Import...*, *Export...* and help
  buttons; a warning for the section types of the network without curve; a chart (one curve per section type; per
  share of opposite flow, from yellow to purple, for the type shown); the editable table, now with copy / paste
  (Ctrl+C / Ctrl+V, also in the other tables of the plugin). The columns of the dynamic table are shown as the % of
  opposite flow (100 x (1 - share of the direction)); the files keep the share of the direction.
- Cars: density curves of the road types 1 to 4 (local, urban, main road, highway), from their free speed, capacity and
  the vehicle length: dynamic (flow / density, triangular diagram of Newell and Daganzo; Greenshields as alternative) and
  static (speed / density, BPR; triangular as alternative). The CSV files are in `templates/curves/cars/` (`engine/curves.py`),
  the formulas and the sources in `docs/model.md` (*Cars: density curves*).
- Blocked network, cars: the warning no longer speaks of opposite flows (the links are one way): *The network is gridlocked
  at ... s (the vehicles block each other...)*, the blocked sections are the cells full of vehicles (`FULL_SHARE`, 90 % of
  their max population; else every cell with vehicles) and the OD pairs are listed in vehicles.
- Raw style of the network of the cars scenarios (`styles/network_cars.qml`, used instead of `network.qml`): the direction
  of a link is a plain half arrow (2.5 mm) on its right-hand side, at its end, and the link is drawn 0.5 mm to the right of
  its geometry, so the two links of a two-way road are side by side. Same half arrow (in grey) on the connectors, and on
  the links ignored by their status; the *One way ignored (status)* category is removed (all the links are one way).
- Layers loaded by the plugin go to a group of the layers panel (`QDynaFlow`, setting *Layers group* of the plugin
  settings), created if it is not in the project, with the subgroups `inputs` (network, OD nodes) and `results`
  (result layers, video, routes).
- Network tab (cars scenarios only): *Opposite direction* frame with the button *Generate opposite direction for selected
  links*: for each selected link, a link with the same attribute values and all its vertices reversed is added to the
  network layer (saved). A link that already has its opposite gets none; the id of a new link is the next free one
  (left empty if the source link has none).
- Video of the cars scenarios: all the links were coloured Q. The dynamic table is written in the units of the type
  (veh/km/lane) and was compared with the levels of service and the accuracy of the simulation in internal units
  (veh/m/lane): both now use the units of the table.

## 16/11/2026

- Blocked network: the blocked sections are identified by the `fid` of the network layer (not by the position of the
  section in the network). The `fid` field of the network layer loaded by the plugin is read-only (attribute table
  and forms). French translation of the texts and of the help pages (Results and Run tabs) up to date.
- Video: a cell whose population or density is under the accuracy of the simulation (`EMPTY`) has no colour, only the
  thin grey line of the network (rule-based style, `Nobody` in the legend).
- Results tab redesigned (the scenario is the one selected in the list): *Static outputs* (static assignment,
  per direction, static clearance time, with the *Routes* frame: origin / destination search and previous / next
  OD pair) and *Dynamic outputs* (tabs *Aggregated*: max density, max queue, peak time density, max flow rate or
  throughput, clearance time; *Animated*: to be defined). One radio button per output restyles the result layer
  (`q_dyna_flow/result` custom property identifies them). The summary table and the time series plot are removed.
- New section field `static_clearance_time` (`Routes._complete`): static assignment / flow rate capacity (s).
- Results tab, video: controls centred, restart button, slider following the time steps (and choosing one), clear
  button for the time label, settings *Start time* (`video_start_time`: offset of the label) and *Time label position*
  (`video_label_position`, 8 positions). Time series x axis in MM:SS (HH:MM:SS above one hour). Outputs of the time
  series: flow rate and speed totals added.
- The dynamic table (`DynamicResult.to_table`) holds only the state of the network at each step: `cell`, `time`,
  `section`, `name`, population, density, queue, flow rate and speed (each with `_d1`, `_d2` except density and queue;
  the speed of the cell is the population-weighted mean of the directions); the indicators over the simulation (max,
  time of the max, time in each level of service) stay in the cells layer only.
- Every greyed widget explains why in its tooltip (`ui_utils.set_enabled`: no project, no scenario, no results, run in
  progress, no flow / density curves...). Fix: the Results tab reset its outputs at every refresh (a loop variable hid
  the scenario name).
- Results tab, *Animated* tab: *Video* (previous / play-stop / next, settings dialog `VideoSettings` with the video
  speed in time steps per second, simulation time label at the top right of the map: `MapTimeLabel`) and *Time series*
  (tick list of the dynamic outputs and matplotlib chart `SeriesChart` of the cells selected on the map, two Y axes
  by unit, legend with the section name else the cell id). The video layer is a second layer of the cells file whose
  density style calls the expression function `qdf_video_level(cell)` (`results_widgets.py`), fed with the frame
  shown (a layer variable cannot hold a list). The dynamic table is read once (`DynamicTable`).
  The cells layer and the dynamic table no longer repeat the attributes of the network sections: cell id, section id,
  section name (and `time` and the outputs for the dynamic table) only; the `connector` field is gone from the cells
  layer, so the cells of the connectors are now labelled like the others.
- Run: the *Run both* button is removed (*Run dynamic* runs the static assignment then the dynamic one and writes
  all the layers). Simulation 1.8x faster with identical results (checked bit for bit on a real scenario): only the
  cells with people get their capacities computed again (`Simulation._capacities`; empty cells keep the same
  values), one flow / density interpolation for both directions (`FlowDensityCurves.both_directions`), flat indexing
  of the entries per cell and direction (`CellNetwork.per_direction`) and of the demand of the first entries.
- Selecting a scenario in the list zooms to its network (`TabNetwork.zoom_to_network`).
- Run: the log gives the execution time of each routine of a run (`engine/timing.py`: `recording` / `timed`,
  `Results.timings`: read of the inputs and layers, route choice, cells, simulation, result tables, each file written).
  Writing the results no longer deletes the `results` folder (`Project._empty_folder`: its files are deleted, tried
  again for 5 s if open), which Windows refused (WinError 32) when Dropbox or the Explorer had the folder open.
- Results tab: *Zoom to results* button at the top (the layer of the output shown, else the extent of the result
  layers, read without adding them to the map: `ql.zoom_to`). Network and Demand tabs: the *Show network attributes*
  / *Show nodes attributes* frames moved to the top of the tab (the nodes one is out of the OD matrix page).
  OD profiles: header context menu *Apply profile to all destinations / origins...* (`OdProfilesEditor._apply_profile`).
- Results tab, third pass: *Run dynamic* now always writes the static layers (no dynamic results without static
  ones; results of older runs without them show a message in the static frame). *Routes* is a radio button of the
  static outputs that shows the *Routes* frame and hides the other outputs on the map; previous / next no longer
  zoom. The cells labels show the max of the cells of their section (`maximum(field, group_by:=section)`, lines
  with the same label merged: `ql.label_values(merge_lines=True)`), densities to 0.1, others to 0 decimals.
- Results tab, second pass: frames enabled by their result files (results of a previous session included); warning
  when the results are older than an input (`Project.results_outdated`, `Scenario.last_input_change`: files of the
  scenario folder and of the network / OD-node layers); warnings of the last run stored in `<scenario>_summary.json`
  (`warnings`: `[kind, message]`, kind `cfg.WARNING_STATIC|DYNAMIC|BOTH`; `Results.warnings()`, `Project.warnings`,
  `Project.add_warning` for a run that failed) and shown in the frame concerned. Radios and Routes controls on one
  row, help buttons (`docs/help/results_static.md`, `results_dynamic.md`) at the top right of the frames.
  Routes: red lines with an arrow head at the destination (`ql.style_routes`; `Routes.to_layer` now merges the lines
  with `directed=True` so that they go from the origin to the destination) and the people of each path as label.
  All the result layers are labelled with their value and unit (`ql.label_values`: the label style of the Network
  tab, `ql.set_label_expression`). Fix: the `static_per_direction.qml` rules drew nothing (filter on a decimal field
  without `> 0`).

- The input files of a scenario (`scenario.json`, OD matrix, OD profiles, profiles, speed curves, flow / density
  curves, manual paths, stop and go) edited outside the plugin are read again at run time
  (`Scenario.refresh_inputs`, `Project.refresh_scenario`; change detected from the modification time and size of the
  files, the plugin's own saves do not count). The Run and Routes tabs do it before running, refresh the tabs and log it;
  unreadable files give a clear error. The network is kept (the layers are watched by `refresh_sources`).

## 13/11/2026

- *Advanced modules* menu (hidden tabs, choice kept in the plugin settings): Static behaviour, Dynamic behaviour
  (the Behaviour tab split in two: `TabStaticBehaviour`, `TabDynamicBehaviour`), Routes and Stop and go.
- Run tab rebuilt: static parameters (route choice algorithm `config.ROUTE_ALGORITHMS`: shortest path by travel
  time or by distance, multi-paths with the % of the demand on each path, equilibrium), dynamic parameters
  (simulation time step and max simulation time as time edits, *Settings...* dialog `RunSettings`), help buttons
  (`docs/help/run*.md`), *Run multiple scenarios?* (tick boxes in the scenario list), *Run static*, *Run
  dynamic* (dynamic layer always written, static layers not) and *Run both*.
- Engine: `engine/route_algorithms.py` (registry of the route choice algorithms, `NotImplementedYetError` for the
  equilibrium, to be added), `Settings.route_algorithm`, `shortest_by`, `max_paths`, `Network.shortest_path_trees(by_distance=)`,
  `Project.run_scenario(static_layers=)`. Scenarios saved with several split coefficients load as multi-paths.
- The split coefficients are set in the Run tab (removed from the Routes tab, which shows the algorithm).
- Run tab: help button on the route choice row (`docs/help/run_route_choice.md`), *Equilibrium* greyed
  (`config.ROUTE_ALGORITHMS_UNAVAILABLE`), *Sum* column and *100 %* button of the multi-paths shares, table
  resized as the max number of paths changes, settings button with the `settings` icon, each scenario run with its
  own parameters (checked and logged at the start of its run), the Run tab stays shown after a run.
- Crash fix (access violation in PROJ, reported on a dynamic run): the result files were written by the task
  thread, where pyogrio / pyproj call PROJ while QGIS uses it in the main thread. The task thread now only computes
  (`Project.compute_scenario`); the main thread writes the results (`Project.write_results`), shown in the progress
  bar of the Run tab: no more progress box (the bar is busy while one scenario runs, one step per scenario for
  several, with the scenario in its text); the other tabs are disabled while scenarios run.
- Message box at the end of the runs: "All good, go to the Results tab.", or the warnings (people not assigned, blocked
  network, cancelled) or the errors of the scenarios.
- Sources changed outside the plugin are read again at each route choice (`Scenario.refresh_sources`,
  `sources_changed`: modification time and size of the files of the two layers, whatever their format: the file, its
  write-ahead log / journal (GeoPackage, SQLite open in QGIS), the .shx / .dbf / .prj... of a shapefile
  (`config.SOURCE_SUFFIXES`, `SOURCE_EXTENSIONS`), every file of a directory (file geodatabase); and the node tolerance,
  vehicle length, fields and type), not at each run if nothing changed. Tested with GeoPackage, shapefile, GeoJSON
  and GeoParquet layers edited outside. The Run tab
  does it in the main thread before starting the task (reading the layers calls PROJ), with the error of a scenario
  which cannot be built; scenarios given with a network and no sources keep it; OD ids with demand missing from the
  OD-node layer give an `InputDataError` listing them (was a `KeyError`). Test with files edited outside.
- Feedback of the actions in the log console instead of in the frames (`ui_utils.report`): Network, Demand
  (matrix, profiles, OD profiles), Scenario, Routes, Stop and go and Run tabs; warnings orange, errors red; button
  with the `clear` icon to clear the console.

## 12/11/2026

- Demand tab, OD matrix: `MatrixEditor` (`matrix_editor.py`) saved at each change (no export button).
- *Import matrix file* (`Demand.load_from_file`, `engine/matrix_files_import.py`): csv, xls, xlsx, dbf
  (`config.MATRIX_IMPORT_FORMATS`), "from, to, volume" or square layout. Import dialog (`MatrixImportDialog`):
  layout and origin / destination / volume fields, preview (square: origins and destinations as row and column
  titles).
- `od_profiles` kept in the shape of the matrix (`Demand.profile_ids`, new pairs 0).
- Editable totals per origin and destination (row / column scaled, green or red once changed); header menus
  (zoom to centroid, add, delete); *Total emitted* in pedestrians or cars.
- Orange box of the OD ids not in the OD-node layer or not connected (`checks.check_demand`).
- Large matrices shown as a subset searched by origin and destination (`config.MATRIX_MAX_ROWS`,
  `MATRIX_MAX_CELLS`, `MATRIX_SUBSET`).
- *Tables from OD nodes* in the OD matrix tab, reading the OD-node layer, shown while the matrix has no volume.
- Help dialog (`help_dialog.HelpDialog`, Markdown of `docs/help/`). Copy / paste of cells (spreadsheets).
- *Restore previous matrix* (`MatrixEditor.history`, `config.MATRIX_HISTORY` versions in memory).
- *Show nodes attributes*: OD-node styles `styles/od_nodes_totals.qml`, `_origins`, `_destinations` on the
  totals of the matrix joined to the layer (`qgis_layers.join_od_totals`, `apply_od_style`); *Origins* /
  *Destinations* sized by their totals, on the scale of the pies (layer variable `qdf_max_total`); joins of the
  totals left by a previous session removed; status message when no node can be shown.
- Selecting a scenario unticks the network and OD-node layers of the other scenarios (`qgis_layers.tick_only`,
  `project_layers`).
- Demand tab, Profiles (before OD profiles): `ProfilesEditor` (`profiles_editor.py`): departures / arrivals
  (`Settings.offset_walk_time`), duration and time step with their units (`Scenario.profile_options`,
  `config.PROFILE_OPTIONS`, `TIME_UNITS`), profiles added by type (`config.PROFILE_TYPES`, `engine/profiles.py`:
  generators, grid, resampling, moves and deletions with the OD profiles following), values typed in %, sums
  checked, profile 0 always ASAP, *Set to 100 %*, copy / paste (without the Sum column), chart (profile 0 left
  out) below a splitter, warnings on the profiles used, help `docs/help/profiles.md` (dynamic assignment only).
  `Demand.per_step` accepts a single interval.
- OD profiles: `OdProfilesEditor` (`od_profiles_editor.py`): cells only (shape of the matrix), copy / paste,
  *Restore previous OD profiles*, same warnings as the Profiles tab, help `docs/help/od_profiles.md`.
- French translation of the Demand tab texts and help files (`docs/help/*_fr.md`).

## 04/11/2026

- Connector sections: type 0 (`config.CONNECTOR_TYPE`, was the boundary type 1 of the older versions); the type is an integer of 0 or more, required on
  every section. "Boundary" renamed "connector" (cells result column `connector`). Network style rules on the
  standard fields.
- Network tab rebuilt: zoom to the network of the scenario, properties of the selected links, defaults of
  the missing values by link type (`Scenario.link_defaults`, saved in `scenario.json`); changes written to
  the layer at once. Field labels `config.FIELD_ALIASES` (short and full labels), link types
  `config.LINK_TYPES`, translated. *Settings > Simulation settings* (node tolerance).
- Show network attributes: base styles `styles/network_<field>.qml` (`zDeclarations.attribute_styles`),
  applied by `qgis_layers.apply_attribute_style` (classes from the layer values) or the raw style; labels
  with value and unit below the scale `max_zoom_labels` (user setting, *Settings > Symbology settings*).
- Confirmation of the properties lists the values written. Count of the links with missing mandatory values.
  Empty cells instead of "none" in the value tables (`ui_utils.SpinBox`, `DoubleSpinBox`).
- Network labels on the right-hand side of the links in their drawing direction (all network styles);
  `static_per_direction.qml`: two labels, d1 on the right, d2 on the left. Attribute labels not shown on
  connectors (except the width); type labels "1 (Flat ground)".

## 02/11/2026

- Plugin icon.
- Translatable interface and engine messages (`tr()`, Qt Linguist files in `i18n/`, compiled by
  `i18n/update_translations.bat`), in the language of QGIS: English and French.
- Scenario types (`config.SCENARIO_TYPES`: pedestrians, cars, abstracts) saved in `scenario.json`
  (pedestrians by default); the project has no type any more.
- *Settings > Plugin settings*: light / dark mode and language of the plugin, saved in
  `<QGIS profile>/q_dyna_flow/user_settings.json` (with the last folder of the file dialogs).
- Scenario types with their fields and units (`config.UNITS`, `engine/units.py`): the engine computes in
  internal units, the same model for pedestrians and cars (`nb_lanes`, `throughput` in veh/h/lane, speed in
  km/h, one way, max density from the vehicle length of the scenario settings); results in the units of the
  type. Cars are not validated yet. `capa` removed.
- Scenario tab: name, type (read only once created) and the *New scenario* frame: empty or copied scenario,
  network and OD-node layers taken from the project, copied, imported from a file (fields matched to the
  standard fields or given a default value of their type, `config.FIELD_TYPES`; reprojected) or created from
  the templates. Standard field names: those of the templates (`od_id` for the OD nodes). Tab files renumbered.
- Scenario tab: *Update* of the name and of the network / OD-node layers (project layer or import); checks
  of the layers (`engine/checks.py`) in a foldable box under each layer. Scenarios read their layers in the
  layers folder of their project (runs of scenarios not built yet). OD nodes closer than the tolerance named.
  Duplicated OD ids reported apart from close nodes, and dropped with *Drop duplicates* once confirmed.
  Import: *Keep field* column (standard fields left out of the layer). Update buttons with an icon.
- Scenarios sorted by name (natural order); wait boxes during the operations taking time; progress box with
  *Cancel* during runs.
- OD pairs without route, and demand from an OD node to itself: warning and the other pairs assigned
  (error only when no pair has a route); summary indicators of the demand not assigned. Status messages
  selectable.

## 30/10/2026

- Project layout: `project.json` (every `Project` attribute: name, CRS, client, description), GIS layers
  in `layers/` (referred to by file name in `scenario.json`), results in the scenario folder
  (`scenarios/<scenario>/results/<scenario>_<kind>.parquet`, GeoParquet; `_dynamic` without geometry).
- Project CRS, chosen in the *New project* frame of the Project tab (opened from the *Project* menu; default
  CRS from the QGIS project or the regional settings); layers checked against the project CRS. The Project tab
  only edits the project information.
- Scenario list never wider than its longest name; the tabs cannot be collapsed.
- Scenario names checked (not `results`, no `< > : " / \ | ? *`).

## 30/09/2026

- Python engine (`engine/`): route choice with multi-path split and manual paths, cell transmission
  model with flow/density curves and stop and go, indicators.
- Results as GeoPackage (with a time layer for the temporal
  controller); command line `python -m q_dyna_flow.engine`.
- Project folders: `project.json`, one folder per scenario (`scenario.json` and csv tables), results
  (`results/<scenario>.gpkg` and `.json` summary).
- QGIS interface: dock widget with the scenario list and one tab per step (project, network, demand,
  behaviour, routes, stop and go, run, results); runs in the background; results styled with the levels
  of service, animated with the temporal controller, time series of the selected cells.
- Static assignment only runs; static assignment layers.
- Tests on in-memory networks and on validation scenarios.
