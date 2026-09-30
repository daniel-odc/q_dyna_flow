# Differences with SENSE

Q Dyna Flow has two modes, selected with the `legacy` flag of `RouteChoiceSettings` and
`DynamicSettings` (`--corrected` on the command line):

* **legacy mode** (default): reproduces the original C++ engine, including the quirks listed below,
  so that past studies give the same results;
* **corrected mode**: fixes these quirks.

## Quirks reproduced in legacy mode and fixed in corrected mode

| # | Where | Legacy behaviour | Corrected behaviour | Impact |
|---|---|---|---|---|
| 1 | Route choice | Dijkstra selection rule: a vertex only replaces the current candidate if it is **more than 1 s** closer, so when two routes are within about 1 s the longer one can be kept | exact Dijkstra (scipy) | Can change routes on real networks with many near-equivalent alternatives: 48 of 713 paths on the Eiffel Tower network. Clearance times were unchanged on the tested projects |
| 2 | Network | Elevation of intermediate vertices = `fraction × Zend` (ignores `Zbeg`) | `Zbeg + fraction × (Zend − Zbeg)` | 3D length of sloped sections drawn with intermediate vertices |
| 3 | Route choice → dynamic | Values rounded to the precision of the intermediate files (`networkAfterSP`, `pathsListFile`: e.g. speed to 0.01 m/s, path share to 0.001) | full precision | Tiny |
| 4 | Dynamic | Initial population of a cell shared among its paths, but all of it counted in the direction of the **last** path of the cell | direction of each path | Bi-directional capacities of cells with an initial population |
| 5 | Dynamic | Demand entering at t = 0 **replaces** the initial population allocated to its path in its first cell | added to it | Scenarios combining POP_INIT on an origin connector and an immediate departure |
| 6 | Dynamic | Stop and go end time shorter than the time step replaced by 1439 s (00:23:59; 23:59:00 was intended) | 23:59:00 | Stop and go files without end time |
| 7 | Dynamic | Jam detection disabled as soon as the ARG file references a stop and go file, even an empty one | disabled only when stop and go rules exist | Scenarios with opposite flows blocking each other |
| 8 | Analysis | Network *time spent at each level of service* sums running totals (1, 2, 3... steps) instead of time steps | sums time steps | Only the summary lines `TIME SPENT AT LoS X` |
| 9 | Analysis | Clearance time of a cell that never exceeds 0.1 people (but more than 0.01) takes the value of the previous cell | 0 | A few cells with very small flows |
| 10 | Analysis | Path "rounded length" uses the reference cell length (max speed × dt) for every cell | actual cell lengths | Only the rounding error columns of `pathsListFile.csv` |

## Kept in both modes

* Clearance time = (last step with people − 3) × dt: the first and last boundary cells are not
  counted.
* The static assignment used to update speeds in the multi-path route choice starts from `POP_INIT`.
* The flow rate columns of `network_final_dynamic.csv` are in ppl/m per exported period (not per
  minute), and `CAT_CLEAR_TIME` always rounds up to the next category.
* Densities beyond the flow/density table use its last row; types without flow/density curve use a
  factor 1, types without speed/density curve a factor 0 (the section is then avoided by the next
  multi-path iterations).
* A cell with an initial population but no path through it keeps its population (warning).

## Not reproduced

* **Ties between time steps.** The original executable is a 32-bit build computing with 80-bit x87
  registers: results differ from ours in the last binary digit. This is invisible in the printed
  values, except when several time steps have the same value up to that digit (plateaus of
  population at capacity, stop and go cycles): the *time* of the maximum (`TIME_MAX_POP`, peak time
  and the values at peak time) can then be another step of the plateau. The validation checks that
  the reference time is also a maximum of our series.
* `criticalDensity` of the peak file was uninitialised memory in C++; it is written as 0.
* Summary times computed from 0/0 were printed as negative garbage; they are 00:00:00.
* Geometries of cells (split sections) are computed with shapely (cut every `dx` along the line,
  the last cell taking the remainder); the original algorithm placed the cut points slightly
  differently on curved sections. They are only used for display.

## Error handling

| Situation | SENSE | Q Dyna Flow |
|---|---|---|
| OD pair without route | message, outputs not written | `NoRouteError` listing the pairs |
| U-turn created by a manual path | outputs written, error code | route choice outputs written, then `UTurnError` |
| Simulation time too short | message, no outputs | `SimulationTimeTooShortError` with the partial result |
| OD pair from a node to itself | empty path, crash of the dynamic | pair ignored with a warning |
| Path going twice through a cell | undefined | `UTurnError` |
| Assignment method `FDM` (experimental) | ran the population-based method with modified inputs | `InputDataError` (not supported) |
