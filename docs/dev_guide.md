# Developer guide

## Layout

```
engine/
  config.py       column names (f_*), input field names, constants, Settings
  errors.py       exceptions
  translation.py  tr(): translation hook of the messages (English without translator)
  units.py        units of the scenario types: layer fields -> internal units, results -> units of the type
  checks.py       checks of the network and OD-node layers: errors and warnings
  network.py      Network: sections, nodes, shortest paths
  demand.py       Demand: OD nodes, matrix (totals, rows and columns), profiles (od_profiles: shape of the matrix)
  matrix_files_import.py  OD matrix files: one reader per format, "from, to, volume" or square layout
  route_algorithms.py  route choice algorithms: ALGORITHMS (shortest path, multi-paths, equilibrium to be added)
  profiles.py     demand profiles: generators of the profile types, grid of the profile options, resampling
  curves.py       SpeedCurves, FlowDensityCurves
  time_settings.py  automatic max simulation time (clearance + travel + entries) x ratio and time step (accuracy / cost / profile interval)
  link_types.py   link types, default values and template curves: plugin (config.py, templates/), user, project
  routes.py       Routes: route choice, manual paths, static assignment
  cells.py        CellNetwork: cells and (cell, path) entries
  simulation.py   Simulation (cell transmission model) and DynamicResult (indicators)
  scenario.py     Scenario and Results
  project.py      Project: scenarios of a study, batch runs
tests/            unit tests

q_dyna_flow.py          QGIS plugin entry point (toolbar action, dock widget)
q_dyna_flow_dialog.py   dock widget (q_dyna_flow_dialog_base.ui: header, scenario frame, tabs, log, footer)
q_dyna_flow_code.py     UiLogic: project and current scenario, menu, log, refresh of the list and the tabs
scenario_list.py        ScenarioList: add, copy (Scenario tab), rename, remove, select scenarios
tab_base.py             TabBase: loads the .ui file of the tab (UI_FILE: a name in the folder of the class), gives access to
                        the project and current scenario
modules/                the tabs, one folder each: project/ scenario/ network/ demand/ behaviour/ routes/ stop_and_go/ run/
                        results/, with everything of the tab: `tab.py` (the class of the tab; behaviour/: the
                        Static and Dynamic behaviour tabs), its `tab_<name>.ui`, and its widgets, dialogs and their .ui:
                        scenario/ layer_choice.py (LayerChoice: network / OD-node layer of a new scenario) and
                        import_layer_dialog.py (GIS file, layer, matching of its fields with the standard fields);
                        demand/ matrix_editor.py (OD matrix, editable totals, header menus, import, copy / paste,
                        large-matrix subset), matrix_import_dialog.py (layout of a matrix file), profiles_editor.py
                        (departures / arrivals, duration and step, profiles in %, chart), od_profiles_editor.py (profile
                        of each OD pair, copy / paste, restore); behaviour/ table_editor.py (editable table bound to a
                        DataFrame, csv import / export) and curves_widgets.py (charts of the curves); routes/
                        forced_paths.py (the table of forced paths); run/ run_settings.py (advanced settings of the
                        dynamic assignment) and tasks.py (RunTask: runs of scenarios in the QGIS task manager: the thread
                        only computes, anything calling PROJ, i.e. pyproj / pyogrio.write_dataframe / CRS objects, must run
                        in the main thread: `Scenario.refresh_sources`, which reads the layers, is called before the task
                        by the Run tab, with `Project.refresh_scenario` (input csv / json files edited outside the
                        plugin)); results/ results_widgets.py (video frame, map time label, charts) and
                        video_settings.py. Behaviour, Routes and Stop and go are advanced modules, shown from the
                        *Advanced modules* menu (q_dyna_flow_code.ADVANCED_MODULES). stop_and_go/ is a feature that can
                        be taken out (see its README.md)
edit_tools.py           EditSession and DigitizeTool: edition of the network and OD-node layers on the map (snapping, + pointer,
                        digitizing of links and nodes), used by the Network and Demand tabs
pair_browser.py         PairBrowser (Routes and Results tabs): search of an OD pair, previous / next
help_dialog.py          HelpDialog: Markdown help of a topic (docs/help/<topic>[_<language>].md), help_button()
qgis_layers.py          layer sources, memory layers from GeoDataFrames, styles, temporal settings, point picker
ui_utils.py             dialogs, table filling, formatting; `report(text, level)`: feedback of an action in the log
                        console (use it instead of a status label)
ui_config.py            interface configuration (icons, styles, footer, file filters, colours, labels), with the names of
                        the fields and keys of engine/config.py
translation.py          language of the interface: loads i18n/q_dyna_flow_<language>.qm, tr()
plugin_settings.py      user settings (<QGIS profile>/q_dyna_flow/user_settings.json), Plugin settings dialog
simulation_settings.py  Simulation settings dialog: run settings of the current scenario (node tolerance)
network_settings.py     Network settings dialog: link types (names, new types copied or raw) of cars and pedestrians;
                        saved in the user folder (link_types.json, curves/) and in the project (project.json, curves/)
i18n/                   translation files and update_translations.py
ui/                     Qt Designer files of the widgets shared by the tabs (scenario list, settings dialogs)
templates/              empty network (per scenario type) and OD-node layers: the standard fields
styles/                 .qml styles (network, OD nodes, static assignment);
                        light.qss and dark.qss (modes of the plugin settings), arrows/ (their images)
```

