# Stop and go

Stop and go closes and opens links in cycles, for example to simulate traffic lights or gates that let people through in
turns.

## 1. Stop and go id

Select links in the network layer of the scenario on the map, type an id and click **Set id to selected links**. The id is
written in the field `stop_and_go_id` of the network layer (the field is added if it is not there). The links with the
same id are closed and opened together. Tick the eye box (*Show stop and go sections*) to see them on the map: a circle at the middle of
each section with its id (`styles/stop_and_go.qml`). The circles and ids of the links of a cycle have the same colour,
shown next to the name of the cycle in the table.

## 2. Cycles

A cycle has a **unit** (seconds by default, or minutes: how its times are shown), a **name**, a **start time**, a
**duration** (in the unit) and an **end time** (not filled: until the end of the simulation). It repeats every duration,
from its start time to its end time. Click the **+** button to add it. The table of cycles is editable (double-click a cell;
the unit is a list) and a right-click on a row offers *Remove cycle* (with its phasing).

## 3. Stop and go management

Choose a cycle and a stop and go id (*Link*), then click the **+** button (*Add links to the cycle*): a row appears in the phasing table, with a time axis
in the unit of the cycle (major ticks every 10 units). In each row the **green** rectangle is the go time (the links are
open) and the **red** part is the stop time (closed). Move the green rectangle with the mouse, or drag its edges, to set
when go starts and stops. Right-click a row to switch its pattern between **stop / go / stop** (green in the middle) and **go / stop / go** (red
in the middle), or to remove it from the cycle.

A **warning** is shown when the plan is not consistent: the links of an id are in several cycles running at the same time,
or no link of the network has an id of the plan.

## Run and animation

In the Run tab, *Dynamic parameters*, the tick box **Use Stop & Go** (shown once stop and go is defined) applies the cycles
to the dynamic assignment; unticked, they are ignored. In the animation of the results (*Animated* tab) a **stop sign** is
shown at the middle of each closed section and removed while it is open (go time).

Older rules by section name (from older versions) are still applied; the tab warns about them and can remove them.
