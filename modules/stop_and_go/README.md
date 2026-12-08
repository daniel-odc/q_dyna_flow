# Stop and go

Everything about the *Stop and go* feature (cycles of closing and opening of links) is in this folder, so that it can be
isolated, improved or removed easily.

| File | Role |
|---|---|
| `model.py` | Cycles and phasing (`StopAndGo`), storage in the scenario folder (`stop_and_go_cycles.csv`, `stop_and_go_phasing.csv`), conversion to the rules of the simulation. No Qt |
| `tab.py`, `tab_stop_and_go.ui` | The *Stop and go* tab |
| `sections_layer.py` | The layer of the sections with an id (*Show stop and go sections*): the network layer filtered on the field, styled with `styles/stop_and_go.qml` (a circle at the middle of the section with its id, coloured by cycle) |
| `animation.py` | The stop signs on the map during the animation of the results (a layer of points, one per section of a rule, shown while the section is closed) |
| `phasing_widget.py` | The phasing table: time axis, one row per `stop_and_go_id`, green (go) / red (stop) rectangles moved and resized with the mouse |
| `test_stop_and_go.py` | Tests: `python -m unittest q_dyna_flow.modules.stop_and_go.test_stop_and_go` (Python of QGIS, from the plugins folder) |

## How it works

- The network layer has a text field `stop_and_go_id` (added when *Set id to selected links* is used): the links with the
  same id are closed and opened together.
- A **cycle** has a name, a unit (minutes or seconds), a start time, a duration and an end time (none: until the end of the
  simulation). It repeats every `duration`.
- The **phasing** of a cycle gives, for each id, the *go window* (green) inside the cycle; the rest is red (closed).
  `StopAndGo.rules()` turns it into rules `stop_and_go_id, start, end, stop, go` (seconds) read by the simulation.
- A row of the phasing is stop / go / stop (the window is go) or go / stop / go (`inverted`: the window is stop).
- The plan is checked: a warning is shown when an id is in several cycles running at the same time, or when no link of the
  network has an id of the plan (`StopAndGo.problems`).
- The Run tab setting *Use Stop && Go* (`use_stop_and_go`) switches the whole plan, and the older rules, off.
- Scenarios with the older rules by section name (`stop_and_go.csv`, older versions) keep working: the tab shows a warning and a
  button to remove them.

## Hooks in the rest of the plugin (search `[stop and go]`)

| File | Hook |
|---|---|
| `engine/config.py` | `f_stop_and_go_id` |
| `engine/network.py` | reads the optional field `stop_and_go_id` (empty if absent) |
| `engine/simulation.py` | `_stop_and_go_cells(rule)`: sections of a rule, by id (or by name for the older rules) |
| `engine/scenario.py` | `stop_and_go_plan` (load / save / inputs stamp), `stop_and_go_rules()` merging both kinds of rules |
| `engine/config.py` | also the setting `use_stop_and_go` (default True) |
| `modules/run/tab.py`, `modules/run/tab_run.ui` | tick box *Use Stop && Go* (shown when a plan or older rules exist) |
| `modules/results/tab.py` | `StopSigns.show(...)` in `_show_step` (the animation) |
| `ui_config.py` | icon `stop_signage`, icon `eye`, style `stop_and_go` |
| `qgis_layers.py` | `DERIVED`: `find_layers` ignores the layers with this property (the filtered layer of the sections is not the network layer) |
| `q_dyna_flow_code.py` | imports `TabStopAndGo` |

To remove the feature: delete this folder and the hooks above.

## Later

Cycle start / stop times based on field values (e.g. density) of other sections.
