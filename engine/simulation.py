"""
Dynamic assignment: population-based cell transmission model.

The people of each cell are tracked per path (see :class:`~q_dyna_flow.engine.cells.Entries`).
At each time step:

1. every entry offers its population to the next cell, capped per cell and direction by the cell
   capacity (shared in proportion to the populations);
2. every cell accepts the offers of the previous cells (or the demand of the paths starting there),
   capped by its spare space (shared in proportion to the offers; new demand is never capped);
3. populations are updated: ``P(t) = P(t-1) + inflow - outflow``;
4. the capacities of the next step are computed: bi-directional capacity (FR_LIM_2W) when both
   directions carry more than 2 % of the people, otherwise FR_LIM_1W for the main direction; flows
   and speeds multiplied by the flow/density factors and the stop and go state.
"""
from dataclasses import dataclass

import numpy as np

from .settings import SimulationTimeTooShortError

EMPTY = 1e-3        # people under which a cell or the network is considered empty


@dataclass
class DynamicResult:
    """Time series of shape (steps, cells, 2 directions) from time 0 to the end of the simulation."""
    cells: object
    time_step: float
    population: np.ndarray
    flow: np.ndarray
    speed: np.ndarray
    queue: np.ndarray           # (steps, cells): people unable to leave their cell during the step
    clearance_time: float       # time from entering the network until the last person leaves it
    stuck: bool                 # opposite flows block each other: people stay forever

    @property
    def times(self):
        return np.arange(len(self.population)) * self.time_step

    @property
    def density(self):
        return self.population.sum(axis=2) / self.cells["surface"].to_numpy()

    @property
    def flow_rate(self):
        """Flow rate per direction in ppl/m/min."""
        return self.flow / self.cells["width"].to_numpy()[:, None] * 60 / self.time_step


def stop_and_go_factors(cells, rules, time_step, n_steps):
    """Flow factors (cells, steps): 0 while a stop and go rule stops a cell, else 1.

    :param rules: DataFrame ``name, start, end, stop, go`` in seconds, applied to the cells of the
        sections with this name: from ``start`` to ``end``, closed ``stop`` s then open ``go`` s.
    """
    factors = np.ones((len(cells), n_steps))
    if rules is None:
        return factors
    t = np.arange(n_steps) * time_step
    for rule in rules.itertuples():
        stopped = (t >= rule.start) & (t <= rule.end) & ((t - rule.start) % (rule.stop + rule.go) < rule.stop)
        factors[np.ix_((cells["name"] == rule.name).to_numpy(), stopped)] = 0.0
    return factors


