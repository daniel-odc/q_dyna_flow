# QDynaFlow – working notes for Claude

QGIS plugin (PyQt5): macroscopic **dynamic assignment of pedestrian and car flows** on a GIS network.
Works with QGIS 3.34+ (tested on 3.34.12, 3.40.4, 3.44.15).
History is in `docs/changelog.md` (very detailed, newest first). Other docs: `docs/dev_guide.md`, `docs/engine_guide.md`, `docs/user_guide.md`, `docs/model.md`, `docs/help/` (EN + `_fr`).

## Working conventions
- Ask before editing (global rule). Exception only if the user says so in the conversation.
- CRLF line endings in project files.
- Changelog: add the day's changes at the TOP of `docs/changelog.md` under `## DD/MM/YYYY` (one section per day).
- French translation is done at the end of a session, on request: run `i18n/update_translations.bat`, fill the `.ts` with a scratch script, rerun. All UI strings go through `tr()`; messages with values use `tr('... {}').format(x)` (never f-strings).
- The README "TO DO" list is the user's. Read it for context, do not tick or remove items unless asked.
- New tracked files: remind the user to `git add` them (never run it).
- Run Python/tests with `"C:\Program Files\QGIS <ver>\bin\python-qgis-ltr.bat"` (via `cmd /c`). Test on 3.34, 3.40 and 3.44. On 3.44 GDAL cannot write Parquet: GeoPackage fallback. Tests are in `tests/` (`run_tests.bat`).
- Large heredocs fail in Bash: write scripts with the Write tool.
- Icons live in `icons/` (`apply-67.png`, `cancel-50.png`, `remove-48.png`, `settings-50.png`, `query-50.png`, `refresh-50.png`, `eye-50.png`...). Apply/Ok/Cancel buttons show icons, not text (`ui_utils.cancel_icons`). Buttons are as narrow as their text (`ui_utils.shrink_buttons`).

## Layout
- `engine/` – Qt-free engine (`config.py` has field names, `UNITS`, `LINK_TYPES`, `DEFAULT_VALUES`, `FIELD_ALIASES`, `FIELD_TYPES`, `SCENARIO_TYPES`; also `checks.py`, `link_types.py`, `time_settings.py`).
- `modules/<tab>/` – one folder per tab (`project`, `scenario`, `network`, `demand`, `behaviour`, `routes`, `run`, `results`, `stop_and_go`): `tab.py` + `tab_<name>.ui` + the tab's widgets/dialogs. `TabBase` (`tab_base.py`) finds the `.ui` next to the class.
- Root, shared: `qgis_layers.py` (layer loading, styles, video/dots), `edit_tools.py` (`EditSession`, `DigitizeTool`), `issues_panel.py`, `ui_utils.py`, `ui_config.py` (alias `uicfg`, uses names from `engine/config.py`), `scenario_list.py`, `pair_browser.py`, `help_dialog.py`, settings dialogs (`plugin_settings.py`, `network_settings.py`, `simulation_settings.py`, `symbology_settings.py`), `ui/` (shared dialog `.ui`).
- `templates/` (gpkg templates, `curves/<cars|pedestrians>/<static|dynamic>`), `styles/` (`.qml`), `icons/`, `i18n/`.

## Data model
- Project folder: `project.json` (`name`, `path`, CRS, link types). Scenarios in `scenarios/<name>/` with inputs and `results/` inside the scenario folder (so a scenario can be copied whole).
- Scenario has a `type` (pedestrians | cars), read-only after creation. Cars: `nb_lanes`, `throughput`, `vehicle_length` (default, overridable per scenario); links are one way; results shown in the type's unit.
- Input layers use the template field names. OD nodes id field is `od_id`. Connector type is 0. Links are identified by `fid` in all user messages.
- Settings live in the QGIS profile folder (not the plugin folder). Video settings are per scenario. Dynamic layer is loaded only when the Animated tab is used and unloaded on scenario change.
- OD matrix and OD profiles (`engine/od_files.py`): sparse records (`origin`, `destination`, `volume` | `profile_id`), CSV below `matrix_csv_below` OD pairs (Settings > Matrix settings, default 1000), else Parquet via `fastparquet` (pyarrow is broken in QGIS 3.34/3.44). Blank cell = no record (NaN in memory), 0 = record of a null volume; `Demand.od_nodes = ...` expands the matrix to every OD node. Files are converted on `Scenario.load`.
- Layers load into a `QDynaFlow` group (`inputs` / `results` subgroups). Option "untick other layers" only unticks layers of the same geometry type; overlays (stop signs, stop-and-go sections) are exempt (`ql.OVERLAY`).

## Open items (as of 23/11/2026)
- Re-selecting a scenario unticks its stop-and-go sections layer (left as is).
- Code optimisation of the simulation: user will ask later.
- README TO DO: Parquet for large OD matrices/profiles; tests on OTO model; example models FR/UK; docs as GitHub pages; licence; pro version features.

## Test models
`...\0159-QDynaFlow\02 Work\99 Projects tests\centaure2\scenarios\`: `sc04_cars_small` (cars), `sc02_ped Le Delta`, `sc_00 Triangle de Bellesmes` (large), `sc_test_empty`.
