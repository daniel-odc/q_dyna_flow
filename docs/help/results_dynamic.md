# Dynamic outputs

The dynamic assignment simulates the people (or vehicles) moving along their paths over time, by cell (a section is
cut in cells as long as "free speed x time step"). Its results are written by *Run dynamic* (Run
tab). Each radio button loads the cells layer of the scenario selected in the scenario list (if it is not on the map
yet), styles it and shows it alone among the result layers; the cells are labelled with their value below the scale
set in the symbology settings (the same scale as the labels of the Network tab).

## Aggregated

One value per cell for the whole simulation, labelled **per section**: the label of a section is the largest value
of its cells (so it is shown even if the cells are too small to carry a label). Densities are labelled to 0.1, the
other indicators to the unit:

- **Max density**: the largest density the cell reached. Coloured by level of service (A to F, then Q), the upper
  densities of the levels are set in the dynamic settings of the Run tab.
- **Max queue**: the largest number of people (vehicles) that could not leave the cell in a step.
- **Peak time density**: the density of the cell when the network holds the largest number of people, same colours
  as the max density.
- **Max flow rate** (**Max throughput** for a cars scenario): the largest flow leaving the cell, both directions.
- **Clearance time**: the time of the last step with people in the cell.

## Animated

**Video**: the density of the cells at each time step on the map (level of service colours, connectors left out).
The controls are centred, the slider below them follows the time steps and can be moved to choose one (its time is
shown at its right).

- **Play**: the map shows the evolution of the density with time, a new time step every 1 / *video speed* seconds
  (the time steps per second set in the settings of the video, the gear button on the right), and the simulation time
  (HH:MM:SS) at the top right of the map. The button becomes **Stop**, which stops the video where it is; the video
  restarts from the beginning if it had reached the end.
- **Previous** / **next**: the density at the previous / next time step. **Restart**: the first time step.
- **Dots** (a box of the video settings, saved in the scenario, ticked for a new scenario): dots move along the links, beside the density colours, to the right of
  the direction of the flow (a second line on the other side where people also go the other way, pedestrians). The
  dots go fast where the flow is free (level of service A) and almost stop in a jam (F, Q). They are schematic: not the
  people or the vehicles, and their speed is on the screen (the same at any scale), not in metres per second. Dots and
  colours need nothing more than the dynamic table; with dots, a large model is drawn more slowly (about 0.1 s more per
  20,000 cells in view: zoom in to play it faster).
- **Settings** (gear), saved in the scenario: the *video speed*, the *start time* (the time label shows the simulation time from it: with a
  start time 08:00:00 and a time step of 1 s, the label shows 08:00:00, 08:00:01...) and the *position* of the time
  label on the map (top-right, right, bottom-right, bottom, bottom-left, left, top-left, top) and the *Dots* (below).
  **Clear** (brush):
  removes the time label and the stop signs from the map (they are also removed when the plugin is closed).
- Choosing an output of the *Aggregated* tab, or of the static outputs, replaces the video on the map.

**Time series**: the outputs of the cells **selected on the map** (select them in the video layer or in an aggregated
output) along the simulation. Tick the outputs on the left (density, population in each direction, queue, flow rate,
speed); with outputs of different units there are two Y axes (the first unit on the left, the others on the
right). The time axis shows MM:SS, or HH:MM:SS if the simulation lasts more than one hour. A cell is named in the legend by its name (the name of its section), else by its id. At most 12 cells are plotted.

## Warnings

- *The inputs changed after this run*: a file of the scenario or one of its layers was modified after the results
  were written. They are still shown, but may not be those of the inputs now: run the scenario again.
- *The network is blocked by opposite flows*: nobody could move any more (people crossing in opposite directions on a
  section blocked each other): the simulation stopped, the clearance times are not valid. The message (message box,
  console, warnings of the Results tab) gives the stop time, the **blocked sections** (their `fid` in the network
  layer: the cells where both directions are occupied when the simulation stops) and the **OD pairs** of the people
  stuck there, with their number. The `fid` cannot be edited in the network layer loaded by the plugin. In a cars scenario the links are one way, so
  there are no opposite flows: the message reads *The network is gridlocked* (vehicles blocking each other), the
  blocked sections are the cells full of vehicles (90 % of their max population or more) and the OD pairs are those
  of the vehicles stuck there.
- *The last run failed*: for instance the simulation time was too short (people were still in the network at the
  max simulation time: increase it, Run tab). The results shown are those of the run before.
