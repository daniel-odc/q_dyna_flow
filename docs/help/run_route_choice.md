# Route choice

The route choice decides which **paths** the demand of each OD pair takes through the network. It is the first
step of every run, and its result is the **static assignment**: the demand on each section, whatever the time. The
dynamic assignment then moves the people or vehicles along these paths over time.

## Algorithms

- **Shortest path**: all the demand of an OD pair takes its shortest path.
  - *by travel time* (default): the fastest path, with the free speeds of the sections;
  - *by distance*: the shortest path in length, whatever the speeds.

  Simple and fast: a good start, and enough when the network has no real alternative routes.
- **Multi-paths**: the demand of an OD pair is split between several paths. The first share goes on the shortest
  path, the second on the next shortest one, and so on (see the help button next to the table). The paths avoid
  the sections already loaded when *Static behaviour* speed / density curves are defined.
- **Equilibrium** (greyed: not implemented yet): the demand spread between the paths of an OD pair so that none is
  faster than the others, given the congestion the demand itself creates.

## Good to know

- OD pairs **without a route** (OD nodes not connected to the network) and the demand from a node **to itself**
  are not assigned: a warning in the log console gives their number and the people not assigned, and the run goes
  on with the other pairs.
- **Manual paths** (*Routes* advanced module) replace the paths of their OD pair, whatever the algorithm.
- The parameters are saved with each scenario: when running several scenarios, each one uses its own.
