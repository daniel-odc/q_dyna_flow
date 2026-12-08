# OD profiles

> **Dynamic assignment only.** The OD profiles are used by the dynamic assignment, not by the static
> assignment (route choice and static volumes). If you only run static assignments, you can ignore this tab and
> the *Profiles* tab.

Each cell gives the **departure profile** followed by the demand of an OD pair (origin in rows, destination in
columns): the ID of a profile of the *Profiles* tab, i.e. how the demand of the pair is spread over time.

- **0** (default): the ASAP profile, the whole demand of the pair leaves as soon as it can (at the start).
- **1, 2...**: the profiles added in the *Profiles* tab. An ID that is not defined there is shown in red.

Below the table, the warnings: profiles used here but not defined in the *Profiles* tab (red), profiles defined
there but followed by no OD pair (orange).

The table always has the shape of the OD matrix: rows and columns are added or removed with those of the matrix
(new OD pairs: profile 0). When profiles are moved or deleted in the *Profiles* tab, the IDs of the cells follow.

## Editing

- Type a profile ID in a cell (empty: 0).
- *Ctrl+C* copies the selected cells (to paste them in a spreadsheet); *Ctrl+V* pastes a block copied from a
  spreadsheet from the current cell; *Delete* sets the selected cells to 0.
- **Right-click on an origin (row) or destination (column) header** > *Apply profile to all destinations...* (origins
  for a column): choose a profile in the list, it is set on the whole row (column), also the OD pairs not shown
  when the table is a subset of a large matrix.
- **Restore previous OD profiles**: the OD profiles as saved before the last change, one change back per click
  (the last 10 changes of the session).

For a large matrix, the table shows a window of the first 100 origins x 100 destinations (ascending OD ids); the
*Origins* and *Destinations* search boxes work as in the *OD matrix* tab (an OD id, or ids and ranges, then *Show*).

The profile of the forced routes (Routes tab) of an OD pair follows its OD profile: changing the OD profile of a pair
changes the profile of its forced routes.
