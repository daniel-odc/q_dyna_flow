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

**Flow rates the model cannot reach.** A cell accepts only its spare space at the start of the step,
so a cell passing `FR × width × dt` people (with `FR` per second) must hold at least twice as many:
`max density × free speed ≥ 2 × FR`. Otherwise the model passes at most `max density × free speed / 2`
on the section, and in a queue the populations alternate from one cell and one time step to the next
(a cell holding what it passes leaves the next cell little space), a pattern carried unchanged
downstream. Example: stairs at 0.5 m/s, max density 3 ppl/sqm and 66 ppl/m/min pass at most
45 ppl/m/min. The time step does not change this. The Network tab check warns about these sections
(connectors excepted; cars: max density `1 / vehicle length` per lane).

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

## Cars: density curves

The behaviour curves of the pedestrians (`Static behaviour` and `Dynamic behaviour` tabs) are replaced, for the cars
scenarios, by curves of the fundamental diagram of traffic. They are set per road type (link types 1 to 4: local road,
urban road, main road, highway; the connectors, type 0, have no curve) in veh/km/lane, from the free speed `v`
(km/h), the capacity `q` (veh/h/lane, the *throughput*) and the vehicle length `L` (m, 7 m by default, gap included).
The files are in `templates/curves/cars/static` and `templates/curves/cars/dynamic` (copy them in the folder of a
scenario, or use the *Default* button of the Static and Dynamic behaviour tabs), written by `engine/curves.py` (`write_cars_curve_files`; a test checks that they are the generated ones).

**Dynamic assignment** (`flow_density.csv`, *Dynamic behaviour* tab, to be used with *Speeds and flow rates depending
on the density*): the factor `f(k) = speed / free speed` applied to the speed and to the flow of a cell of density `k`
(the flow is `f x k x v`, so `f` is the speed-density relation of the diagram). The links are one way: there is no
opposite flow between cars, so the factor depends on the density only and the file has **one column per road type**
(like the static curves; the engine reads the same factor for both shares of the direction, which a pedestrian curve
has as columns).

* **Triangular diagram** (default; Newell 1993, Daganzo 1994, the diagram of the cell transmission model): free flow up
  to the critical density `kc = q / v`, then the flow falls linearly to zero at the jam density `kj = 1000 / L`
  veh/km/lane: `f(k) = min(1, w (kj - k) / (v k))`, with `w = q / (kj - kc)` the speed of the backward waves.
  The capacity is reached at `kc` and the vehicles stop at `kj` (the cells are full: the same maximum density as the
  cells of the model).
* **Greenshields** (1935; `templates/curves/cars/dynamic/`): `f(k) = 1 - k / kj`, the speed falls linearly with the
  density (the capacity of the diagram, `v kj / 4`, is above the throughput of the links, which then caps the flow).

| Type | Road | `v` (km/h) | `q` (veh/h/lane) | `kc` (veh/km/lane) | `w` (km/h) |
|------|------|-----------:|-----------------:|-------------------:|-----------:|
| 1 | Local road | 30 | 800 | 26.7 | 6.9 |
| 2 | Urban road | 50 | 1200 | 24.0 | 10.1 |
| 3 | Main road | 70 | 1800 | 25.7 | 15.4 |
| 4 | Highway | 130 | 2100 | 16.2 | 16.6 |

With the default vehicle length, `kj` = 142.9 veh/km/lane. The default capacities and free speeds are those of the
link types (`DEFAULT_VALUES` of `engine/config.py`): the waves of the local and urban roads are slow because their
capacity is low compared with `v kj`; they are the first values to calibrate. The *Default* button of the *Dynamic behaviour* tab of a cars scenario loads
these curves.

**Route choice** (`speed_curves.csv`, *Static behaviour* tab): share of the free speed kept as a function of the
**static density**, the vehicles assigned to the section by the route choice per km and lane, as if the whole demand
were in the network at once (the same definition as for the pedestrians; it is not a flow).

* **BPR** (default; Bureau of Public Roads 1964): the travel time function `t = t0 (1 + 0.15 (x / c)^4)` gives the
  share `1 / (1 + 0.15 (k / kc)^4)`, with the flow of free flow `k v` for `x`, so that `x / c = k / kc`.
* **Triangular** (`templates/curves/cars/static/speed_curves_triangular.csv`): the factor of the dynamic curve.

Both are never below 0.1 of the free speed (the route choice needs a positive speed). The BPR parameters (0.15 and 4)
are those of the manual; the function was fitted on freeway speed-flow data, and it should be calibrated on the
network studied. The levels of service of the cars results (`CARS_LOS`: 7, 11, 16, 22, 28 veh/km/lane) follow the
density thresholds of the Highway Capacity Manual for freeways (11, 18, 26, 35, 45 pc/mi/ln).

### References

* Greenshields, B. D. (1935). A study of traffic capacity. *Proceedings of the Highway Research Board*, 14, 448-477.
* Lighthill, M. J. and Whitham, G. B. (1955). On kinematic waves II: a theory of traffic flow on long crowded roads.
  *Proceedings of the Royal Society of London A*, 229, 317-345.
* Bureau of Public Roads (1964). *Traffic Assignment Manual*. U.S. Department of Commerce, Washington, D.C.
* Newell, G. F. (1993). A simplified theory of kinematic waves in highway traffic, parts I-III. *Transportation Research
  Part B*, 27(4), 281-313.
* Daganzo, C. F. (1994). The cell transmission model: a dynamic representation of highway traffic consistent with the
  hydrodynamic theory. *Transportation Research Part B*, 28(4), 269-287.
* Spiess, H. (1990). Conical volume-delay functions. *Transportation Science*, 24(2), 153-158 (on the BPR function and
  its alternatives).
* Transportation Research Board (2016). *Highway Capacity Manual, 6th edition: a guide for multimodal mobility
  analysis*. National Academies Press, Washington, D.C. (freeway levels of service by density, capacity by free speed).
