# Model

## Network

Sections are lines with a width, a maximum density, maximum flow rates for uni- and
bi-directional flows (ppl/m/min) and a free walking speed. Connector sections (type 0, `config.CONNECTOR_TYPE`) connect
the OD nodes to the network. Section ends closer than 5 mm are the same node. The length includes the
slope between ZBEG and ZEND.

## Route choice

Each OD pair takes the shortest path in travel time (length / speed). With split coefficients
(e.g. 0.5, 0.3, 0.2) the assignment is repeated: after each iteration, the speed of the loaded
sections becomes `free speed × f(static density)` (speed/density curves), so later iterations may
find other routes; each iteration carries its share of the demand. Manual paths, forced through
given points, replace the paths of their OD pair. Path lengths and travel times exclude connector
sections.

## Dynamic assignment

Each section used by a path is cut into cells of length `dx = free speed × dt`: a person walking at
free speed crosses one cell per time step. A cell stores up to `max density × width × dx` people
(connector cells: unlimited) and lets out up to `FR × width × dt / 60` people per time step.

People are tracked per (cell, path). At each step:

1. each (cell, path) offers its people to the next cell; per cell and direction, offers are capped by
   the cell capacity, shared in proportion to the populations;
2. each cell accepts the offers it receives, capped by its spare space, shared in proportion to the
   offers; people entering the network are never capped;
3. `population(t) = population(t−1) + inflow − outflow`;
4. capacities of the next step: when both directions carry more than 2 % of the people, each
   direction gets its share of the bi-directional rate (FR_LIM_2W); otherwise the main direction gets
   the uni-directional rate (FR_LIM_1W). With flow/density curves, a factor
   `f(density, share of the direction)` multiplies the flow (`min(f × people, capacity)`) and the
   speed. Stop and go rules set this factor to 0 while a section is closed.

The simulation stops when all the demand has entered and the network is empty, or when nobody has
moved for 10 steps outside stop and go closures (opposite flows blocking each other).

## Demand profiles

A profile gives the share of the OD demand entering in each interval. A share of 100 % enters at the
start of its interval; other shares are spread evenly over the interval (or linearly towards the next
interval with smoothing). With *offset walk time* each path is delayed so that the profile describes
arrivals rather than departures.

## Indicators

* **Clearance time**: from the moment people enter the network until the last one leaves it.
* **Peak time**: time step with the most people in the network (connectors excluded).
* Per cell: maximum population / density / flow rate and when they occur, values at the peak time,
  clearance time, maximum queue and time with a queue (people unable to leave during a step), time
  at each Fruin level of service.
* Network: share of the person-time spent at each level of service, maximum queue, time with queues.