def simulate(cells, entries, path_demand, profiles, settings, flow_density=None, stop_and_go=None):
    """Run the cell transmission model.

    :param path_demand: people of each path.
    :param profiles: share of each path demand entering at each step, array (paths, steps).
    :param flow_density: optional :class:`~q_dyna_flow.engine.curves.FlowDensity`.
    :param stop_and_go: optional flow factors (cells, steps).
    """
    n_steps, n_cells, dt = profiles.shape[1], len(cells), settings.time_step
    cell, path, first = entries.cell, entries.path, entries.first
    d = entries.direction - 1                                           # direction index 0 / 1
    get = lambda name: cells[name].to_numpy(float)
    capacity_1w, capacity_2w, max_population = get("capacity_1w"), get("capacity_2w"), get("max_population")
    free_speed, surface, types = get("speed"), get("surface"), cells["type"].to_numpy()
    inner = ~cells["boundary"].to_numpy()
    stop_and_go = np.ones((n_cells, n_steps)) if stop_and_go is None else stop_and_go
    per_direction = lambda values: np.column_stack([np.bincount(cell[d == k], values[d == k], n_cells)
                                                    for k in (0, 1)])

    # Initial population shared among the paths of each cell in proportion to their demand
    weight = path_demand[path]
    demand_of_cell = np.bincount(cell, weight, n_cells)[cell]
    population = np.divide(get("pop_init")[cell] * weight, demand_of_cell, out=np.zeros(len(cell)),
                           where=demand_of_cell > 0)
    population[first] += (path_demand * profiles[:, 0])[path[first]]
    capacity = np.column_stack([capacity_1w, capacity_1w])
    speed = np.column_stack([free_speed, free_speed])
    entering = (path_demand[:, None] * profiles).sum(axis=0) > 0
    last_entry = int(np.flatnonzero(entering)[-1]) if entering.any() else 0

    series = {"population": [per_direction(population)], "flow": [np.zeros((n_cells, 2))],
              "speed": [np.zeros((n_cells, 2))], "queue": [np.zeros(n_cells)]}
    still, stuck = 0, False
    for t in range(1, n_steps):
        before = series["population"][-1]
        # 1. offers capped by the cell capacities
        share = np.divide(capacity, before, out=np.ones_like(capacity), where=before > capacity)
        offer = share[cell, d] * population
        # 2. inflows capped by the spare space
        wanted = np.where(first, path_demand[path] * profiles[path, t], offer[entries.previous])
        total_wanted = np.bincount(cell, wanted, n_cells)
        spare = np.clip(max_population - before.sum(axis=1), 0, None)
        accepted = np.divide(spare, total_wanted, out=np.ones(n_cells), where=total_wanted > spare)
        inflow = np.where(first, wanted, accepted[cell] * wanted)
        # 3. populations
        outflow = np.where(entries.next >= 0, inflow[entries.next], offer)
        population = np.maximum(population + inflow - outflow, 0.0)
        after, flow = per_direction(population), per_direction(outflow)
        occupied = after.sum(axis=1, keepdims=True) > EMPTY
        series["population"].append(after)
        series["flow"].append(flow)
        series["speed"].append(np.where(occupied, speed, 0.0))
        series["queue"].append(np.maximum(before.sum(axis=1) - flow.sum(axis=1), 0.0))
        # 4. capacities and speeds of the next step
        capacity[inner], speed[inner] = _capacities(after, surface, types, capacity_1w, capacity_2w, free_speed,
                                                    flow_density, stop_and_go[:, t])[:, inner]
        # end of the simulation
        if t >= last_entry and after.sum() < EMPTY:
            break
        blocked = t > last_entry and flow.sum() < EMPTY and stop_and_go[:, t].all()    # not a planned closure
        still = still + 1 if blocked else 0
        if still >= settings.stuck_steps:
            stuck = True
            break
    else:
        raise SimulationTimeTooShortError(
            f"{after.sum():.0f} people are still in the network at the end of the simulation: "
            "increase the simulation time.", _result(cells, dt, series, inner, False))
    return _result(cells, dt, series, inner, stuck)


def _capacities(population, surface, types, capacity_1w, capacity_2w, free_speed, flow_density, stop_and_go):
    """Capacity and speed per cell and direction (arrays (2, cells, 2) stacked as capacity, speed)."""
    total = population.sum(axis=1)
    share = np.divide(population, total[:, None], out=np.tile([1.0, 0.0], (len(total), 1)),
                      where=total[:, None] > 1e-6)
    density = total / surface
    factor = np.ones_like(share) if flow_density is None else np.column_stack(
        [flow_density(density, share[:, k], types) for k in (0, 1)])
    factor *= stop_and_go[:, None]
    two_way = (share > 0.02).all(axis=1)
    main = np.column_stack([share[:, 0] > share[:, 1], share[:, 0] <= share[:, 1]])
    rate = np.where(main & ~two_way[:, None], capacity_1w[:, None], capacity_2w[:, None]) * share
    capacity = np.where(population > 0.1, np.minimum(factor * population, rate), rate)
    return np.stack([capacity, factor * free_speed[:, None]])


def _result(cells, dt, series, inner, stuck):
    arrays = {name: np.stack(values) for name, values in series.items()}
    occupied = np.flatnonzero(arrays["population"][:, inner].sum(axis=(1, 2)) > EMPTY)
    clearance = occupied[-1] * dt if len(occupied) and not stuck else 0.0     # (step 0 = on the origin connector)
    return DynamicResult(cells, dt, **arrays, clearance_time=clearance, stuck=stuck)
