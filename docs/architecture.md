# Architecture

The engine (`q_dyna_flow/engine`) is a pure Python package: it never imports QGIS, so it runs in
scripts, notebooks, tests and the plugin alike. It relies on numpy, scipy, pandas, shapely and
geopandas, all shipped with QGIS.

## Data flow

```
 network layer ─┐                                     ┌─> networkAfterSP / sections layer
 OD-node layer ─┼─> RouteChoice ──> RouteChoiceResult ┼─> pathsListFile / routes layer
 OD matrix     ─┤   (graph.py,        network + paths │
 speed curves  ─┘    route_choice.py)                 ▼
                                               CellNetwork (cells.py)
 demand profiles ─┐                                   │
 flow/density ────┼──────────> DynamicAssignment (simulation.py) ──> DynamicResult
 stop and go ─────┘                                                        │
                                                    PeakAnalysis (analysis.py)
                                                                           │
                                     peak / dynamic / summary files, cells & dynamic layers
```

`Scenario` (`scenario.py`) chains these steps, reading legacy SENSE scenario folders and writing
outputs in the legacy formats (`io/legacy_*.py`) or as a GeoPackage (`io/gis.py`).

## Main classes

| Class | Module | Role |
|---|---|---|
| `Network` | `network.py` | Section attributes as numpy arrays indexed by record id |
| `ODNodes`, `ODMatrix`, `DemandProfiles` | `demand.py` | The demand |
| `SpeedDensityCurves`, `FlowDensityTable` | `curves.py` | Behavioural curves |
| `NodeGraph`, `LegacyDijkstra`, `ExactDijkstra` | `graph.py` | Nodes, links, shortest path trees |
| `Path` | `paths.py` | A route with its share of an OD demand |
| `RouteChoice` → `RouteChoiceResult` | `route_choice.py` | Static assignment |
| `ManualPaths` | `manual_paths.py` | Routes forced through intermediate nodes |
| `CellNetwork` | `cells.py` | Cells and (cell, path) entries |
| `StopAndGo` | `stop_and_go.py` | Flow factors of periodically closed sections |
| `DynamicAssignment` → `DynamicResult` | `simulation.py` | Cell transmission model |
| `PeakAnalysis` | `analysis.py` | Indicators |
| `Scenario` | `scenario.py` | Orchestration, legacy folders, outputs |
| `FieldMap`, `RouteChoiceSettings`, `DynamicSettings` | `settings.py` | Parameters |

Every numeric convention inherited from the C++ code (C rounding, integer truncation, string
parsing) lives in `_numeric.py`.

## Route choice

1. **Nodes.** Section ends closer than 5 mm are merged. OD nodes are created first, so node `i` is
   OD node `i`; other nodes are numbered in the order of the sections (start, then end).
2. **Links.** Each section gives a link in both directions, except one-way sections (field
   `ONE_WAY` not empty) which are blocked against their drawing direction. When several sections
   join the same two nodes, only one of them can be used (a warning is given).
3. **Shortest paths.** Link cost = length / speed. For each split coefficient *c* (e.g. 0.5, 0.3,
   0.2), every OD pair gets its shortest path and *c* times its demand is loaded on the sections;
   then the speed of loaded sections becomes `free speed × factor(static density, type)` and the
   next iteration may find other routes. A route found again adds its coefficient to the existing
   path.
4. **Manual paths** replace every computed path of their OD pair. Each leg between consecutive
   intermediate nodes follows the free-speed shortest path.
5. **Outputs.** Static assignment per section and per direction; path length and free-flow travel
   time *without* boundary sections (the OD connectors).

## Dynamic assignment

### Cells

Each section used by a path is split into cells of length `dx = free speed × dt`, so a person
walking at free speed crosses one cell per time step. The number of cells is the rounded ratio
of the (planar) section length to `dx`. Boundary sections and unused sections are one cell. Each
cell has:

* `max population = max density × width × dx`,
* flow capacities per time step `FR_LIM_1W × width × dt / 60` (and 2W for bi-directional flows).

The population of each cell is tracked **per path**. An *entry* is a (cell, path) pair; entries
are stored in flat numpy arrays sorted by cell then path, with the indices of the previous and
next entry of the same path. Every step is a set of vectorised operations on these arrays.

### Time step `t`

With `P(e)` the population of entry `e` at `t-1`, `P(c)` the population of cell `c` and
`C_d(c)` the actual capacity of cell `c` in direction `d`:

1. **Outflow demand.** `U_d(c) = Σ P(e)` over the entries of `c` in direction `d`. Each entry offers
   `O(e) = P(e) × min(1, C_d(c) / U_d(c))`.
2. **Inflows.** The demand entering entry `e` is the offer `O` of the previous entry of the same
   path, or `demand(path) × profile(t)` for the first cell of the path. The total demand of a cell
   is capped by its spare space `max population − P(c)`, shared in proportion to the demands
   (the demand of first cells is not capped).
3. **Populations.** `P'(e) = P(e) + I(e) − I(next(e))`; at the end of the path the outflow is
   `min(1, C_d(c) / P_d(c)) × P(e)`.
4. **Capacities for the next step.** With `s_d` the share of people walking in direction `d`:
   if both directions carry more than 2 % of the population the bi-directional capacity applies
   to both (`s_d × FR_2W`), otherwise the dominant direction gets `s_d × FR_1W` and the other
   `s_d × FR_2W`. With the method *Speed function of density* a factor `f(density, s_d, type)`
   from the flow/density table multiplies the flow (`C_d = min(f × P_d, capacity)`) and the speed.
   Stop-and-go factors (0 when stopped) multiply `f`.

The loop ends when the last profile interval has been injected and fewer than 0.001 people remain.
The clearance time is `(last step − 3) × dt` (the first and last boundary cells are not counted).
If no one moves for 10 steps after the last entry, opposite flows block the network: the
simulation stops (*stuck* flag).

### Indicators

`PeakAnalysis` computes, per cell: maximum population / density / flow rate and when they occur,
values at the network peak time (maximum population in non-boundary cells), clearance time, time in
queue and time at each level of service (Fruin densities); and for the network: maximum queue,
time with queues, time at each level of service weighted by the population.

## Design choices

* **Numpy arrays over objects in the hot loops.** `Network`, `CellNetwork` and the solver use arrays
  indexed by record id; `Path` objects are only used outside the time loop.
* **Faithfulness first.** The `legacy` flag (default `True`) reproduces the original results,
  including known quirks, so that past studies can be re-run identically. Each quirk is isolated and
  documented in [legacy_differences.md](legacy_differences.md); `legacy=False` gives the corrected
  behaviour.
* **Same summation order.** Sums are accumulated in the order of the original loops
  (`np.bincount` on sorted entries, sequential `cumsum`) so that results match to the last digits.
* **Files are optional.** Every class can be built in memory (see the tests); the legacy files are
  just one way to create them.
