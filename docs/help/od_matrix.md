# OD matrix

The demand from each **origin** (rows) to each **destination** (columns), identified by their OD id (field
`od_id` of the OD-node layer). Every OD node is an origin and a destination. A **blank cell** is an OD pair with no
record (no demand); **0** is a record of a null demand. Typing a value in a blank cell creates the record; clearing
a cell (empty text or *Delete*) deletes it.

Only the records are saved, at once after every change, in `od_matrix` (columns `origin`, `destination`, `volume`)
and `od_profiles` (columns `origin`, `destination`, `profile_id`, the pairs that do not follow profile 0). The files
are CSV files below a number of OD pairs and Parquet files from it on (*Settings > Matrix settings*, 1000 by
default); a scenario opened with files in the other format is converted.

## Creating the matrix

- **Tables from OD nodes** (shown while the matrix is empty or has no volume): a blank matrix, with one row and one
  column per node of the OD-node layer.
- **Import matrix file**: csv, xls, xlsx or dbf file, either
  - **columns**: one row per OD pair, with a field of origins, a field of destinations and a field of volumes,
    chosen in the dialog (other fields ignored; a pair given twice is summed);
  - **square**: first column = origins, first row = destinations, cells = volumes.

  OD ids are integers, volumes positive numbers (empty cells: 0, decimal comma accepted). The imported matrix
  replaces the current one.

## Editing

- **Restore previous matrix**: the matrix (and the OD profiles) as saved before the last change; each click
  goes one change back (the last 10 changes of the session, per scenario).
- **Cells**: type a value (empty: 0).
- **Totals** (blue, first row and column): the total attracted by each destination and emitted by each origin.
  Editing a total scales the cells of its row or column to reach it (a row of zeros gets it evenly, the pair
  from the node to itself left out). The total turns **green** if it was decreased, **red** if increased.
- **Right click on an OD id**: *Zoom to centroid* (the map centred on the OD node), *Add row* / *Add column*
  (new OD id, of zeros), *Delete row* / *Delete column* (once confirmed).
- **Copy / paste**: select cells and press *Ctrl+C* to paste them in a spreadsheet; select a cell and press
  *Ctrl+V* to paste a block copied from a spreadsheet from this cell (the cells of the totals are not pasted);
  *Delete* sets the selected cells to 0.

## Checks

The orange box (click it to unfold) lists the origins and destinations missing from the OD-node layer, and those
not connected to the network: no end of a connector section (type 0) within the node tolerance.

## Large matrices

Beyond 1000 origins or 10 000 cells, a window of the first 100 origins x 100 destinations (in ascending order of OD
id) is shown, also right after a matrix file is imported: type an OD id (shown from it) or OD ids and ranges
(`12, 20-35`) in *Origins* and *Destinations*, then *Show*. The totals are those of the whole matrix. The OD profiles
tab has its own *Origins* and *Destinations* search boxes.

## Show nodes attributes

Style of the OD-node layer on the map:

- *Raw style*: the base style of the OD nodes;
- *Emissions/Attractions*: circles sized by the total emitted + attracted by each node, pie of the emitted and
  attracted shares;
- *Origins*: the nodes emitting a demand, circles sized by the total emitted;
- *Destinations*: the nodes attracting a demand, circles sized by the total attracted.

The three styles share their scale (area proportional to the value, 15 mm for the largest total emitted +
attracted). The styles are the `styles/od_nodes_*.qml` files; the totals come from the matrix (fields
`qdf_emitted`, `qdf_attracted` and `qdf_total` joined to the layer, not written in it; largest totals in the layer
variables `qdf_max_emitted`, `qdf_max_attracted`, `qdf_max_total`). When no node can be shown, the status line
says why (no volume, or no OD id of the layer in the matrix).

Selecting a scenario ticks its network and OD-node layers in the layers panel and unticks those of the other
scenarios.