## Interface

`UiLogic` holds the `Project`, the name of the current scenario and the routes / results computed in the
session. The scenario list and every tab get it as `_parent`:

* a tab edits `self.scenario` then calls `self.save()` (the scenario is written to the project folder
  at once: there is no "save" button);
* `UiLogic.update_project(names, current, refresh)` saves and refreshes, `update_all_tabs(exclude)`
  refreshes the other tabs after a change affecting them (e.g. a new network);
* every tab implements `refresh_ui()` (and `_reset_ui()` when there is no scenario).

Operations taking time run in a wait box: `with uiu.busy(self, tr('Loading...')):` or the decorator
`@uiu.waiting(tr('Loading...'))` on a method (the interface does not redraw meanwhile; nested boxes are
merged); `uiu.show_message` / `ask_yes_no` show the normal cursor. Scenario names are listed with
`uiu.sorted_names` (natural order).

Runs happen in a `QgsTask` (`modules/run/tasks.py`): the engine must not touch Qt objects, it logs with `logging`,
sent to the QGIS message log (tab *QDynaFlow*) and to the log panel of the dock widget.

The repository is the plugin folder (`...\QGIS3\profiles\default\python\plugins\q_dyna_flow`), so
QGIS loads the working copy (use the *Plugin Reloader* plugin after a change).

## Settings and modes

`plugin_settings.get(key)` / `set(key, value)` read and write `user_settings.json` in the `q_dyna_flow` folder
of the QGIS profile (not in the plugin folder, replaced by updates; not in the QGIS user settings). A new
setting is added to `DEFAULTS`, and to the dialog (`ui/plugin_settings.ui`) if the user can change it.

The mode is a style sheet of the dock widget: `styles.qss`, then `styles/light.qss` or `styles/dark.qss`
(`@STYLES@` stands for the styles folder in `url()`). Colours set in code follow `plugin_settings.is_dark()`:
status messages with `ui_utils.set_status(label, text, 'error' | 'ok' | 'warning')`, table headers with
`ui_utils.header_color()`, plots with the matplotlib `dark_background` style.

## Translations

The texts are written in English. The language is that of QGIS (`QgsApplication.locale()`): `translation.install()`,
called by `classFactory` before the interface modules are imported, loads `i18n/q_dyna_flow_<language>.qm` if
it exists and makes `tr()` translate through Qt.

* `.ui` files: every text is translated by Qt (uncheck *translatable* in Qt Designer for texts that must
  not be).
* Python code (plugin and engine): wrap the texts shown to the user with `tr()` (`from .translation import tr`,
  in the plugin as in `engine/`, which never imports Qt). Texts with values
  are patterns with named fields, formatted after translation, never f-strings (the translation would
  be looked up with the values):

  ```python
  tr('Scenario "{name}" already exists.').format(name=name)
  ```

  Keep the text in one `tr()` call (adjacent literals are fine); do not translate column names, file
  names or json keys. In `engine/`, texts defined at import (e.g. `config.TRANSLATED_UNITS`) are imported
  before the translator is installed: mark them with `QT_TR_NOOP('...')` and translate them with `tr()` when
  they are shown.

Each language has two files in `i18n/`:

* `q_dyna_flow_<language>.ts`, the translations, kept in git: an XML file listing every text by context
  (`.ui` form, or `QDynaFlow` for the Python texts) with its translation:

  ```xml
  <message>
      <location filename="../engine/project.py" line="180"/>
      <source>A scenario named &quot;{name}&quot; already exists.</source>
      <translation>Un scénario nommé « {name} » existe déjà.</translation>
  </message>
  ```

  A text still to translate has `<translation type="unfinished"></translation>`: it is shown in English.
* `q_dyna_flow_<language>.qm`, compiled from the `.ts`: the file loaded by the plugin.

`i18n\update_translations.bat` (Python of QGIS) does both steps: it updates the `.ts` files from the code
(pylupdate5: new texts added as unfinished, removed texts dropped, translations of unchanged texts kept;
a text changed in the code is a new text), then compiles the `.qm` files (written by the script: QGIS does
not ship `lrelease`).

To change a translation, or translate new texts:

