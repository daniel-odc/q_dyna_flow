# Static outputs

The static assignment (route choice) puts the whole demand of each OD pair on its path(s), without time: it shows
**where the people go**, not when. Its results are written by *Run static* or *Run dynamic* (Run tab). Each radio button
loads the layer of the scenario selected in the scenario list (if it is not on the map yet), styles it and shows it
alone among the result layers; the sections are labelled with their value below the scale set in the symbology
settings (the same scale as the labels of the Network tab).

## Outputs

- **Static assignment**: the people assigned to each section by the route choice, both directions together (field
  `static`).
- **Static per direction**: the people assigned to each section in each direction, drawn on either side of the
  section (fields `static_d1`, in the drawing direction of the section, and `static_d2`, the opposite one). A
  direction nobody takes is not drawn.
- **Static clearance time**: the time needed to clear the people assigned to a section at its flow rate capacity
  (field `static_clearance_time`, in seconds): `people / (flow rate x width)`. The two-way flow rate is used when the
  minor direction carries more than 2 % of the people. The connectors have none. It is a lower bound of the time the
  section takes in the simulation (no queue, no interaction between the sections).

## Routes

Available if the run saved the routes (*Save route file* ticked in the Run tab) and there are at most 10,000 of them
(above, the routes file has no geometry).

The **Routes** radio button shows the frame below and replaces the other outputs on the map (choosing another output
hides the routes). It shows the paths of one OD pair, keeping the zoom of the map when they are all in view (else the map moves to them): red lines with an arrow head at their end (the destination), each
labelled with the people taking it (the demand of the OD pair times the share of the path).

- Type in the **Origin** and **Destination** boxes to search them (choosing an origin lists its destinations and
  shows the first one).
- The **previous** and **next** buttons browse the OD pairs one by one (the first follows the last).

The text under the boxes gives the position of the pair in the list, its people and its number of paths.

## Warnings

- *The inputs changed after this run*: a file of the scenario (OD matrix, profiles, curves, settings...) or one of its
  layers was modified after the results were written. They are still shown, but may not be those of the inputs now:
  run the scenario again.
- OD pairs without route, or from a node to itself: their people are **not assigned**, the pairs are listed.
- *The last run failed*: the results shown are those of the run before.
