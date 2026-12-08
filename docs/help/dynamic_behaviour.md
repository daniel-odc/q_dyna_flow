# Dynamic behaviour: flow / density curves

With *Speeds and flow rates depending on the density* ticked (Run tab, dynamic settings), the speed and the flow of
each cell of the dynamic assignment are multiplied at every time step by a **factor** read in these curves, one per
section type. The factor depends on

- the **density** of the cell (rows, in the density unit of the scenario type), and
- the share of **opposite flow** in the cell (columns): the people (vehicles) of the cell walking the other way, in %.
  0 % means everybody goes in the same direction; 50 % means as many people each way (the two flows slow each other
  most); 100 % is a cell where nobody goes in the direction considered. Behind it, the files hold the share of the
  direction (0 to 1): the share of opposite flow is `100 x (1 - share)`.

Without a curve, a section type keeps constant speed and flow rate.

**Cars**: the links are one way, so there is no opposite flow between cars and the factor depends on the density only.
The tab then looks like the static one: one curve and one column per road type (`flow_density.csv` of the scenario
folder), and no radio buttons.

## Buttons

- **Default**: replaces the curves of all the section types with those of the template of the scenario type
  (`templates/curves/<type>/dynamic`).
- **Import...**: replaces the curves with csv files (several at once): the `flow_density_type_<type>.csv`
  format, the densities in the first column and the shares of the direction in the first row; the section type is the
  number after `type_` in the name of the file, else the type shown.
- **Export...**: saves the curve of the section type shown as a csv file.
- **Section type**: one radio button per section type of the network or of the curves; the curve shown is the one
  selected (a type without curve is greyed: load it with *Default* or *Import*). The curves are loaded with these
  buttons only: the table has no button to add or remove a curve, a row or a column.

A warning shows the section types of the network that have no curve.

## Chart and table

The chart draws, for the section type shown, one curve per share of opposite flow, coloured from yellow (0 %, one
direction only) to dark purple (the most opposite flow): the factor (Y) as a function of the density (X). The table
holds the values; they can be edited, and copied (Ctrl+C) and pasted (Ctrl+V) from or to a spreadsheet (the labels
and the number of rows and columns cannot be changed). A click on the first cell selects the whole table. The curves are linear between the rows and columns, and constant beyond them.

## Cars

The templates for cars are the triangular diagram of Newell and Daganzo (alternative: Greenshields); their formulas
and sources are in `docs/model.md` (*Cars: density curves*).
