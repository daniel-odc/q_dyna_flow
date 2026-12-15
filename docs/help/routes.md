# Routes

The tab shows the **route choice algorithm** of the scenario (set in the Run tab) and has two frames: the routes the
algorithm found (*Current routes*) and the paths you force through points (*Forced routes*).

## Current routes

**Compute routes** runs the route choice (the same as the first step of a run) and lists the paths: origin,
destination, people, share, profile, length and travel time. Search the **origin** and the **destination** of an OD pair
(type to search), browse the OD pairs one by one with the **previous / next** buttons, or select a row of the table: the
routes of the pair are drawn on the map (red lines with an arrow head at the destination, labelled with the people
taking each path; the zoom is kept when they are all in view, else the map moves to them). The previous / next buttons are
greyed until the routes are computed. It is the same widget as in the *Routes* output of the Results tab.

## Forced routes

A forced path goes from an origin to a destination **through via points** (each taken to the nearest node of the
network, the legs between them being shortest paths at free speed). The forced paths of an OD pair **replace** the paths
of the algorithm for this pair.

- **Add** / **remove** a path; **previous** / **next** show the forced paths one by one on the map: the origin node
  (green), the destination node (red), the via points (blue) with their order as label, and the route the path follows
  (dashed orange line). The styles are `styles/manual_path.qml` (points) and `styles/manual_route.qml` (route): they can
  be changed.
- The first column of the table is the **number of the path**: click it to select the row and show the path on the map,
  with the other forced routes of its OD pair (50 % transparent), the shortest path for the share missing when the
  pair is completed (see the warnings), and the share of every route as label.
- **Origin** and **destination**: OD ids. **Demand**: the full demand of the OD pair (100 %) from the OD matrix, not
  editable; right-click it and choose *Update demand* to edit it once, which updates the OD matrix. **Share**: the share
  of the demand of the OD pair taking this path (`70%`). **Profile**: the demand profile, chosen among the profiles of the
  scenario. **Via points**: `lat, lng; lat, lng` (WGS84, the points are kept in the CRS of the network).
- **Right-click** the origin or the destination cell, then *Pick on map*: click the OD node on the map. Right-click the
  via cell, then:
  - *Pick on map*: click the via points on the map, one after the other (right-click: done, Esc: stop);
  - *Delete via points*;
  - *Re-order via points*: the path is shown, then click its via points on the map in their new order (right-click:
    apply with the points not clicked after the others, Esc: cancel).

### Warnings

- When the shares of the forced paths of an OD pair **do not sum to 100 %**, a warning box says so. If the sum is below
  100 %, tick **Complete share on shortest path**: the share missing then takes the route(s) returned by the algorithm
  for this pair (in the proportions of their own shares). Otherwise the demand of the pair is not all assigned.
- When no route exists with the via points of a path (or an OD id is not an OD node), a warning box names the path.
- When the via points make a path **go back through a section** (a U-turn: the simulation does not allow a path to go
  through the same section twice), a warning box names the path and the section(s) by their fid, and a message box appears when a via point picked on
  the map causes it.

The Run tab, *Static parameters*, has a tick box **Use forced routes** when there are forced paths: ticked (the default), the
assignment uses them; unticked, only the algorithm does.

The forced paths are saved with the scenario (`manual_paths.csv`, with the column `complete`).
