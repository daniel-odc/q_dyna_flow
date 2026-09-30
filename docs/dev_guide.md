# Developer guide

## Environment

Use the Python shipped with QGIS so that the same library versions are tested as those the plugin
will run with (numpy 1.26, pandas 2.2, geopandas 1.0, shapely 2.0, scipy 1.13 in QGIS 3.40). The
engine must keep working with these versions: no numpy 2-only API.

The repository is the plugin folder itself
(`...\QGIS3\profiles\default\python\plugins\q_dyna_flow`), so QGIS loads the working copy directly
(the *Plugin Reloader* plugin reloads it after a change).

## Tests

```bat
run_tests.bat
```

or, from the plugins folder:

```bash
python -m unittest discover -s q_dyna_flow/tests -t .
```

| File | Content |
|---|---|
| `tests/test_numeric_and_io.py` | legacy numeric conventions, text tables, ARG files |
| `tests/test_demand_and_curves.py` | profile splitting, curves interpolation |
| `tests/test_route_choice.py` | graph, shortest paths (incl. the legacy near-tie rule), manual paths |
| `tests/test_simulation.py` | cells, conservation of people, clearance times on a corridor |
| `tests/test_validation_scenarios.py` | the 17 SENSE validation scenarios against the C++ reference outputs |
| `tests/helpers.py` | in-memory networks for the tests |
| `tests/support/compare.py` | comparison of legacy output folders (also a command line tool) |

The whole suite runs in a few seconds. The tests use `unittest` only (pytest also runs them).

## Adding a reference scenario

1. Run the original executables with `tools/legacy_reference.py` (see [validation.md](validation.md)).
2. Copy `inputs/*.csv`, `inputs/*.arg` and `outputs/*` (except very large files) into
   `tests/data/validation/<name>/inputs` and `.../reference`, with the paths of the ARG files
   reduced to file names.
3. The test is created automatically for every folder containing `inputs/ARG_SP.arg`.

## Conventions

* The engine (`engine/`) never imports QGIS. Plugin code (UI, layers, tasks) lives outside it.
* Numeric conventions inherited from C++ go to `engine/_numeric.py`.
* A behaviour reproduced from SENSE but considered a defect is guarded by the `legacy` flag and listed
  in [legacy_differences.md](legacy_differences.md).
* Hot loops are vectorised with numpy; keep the summation order of the original loops when legacy
  results must be reproduced (`np.bincount` on entries sorted by cell, sequential `cumsum`).
* Logging with the standard `logging` module, logger names `q_dyna_flow.engine.<module>`.
* Docstrings in reStructuredText style (`:param x:`), comments sparse and explaining *why*.
