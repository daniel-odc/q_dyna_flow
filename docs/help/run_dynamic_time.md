# Simulation time step and max simulation time

**Simulation time step** (`mm:ss.zzz`, minutes:seconds.milliseconds)

The time resolution of the dynamic assignment: the simulation advances by this step, and the cells of the network
are **"free speed x time step" long**. A smaller time step gives finer results (shorter cells, more cells) but a
longer computation; a larger one is faster but coarser. At least 0.1 s. The time step should not be longer than
the time step of the demand profiles (*Profiles* tab), whose intervals it divides.

**Max simulation time** (`HH:mm:ss`, hours:minutes:seconds, 23:59:59 at most)

The longest simulated time. The simulation stops as soon as the network is empty (the *clearance time* of the
results); if people are still in the network at the max simulation time, the run reports an error and the time
must be increased. A too large value does not slow a run that finishes earlier.
