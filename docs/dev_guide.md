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
  routes.py       Routes: route choice, manual paths, static assignment
  cells.py        CellNetwork: cells and (cell, path) entries
  simulation.py   Simulation (cell transmission model) and DynamicResult (indicators)
  scenario.py     Scenario and Results
  project.py      Project: scenarios of a study, batch runs
  sense.py        reading of SENSE scenario folders
tests/            unit tests and SENSE validation scenarios

q_dyna_flow.py          QGIS plugin entry point (toolbar action, dock widget)
q_dyna_flow_dialog.py   dock widget (q_dyna_flow_dialog_base.ui: header, scenario frame, tabs, log, footer)
q_dyna_flow_code.py     UiLogic: project and current scenario, menu, log, refresh of the list and the tabs
scenario_list.py        ScenarioList: add, copy (Scenario tab), rename, remove, select scenarios
layer_choice.py         LayerChoice: network / OD-node layer of a new scenario (project layer, copy, import, new)
import_layer_dialog.py  ImportLayerDialog: GIS file, layer, matching of its fields with the standard fields
tab_00_base.py          TabBase: loads ui/<UI_FILE>, gives access to the project and current scenario
tab_01_project.py ... tab_09_results.py   one class (and one ui/*.ui file) per tab (tab_05_behaviour.py: the
                        Static and Dynamic behaviour tabs; Behaviour, Routes and Stop and go are advanced modules,
                        shown from the *Advanced modules* menu: q_dyna_flow_code.ADVANCED_MODULES)
run_settings.py         RunSettings: advanced settings of the dynamic assignment (dialog of the Run tab)
table_editor.py         TableEditor: editable table bound to a DataFrame (grid or records), csv import/export
matrix_editor.py        MatrixEditor (Demand tab): OD matrix, editable totals, header menus, import, copy / paste,
                        large-matrix subset
matrix_import_dialog.py MatrixImportDialog: layout of a matrix file, its origin, destination and volume fields
profiles_editor.py      ProfilesEditor (Demand tab): departures / arrivals, duration and step, profiles in %, chart
od_profiles_editor.py   OdProfilesEditor (Demand tab): profile of each OD pair, copy / paste, restore
help_dialog.py          HelpDialog: Markdown help of a topic (docs/help/<topic>[_<language>].md), help_button()
qgis_layers.py          layer sources, memory layers from GeoDataFrames, styles, temporal settings, point picker
tasks.py                RunTask: runs of scenarios in the QGIS task manager (the thread only computes: anything calling PROJ,
                        e.g. `Scenario.refresh_sources`, which reads the layers, is called before the task by the Run tab,
                        with `Project.refresh_scenario` (input csv / json files edited outside the plugin);
                        i.e. pyproj / pyogrio.write_dataframe / CRS objects, must run in the main thread)
ui_utils.py             dialogs, table filling, formatting; `report(text, level)`: feedback of an action in the log
                        console (use it instead of a status label)
zDeclarations.py        interface constants (icons, footer, file filters, colours, labels)
translation.py          language of the interface: loads i18n/q_dyna_flow_<language>.qm, tr()
plugin_settings.py      user settings (<QGIS profile>/q_dyna_flow/user_settings.json), Plugin settings dialog
simulation_settings.py  Simulation settings dialog: run settings of the current scenario (node tolerance)
i18n/                   translation files and update_translations.py
ui/                     Qt Designer files of the tabs and widgets
templates/              empty network (per scenario type) and OD-node layers: the standard fields
styles/                 .qml styles (network, OD nodes, static assignment), converted from the SENSE ones;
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

Runs happen in a `QgsTask` (`tasks.py`): the engine must not touch Qt objects, it logs with `logging`,
sent to the QGIS message log (tab *Q Dyna Flow*) and to the log panel of the dock widget.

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

To add a language, add its code (`de`, `es`...) to `LANGUAGES` in `i18n/update_translations.py` and run the
batch file: it creates `q_dyna_flow_<language>.ts` with every text to translate.

## Tests

```bat
run_tests.bat
```

or `python -m unittest discover -s q_dyna_flow/tests -t .` from the plugins folder, with the Python of
QGIS and its GDAL environment (`bin\python-qgis-ltr.bat` of the QGIS installation). `tests/test_engine.py` checks the model on small in-memory networks; `tests/test_validation.py`
runs the SENSE validation scenarios (`tests/data/validation`) and checks their clearance times.
The interface has no automated tests: check it in QGIS (or headless with `QT_QPA_PLATFORM=offscreen`
and a `QgsApplication`).

## Conventions

* The engine never imports QGIS; plugin code (interface, layers, tasks) lives outside `engine/`.
* Prefer pandas / geopandas / shapely / scipy operations to hand-written loops; the time loop of the
  simulation is vectorised with numpy.
* Column names only through the `config.f_*` variables (``cfg.f_width``), never as literal strings.
* Use the libraries shipped with QGIS (numpy 1.26 in QGIS 3.40: no numpy 2-only API).
* Never use `pyarrow` (e.g. `DataFrame.to_parquet`): it cannot be imported in QGIS (DLL conflict with
  GDAL). Read and write Parquet files with `pyogrio` (driver `Parquet`).
* Columns are accessed with brackets: `length`, `area` or `type` are also geometry properties of GeoDataFrames.
