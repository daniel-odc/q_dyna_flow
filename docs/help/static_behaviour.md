# Static behaviour: speed / density curves

The route choice slows down the sections that the assigned demand loads: the speed of a loaded section becomes
`free speed x factor`, the factor being read in these curves at the **static density** of the section (the people or
vehicles assigned to it per m² for pedestrians, per km and lane for cars, as if the whole demand were in the network at
once). Later paths (multi-paths algorithm) may then avoid the loaded sections. Section types without a curve keep
their speed.

## Buttons

- **Default**: replaces the curves with those of the template of the scenario type (`templates/curves/<type>/static`).
- **Import...**: replaces the curves with those of a csv file: the densities in the first column, one column per
  section type (the `speed_curves.csv` format of a scenario folder).
- **Export...**: saves the curves as a csv file.

A warning shows the section types of the network (connectors and ignored links left out) that have no column.

## Chart and table

The chart draws one curve per section type: the share of the free speed kept (Y) as a function of the density (X).
The table holds the values, in the density unit of the scenario type; the curves are linear between its rows and
constant beyond them. The values can be edited, and copied (Ctrl+C) and pasted (Ctrl+V) from or to a spreadsheet; the labels and the number
of rows and columns cannot be changed (there is no button to add or remove them): the curves are loaded with *Default*
and *Import...*. A click on the first cell selects the whole table.

## Cars

The templates for cars are BPR curves (Bureau of Public Roads, 1964) of the road types 1 to 4; their formulas and
sources are in `docs/model.md` (*Cars: density curves*).