1. run `i18n\update_translations.bat` if the code changed;
2. edit `q_dyna_flow_<language>.ts`, with Qt Linguist (`apps\qt5\bin\linguist.exe` in the QGIS folder: mark
   each text done with Ctrl+Enter, then save) or a text editor (fill `<translation>` and remove
   `type="unfinished"`; escape `&`, `<`, `>` and `"` as `&amp;`, `&lt;`, `&gt;`, `&quot;`). Keep the
   `{fields}`: their order can change, their names cannot;
3. run `i18n\update_translations.bat` to compile the `.qm`, then reload the plugin with QGIS in that
   language.

To add a language, add its code (`de`, `nl`...) to `LANGUAGES` in `i18n/update_translations.py` and run the
batch file: it creates `q_dyna_flow_<language>.ts` with every text to translate.

Languages: `fr` (French), `pt` (Brazilian Portuguese), `es` (Spanish), `it` (Italian). The code is the first two
letters of the QGIS locale (`pt_BR` gives `pt`); its name in *Plugin settings > Language* is the native name of the
language (`QLocale`), or `LANGUAGE_NAMES` in `plugin_settings.py` (`pt`: *Português (Brasil)*). The help pages and the
user guide fall back to English when they have no `_<language>` version.

## Screenshots

The images of the user interface used by the documentation are in `docs/images/<language>/` (one set per language
of the UI). They are made by `docs/make_screenshots.py`, once per language, with the test project `centaure2`:

```
"C:\Program Files\QGIS 3.40.4\bin\python-qgis-ltr.bat" docs\make_screenshots.py fr "<...>\99 Projects tests\centaure2"
```

The script works on a copy of the project, with a temporary QGIS profile, in a window that is not shown (QGIS map
on the left, plugin panel on the right). It keeps the scenario `sc02_ped Le Delta` only and runs it; the Project tab is
shown first without the scenario (as just created), and the tabs of the advanced modules are hidden, except the one
of the module in its own image. It saves the plugin panel for
every tab (foldable boxes open) and outputs of the Results tab (`<name>.png`), the settings dialogs, and the map
apart, cut to what is drawn, where it shows what the tab does (`<name>_map.png`: network, routes, results). The
images of an older set are removed first. Run it again after a change of the UI,
and for a new language once its translation is compiled.

## Tests

```bat
run_tests.bat
```

or `python -m unittest discover -s q_dyna_flow/tests -t .` from the plugins folder, with the Python of
QGIS and its GDAL environment (`bin\python-qgis-ltr.bat` of the QGIS installation). `tests/test_engine.py` checks the model on small in-memory networks.
The interface has no automated tests: check it in QGIS (or headless with `QT_QPA_PLATFORM=offscreen`
and a `QgsApplication`).

## Publishing

The plugin is published on the QGIS plugin repository (https://plugins.qgis.org), under the GNU GPL v2 or later
(`LICENSE`).

1. Update `version` and `changelog` in `metadata.txt`, commit.
2. `python make_package.py` builds `dist/q_dyna_flow-<version>.zip` from the committed files (`--working-tree`: from
   the files on disk, to try a version first). The zip holds a single `q_dyna_flow/` folder with what the plugin needs
   to run: code, `.ui`, `.qm`, styles, templates, icons, `LICENSE` and `docs/help/` (the user guide is online). Tests,
   notebooks, scripts, `.ts` files and the rest of `docs/` are left out. The script checks the metadata, the
   licence, compiled files and the size.
3. Upload the zip at https://plugins.qgis.org/plugins/add/ (OSGeo account), or as a new version on the plugin page.
   The first version is reviewed by the QGIS team; `experimental=True` shows it only to the users who tick
   *Show also experimental plugins*.

`dependencies.py` checks, before anything is imported, that the libraries the engine needs are installed (the QGIS
installers for Windows ship them, Linux and macOS may not): if one is missing, the plugin loads as a single button
that names it and explains how to install it. It then imports the installed ones (and the scipy sub-modules the engine
uses, `dependencies.IMPORTED`): if one fails, typically because QGIS was installed over an older version that left
files of its libraries, the same button names it, gives the error and advises reinstalling QGIS in a new folder.

## Conventions

* The engine never imports QGIS; plugin code (interface, layers, tasks) lives outside `engine/`.
* Prefer pandas / geopandas / shapely / scipy operations to hand-written loops; the time loop of the
  simulation is vectorised with numpy.
* Column names only through the `config.f_*` variables (``cfg.f_width``), never as literal strings.
* Use the libraries shipped with QGIS (numpy 1.26 in QGIS 3.40: no numpy 2-only API).
* Never use `pyarrow` (default engine of `DataFrame.to_parquet`): it cannot be imported in QGIS 3.34 (DLL conflict with
  GDAL) and fails to write in 3.44. Read and write the geometry tables with `pyogrio` (driver `Parquet`), the plain tables
  (OD matrix and OD profiles, `engine/od_files.py`) with `engine='fastparquet'`, which works in the three versions.
* Columns are accessed with brackets: `length`, `area` or `type` are also geometry properties of GeoDataFrames.
