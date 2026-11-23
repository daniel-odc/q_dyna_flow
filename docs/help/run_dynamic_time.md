# Simulation time step and max simulation time

They are at the top of the *Advanced simulation settings* (*Settings* button of the *Dynamic parameters* frame). Each is
computed at each dynamic run (*Automatic*, ticked by default) or set by hand (untick *Automatic*); the *Default* button next
to each (circular arrows) computes the default now, from the routes and the profiles, and ticks *Automatic* again. The values
shown are those of the last run, or those just computed. They are written `H:mm:ss` (`H:mm:ss.zzz` for the time step), the
hours without limit.

**Max simulation time** (automatic)

The routes are computed first, then

> max simulation time = (**clearance** + **travel** + **entries**) x **ratio**

* *clearance*: the largest static clearance time of the sections (people assigned to a section / its flow rate capacity);
* *travel*: the longest travel time of a path at free speed, connectors left out;
* *entries*: the end of the last interval of the demand profiles used by the paths with some demand (when the profiles are
  arrivals, plus the difference between the longest and the shortest walk time);
* *ratio*: 1.5 by default (advanced settings), room for the congestion that the three times do not see.

The simulation stops as soon as the network is empty (the *clearance time* of the results). If people are still in the
network at the end of an automatic max simulation time, the simulation is run again with a time 50 % longer (4 times at
most). A max simulation time set by hand is kept: the run then reports an error and the time must be increased. A too
large value does not slow a run that finishes earlier.

**Simulation time step** (automatic)

The time resolution of the dynamic assignment: the cells of the network are **"free speed x time step" long**, a section
holding as many cells as fit in its length (one at least). The time to cross a section is therefore rounded to a
multiple of the step: an error of up to half a step per section. A smaller step is more accurate, but the computation, the
memory and the result files grow as 1 / step² (cells x steps). The automatic step is the largest "round" step that

1. is at least 1 s (a shorter step is for you to ask, by hand, 0.1 s at least) and has no upper limit: the steps considered
   go from 1 s to a day (1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30 seconds, minutes and hours): a time step of 30 minutes suits
   trains across a continent;
2. divides the interval of the demand profiles (the demand enters in whole steps),
3. is not longer than the time to cross the short sections (the 5th percentile of the sections used; the shortest one
   is shown in the log),
4. keeps the mean rounding error of the sections (weighted by their crossing time) under 5 %;

if that makes more than 20 million cells x steps, it takes the next larger steps while they still fit the short sections
(the error is then larger: the log gives it, with the number of cells and steps). The 5 %, the 20 million and the other
parameters are at the top of `engine/time_settings.py`.
