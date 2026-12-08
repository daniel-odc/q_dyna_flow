# Run

A scenario is run in two steps: the **static assignment** (route choice: the paths of the OD pairs and the demand
on each section, over the whole demand) and, optionally, the **dynamic assignment** (the simulation of the people
or vehicles moving along these paths over time, with the demand profiles). The parameters of each step are set in
its own frame, for the current scenario.

## Static parameters

**Route choice algorithm**

- **Shortest path**: all the demand of an OD pair takes its shortest path, **by travel time** (default, at free
  speeds) or **by distance**.
- **Multi-paths**: the demand of an OD pair is split between several paths, in the shares given in the table (see
  the help button next to it): the first share on the shortest path, the second on the next one, and so on.
  *Max number of paths per OD* sets the number of shares (the table follows as you type it); the *Sum* column is
  green at 100 %, red otherwise, and the *100 %* button scales the shares to 100 % keeping their proportions.
- **Equilibrium**: the demand spread between the paths so that none is faster than the others (*max number of
  paths per OD*). **Not implemented yet**: greyed, it cannot be selected.

The help button of the row explains the route choice.

**Save route file**: ticked (default), the run writes the routes of the OD pairs (one line per path), which the *Routes*
output of the Results tab shows on the map. Above 10,000 routes the file is a table without geometry (much lighter: a
large model has millions of routes), and the routes cannot be shown on the map. Unticked, no routes file is written
and the *Routes* output is disabled.

Paths forced through points in the *Routes* module (advanced) replace the paths of their OD pair, whatever the
algorithm.

## Dynamic parameters

- **Simulation time step** and **Max simulation time**: see the help button of the frame.
- **Settings...**: advanced settings of the dynamic assignment:
  - *Levels of service A to F*: the upper densities of the levels of service (beyond F: Q), used to colour the
    results;
  - *Blocked after (steps)*: the simulation stops, the network being considered blocked, after this number of
    steps without any movement;
  - *Speeds and flow rates depending on the density*: applies the flow / density curves (*Dynamic behaviour*
    module) instead of constant speeds and flow rates;
  - *Smooth the demand profiles*: the demand varies linearly within each interval of the profiles instead of
    being constant;
  - *Profiles given as arrivals*: the profiles give the arrivals at the destinations: each path leaves earlier by
    its walk time (also set in the *Profiles* tab);
  - *Vehicle length* (cars): average length of a vehicle in a queue, which gives the max density of the sections.

The demand profiles are used by the dynamic assignment only (*Profiles* and *OD profiles* tabs).

## Running

- **Run multiple scenarios?** ticked: the scenario list gets a tick box per scenario, and the buttons run the
  ticked scenarios one after the other (else the current scenario).
- **Run static**: the route choice and the static assignment; the results are the static assignment layers
  (total and per direction) and the routes.
- **Run dynamic**: the static assignment then the dynamic assignment (there are no dynamic results without static
  ones); the results are the static assignment layers, the cells layer, which can be animated with the QGIS temporal
  controller, and the time series. Not available (greyed) for a scenario with more than 1000 OD pairs with a demand
  (`DYNAMIC_MAX_OD`): this limit is temporary.

Each scenario runs with **its own parameters** (those saved in its `scenario.json`), not with the ones shown for
the current scenario. The progress bar follows the scenarios; **Cancel** stops after the scenario running. The
parameters of each run and its messages are written in the log console (button to clear it); the Run tab stays
shown: open the *Results* tab to see the results.
