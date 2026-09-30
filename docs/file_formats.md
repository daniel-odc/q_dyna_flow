# File formats

Q Dyna Flow reads and writes the SENSE files unchanged, so existing projects, QGIS styles and
post-processing keep working. All tables are `;`-separated text without quoting rules (WKT
geometries contain commas, never semicolons); written rows end with a `;`.

## Inputs

### Network layer

Any line layer (shapefile, GeoPackage...) or a legacy csv with the WKT geometry in the first column.
Field names are those of the ARG file / `FieldMap` (case insensitive):

| Field | Required | Meaning |
|---|---|---|
| `ID` | yes | section identifier |
| `TYPE` | yes | 1–999; `1` = boundary (connector between an OD node and the network) |
| `WIDTH` | yes | effective width (m) |
| `DENS_LIMIT` | yes | maximum density (ppl/m²), e.g. 4 |
| `FR_LIM_1W` | yes | max flow rate for uni-directional flows (ppl/m/min), e.g. 82 |
| `FR_LIM_2W` | no | max flow rate for bi-directional flows (default `FR_LIM_1W`) |
| `FREE_SPEED` | yes | walking speed (m/s) |
| `AREA` | yes (may be empty) | area (m²); `length × width` when below 0.1 |
| `POP_INIT` | no | people on the section at time 0 |
| `STATUS` | no | non-empty = section ignored |
| `ONE_WAY` | no | non-empty = can only be walked in its drawing direction |
| `NAME` | no | used by stop and go rules |
| `Zbeg`, `Zend` | no | elevation of both ends (m), for the 3D length of stairs and ramps |

Fields of the first SENSE version (`FR_LIMIT`, `MAX_DENS`, `SURFACE`) are renamed automatically,
and an empty `FR_LIM_2W` field is ignored.

### OD-node layer

Point layer with an `OD_ID` field.

### OD matrix (`OD_matrix.csv`) and OD profiles (`OD_profiles.csv`)

First row: destination ids, first column: origin ids. `OD_profiles.csv` has the same layout and
gives the profile (row index in the profile list, starting at 0) of each pair; if missing, every
pair uses profile 0.

### Demand profiles (`profiles_list.csv`)

First row: a label then the start time of each interval in minutes (regular intervals). Each next
row: a label then the share of the demand entering during each interval. A share of exactly 1
enters at the first time step of its interval; other shares are spread evenly (or linearly with
`smoothProfile`).

### Speed/density curves (`staticSpeedDensityCurves.csv`)

First row: a label then section types; next rows: density then the speed factor of each type.
Linearly interpolated, constant outside the table. Types without a curve get a factor 0.

### Flow/density curves (`flowDensityCurves.csv`)

One block per section type:

```
TYPE;2
Density / factor;0;0.5;1          <- share of people walking in the direction
0;1;1;1                           <- density; factor for each share
0.2;1;1;1
...
```

Interpolated on a 0.01 × 1 % grid. Beyond the largest density of the file the last row is used.

### Manual paths (`manualPaths.csv`)

`from;to;perc path;profileID;Intermediate nodes;Coordinates` — nodes separated by `_`, coordinates
as `x y` pairs separated by `_` (used to find the nodes again when the network changes).

### Stop and go (`stopAndGo.csv`)

Header row then `name;start;end;stop;go` in minutes: every cell of the sections named `name` is
closed during `stop` minutes then open during `go` minutes, from `start` to `end`.

### ARG files

`ARG_SP.arg` (route choice) and `ARG_MESO.arg` (dynamic assignment): `PARAM_NAME;PARAM_VALUE;COMMENTS`.
See the SENSE documentation (appendix B) for the keys; `Scenario.from_legacy_folder` reads them.

## Outputs

| File | Content |
|---|---|
| `networkAfterSP.csv` | network with node ids, lengths, static assignment (`STATIC_ASS`, `STATIC_D1/D2`) and static clearance time (`CLEAR_STAT`, minutes) |
| `pathsListFile.csv` | one row per path: OD, demand, share, profile, nodes, sections, length, travel time (boundaries excluded), and after the dynamic assignment the length once split into cells |
| `routes_visualisation.csv` | one line geometry per path |
| `network_final_peakHour.csv` | one row per cell: clearance time, maxima, values at peak time, time at each level of service, queues |
| `network_final_dynamic.csv` | one row per cell and exported time step (only cells with people or flows): density, population, flows, flow rates, speeds, queue, stop-and-go state |
| `output_Summary_MESO.txt` | parameters, peak time, clearance time, weighted time at each level of service, queues |
| `results.gpkg` (optional) | layers `sections`, `routes`, `cells` and table `dynamic` (join on `cell`) |

Units: populations in people, densities in ppl/m², flow rates in ppl/m/min (except the `FLOW_RATE`
columns of the dynamic csv: ppl/m per exported period, as in SENSE), times as `HH:MM:SS` or seconds.
