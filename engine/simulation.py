"""
Dynamic assignment: population-based cell transmission model.

The people of each cell are tracked per path (entries of :class:`~q_dyna_flow.engine.cells.CellNetwork`).
At each time step:

1. every entry offers its people to the next cell, capped per cell and direction by the cell capacity
   (shared in proportion to the populations);
2. every cell accepts the offers of the previous cells (or the demand of the paths starting there),
   capped by its spare space (shared in proportion to the offers; new demand is never capped);
3. populations are updated: ``P(t) = P(t-1) + inflow - outflow``;
4. the capacities of the next step are computed: bi-directional capacity when both directions carry
   more than ``cfg.TWO_WAY_SHARE`` of the people, otherwise the uni-directional capacity for the main
   direction; flows and speeds multiplied by the flow/density factors and the stop and go state.
"""
import numpy as np
import pandas as pd

from . import config as cfg
from .errors import SimulationTimeTooShortError
from .translation import tr
from . import units
from ..modules.stop_and_go.model import closed_at          # [stop and go]


class Simulation:
    """Cell transmission model of the routes of a scenario.

    :param cells: :class:`~q_dyna_flow.engine.cells.CellNetwork`.
    :param profiles: share of each path demand entering at each step, array (paths, steps).
    :param settings: :class:`~q_dyna_flow.engine.config.Settings`.
    :param flow_density: optional :class:`~q_dyna_flow.engine.curves.FlowDensityCurves`.
    :param stop_and_go: optional DataFrame ``cfg.f_name, f_start, f_end, f_stop, f_go`` (seconds): the
        cells of the sections with this name are closed ``stop`` s then open ``go`` s from start to end.
    """

    def __init__(self, cells, profiles, settings, flow_density=None, stop_and_go=None):
        self.cells = cells
        self.profiles = profiles
        self.settings = settings
        self.flow_density = flow_density
        self.type = cells.routes.network.type
        self.open = self._stop_and_go_factors(stop_and_go)

    def _stop_and_go_factors(self, rules):
        """Array (cells, steps): 0 while a stop and go rule closes a cell, else 1."""
        factors = np.ones((len(self.cells), self.profiles.shape[1]))
        t = np.arange(factors.shape[1]) * self.settings.time_step
        for rule in (rules.to_dict('records') if rules is not None else []):
            closed = closed_at(rule, t)                                   # [stop and go]
            factors[np.ix_(self._stop_and_go_cells(rule), closed)] = 0.0
        return factors

    def _stop_and_go_cells(self, rule):
        """Cells a stop and go rule applies to: those with its ``stop_and_go_id`` (stop_and_go/), else with its name"""
        rule_id = rule.get(cfg.f_stop_and_go_id)
        if isinstance(rule_id, str) and rule_id:
            if cfg.f_stop_and_go_id not in self.cells.cells.columns:
                return np.zeros(len(self.cells), dtype=bool)
            return self.cells.column(cfg.f_stop_and_go_id) == rule_id
        return self.cells.column(cfg.f_name) == rule.get(cfg.f_name)

    def run(self):
        """Simulate until the network is empty; returns a :class:`DynamicResult`."""
        c, n_steps = self.cells, self.profiles.shape[1]
        demand = c.routes.volumes
        max_pop, inner = c.column(cfg.f_max_pop).astype(float), ~c.column(cfg.f_connector)

        # Initial population shared among the paths of each cell in proportion to their demand
        weight = demand[c.path]
        cell_weight = np.bincount(c.cell, weight, len(c))[c.cell]
        population = np.divide(c.column(cfg.f_pop_init)[c.cell] * weight, cell_weight, out=np.zeros(len(weight)),
                               where=cell_weight > 0)
        population[c.first] += (demand * self.profiles[:, 0])[c.path[c.first]]
        capacity = np.tile(c.column(cfg.f_capacity_1w)[:, None], 2).astype(float)
        speed = np.tile(c.column(cfg.f_speed)[:, None], 2).astype(float)
        entering = np.flatnonzero((demand[:, None] * self.profiles).sum(axis=0) > 0)
        last_entry = entering[-1] if len(entering) else 0

        key = c.cell * 2 + c.direction                      # entry -> (cell, direction) in a flattened (cells, 2) array
        first_entries = np.flatnonzero(c.first)
        first_paths = c.path[first_entries]
        first_demand = demand[first_paths]
        self._prepare()

        series = {cfg.f_pop: [c.per_direction(population)], cfg.f_flow: [np.zeros((len(c), 2))],
                  cfg.f_speed: [np.zeros((len(c), 2))], cfg.f_queue: [np.zeros(len(c))]}
        still, stuck, left = 0, False, None
        for t in range(1, n_steps):
            before = series[cfg.f_pop][-1]
            # 1. offers capped by the cell capacities
            share = np.divide(capacity, before, out=np.ones_like(capacity), where=before > capacity)
            offer = share.ravel()[key] * population
            # 2. inflows capped by the spare space
            wanted = offer[c.previous]                       # (the first entries of the paths: the demand of the step)
            wanted[first_entries] = first_demand * self.profiles[first_paths, t]
            total_wanted = np.bincount(c.cell, wanted, len(c))
            before_total = before.sum(axis=1)
            spare = np.clip(max_pop - before_total, 0, None)
            accepted = np.divide(spare, total_wanted, out=np.ones(len(c)), where=total_wanted > spare)
            inflow = np.where(c.first, wanted, accepted[c.cell] * wanted)
            # 3. populations
            outflow = np.where(c.next >= 0, inflow[c.next], offer)
            population = np.maximum(population + inflow - outflow, 0.0)
            after, flow = c.per_direction(population), c.per_direction(outflow)
            series[cfg.f_pop].append(after)
            series[cfg.f_flow].append(flow)
            series[cfg.f_speed].append(np.where(after.sum(axis=1, keepdims=True) > cfg.EMPTY, speed, 0.0))
            series[cfg.f_queue].append(np.maximum(before_total - flow.sum(axis=1), 0.0))
            # 4. capacities and speeds of the next step
            next_capacity, next_speed = self._capacities(after, self.open[:, t])
            capacity[inner], speed[inner] = next_capacity[inner], next_speed[inner]
            # end: network empty, or nobody moving outside planned closures (opposite flows blocking)
            if t >= last_entry and after.sum() < cfg.EMPTY:
                break
            blocked = t > last_entry and flow.sum() < cfg.EMPTY and self.open[:, t].all()
            still = still + 1 if blocked else 0
            if still >= self.settings.stuck_steps:
                stuck, left = True, population
                break
        else:
            raise SimulationTimeTooShortError(
                tr('{people:.0f} people are still in the network at the end of the simulation: increase the '
                   'simulation time.').format(people=after.sum()), DynamicResult(c, self.settings, series, False))
        return DynamicResult(c, self.settings, series, stuck, left)

    def _prepare(self):
        """Columns used at every step, and the capacities of an empty cell (the same at every step: only the cells with
        people are computed again)"""
        c = self.cells
        self._capacity_1w, self._capacity_2w = c.column(cfg.f_capacity_1w), c.column(cfg.f_capacity_2w)
        self._surface, self._types = c.column(cfg.f_surface), c.column(cfg.f_type)
        self._free_speed = c.column(cfg.f_speed)[:, None]
        n = len(c)
        empty = np.zeros((n, 2))
        self._empty_capacity, self._empty_factor = self._compute(empty, empty.sum(axis=1), np.tile([1.0, 0.0], (n, 1)),
                                                                 np.ones(n), slice(None))

    def _compute(self, population, total, share, open_cells, cells):
        """Capacity and flow / speed factor (both (cells, 2)) of `cells` (index) from their population, total
        population and direction shares"""
        if self.flow_density is None:
            factor = np.ones_like(share)
        else:
            density = units.from_internal(total / self._surface[cells], cfg.f_density, self.type)    # curves unit
            types = self._types[cells]
            factor = self.flow_density.both_directions(density, share, types)
        factor *= open_cells[:, None]
        two_way = (share > cfg.TWO_WAY_SHARE).all(axis=1)
        main = np.column_stack([share[:, 0] > share[:, 1], share[:, 0] <= share[:, 1]])
        rate = np.where(main & ~two_way[:, None], self._capacity_1w[cells][:, None],
                        self._capacity_2w[cells][:, None]) * share
        capacity = np.where(population > cfg.OCCUPIED, np.minimum(factor * population, rate), rate)
        return capacity, factor

    def _capacities(self, population, open_cells):
        """Capacity and speed of each cell and direction for the next step: two arrays (cells, 2). The cells with
        (almost) no people keep the capacities of an empty cell."""
        total = population.sum(axis=1)
        active = np.flatnonzero(total > 1e-6)
        capacity, factor = self._empty_capacity.copy(), self._empty_factor * open_cells[:, None]
        if len(active):
            share = population[active] / total[active, None]
            capacity[active], factor[active] = self._compute(population[active], total[active], share,
                                                             open_cells[active], active)
        return capacity, factor * self._free_speed


class DynamicResult:
    """Time series from time 0 to the end of the simulation, in internal units (see
    :mod:`~q_dyna_flow.engine.units`).

    ``population``, ``flow`` (people leaving the cell during the step) and ``speed``: arrays
    (steps, cells, 2 directions); ``queue``: people unable to leave their cell (steps, cells).
    """

    def __init__(self, cells, settings, series, stuck, left=None):
        self.cells = cells
        self.settings = settings
        self.time_step = settings.time_step
        self.population, self.flow = np.stack(series[cfg.f_pop]), np.stack(series[cfg.f_flow])
        self.speed, self.queue = np.stack(series[cfg.f_speed]), np.stack(series[cfg.f_queue])
        self.stuck = stuck
        self.left = left                    # people of each entry of the cells when the network got stuck
        self.type = cells.routes.network.type
        self.inner = ~cells.column(cfg.f_connector)

    @property
    def cars(self):
        """Cars scenario: one way links, vehicles"""
        return units.base_type(self.type) == cfg.k_cars

    @property
    def stop_time(self):
        """Time of the last step simulated (s)"""
        return (len(self.population) - 1) * self.time_step

    def blockage(self):
        """
        Where and by whom a stuck network is blocked (None if it is not): the people left in the network when the
        simulation stopped,
        * pedestrians: in the cells where both directions are occupied (opposite flows facing each other; if there is
          none, in every cell with people);
        * cars (one way, no opposite flows): in the cells full of vehicles (``cfg.FULL_SHARE`` of their max
          population: a gridlock, every vehicle waiting for the space of another); if there is none, in every cell
          with vehicles.
        :return: (sections, ods): DataFrame (index ``cfg.f_fid``, the feature id in the network layer, columns ``cfg.f_name`` if the network has names,
            'people', sorted by people) and Series of the people of each OD pair (index (origin, destination), sorted)
        """
        if not self.stuck or self.left is None:
            return None
        c, people = self.cells, self.left
        per_direction = c.per_direction(people)
        occupied = (per_direction.sum(axis=1) > cfg.EMPTY) & self.inner
        if self.cars:
            blocked = occupied & (per_direction.sum(axis=1) >= cfg.FULL_SHARE * c.column(cfg.f_max_pop))
        else:
            blocked = (per_direction > cfg.EMPTY).all(axis=1) & self.inner
        if not blocked.any():
            blocked = occupied
        entries = blocked[c.cell] & (people > cfg.EMPTY)
        sections = pd.DataFrame({cfg.f_fid: c.column(cfg.f_fid)[blocked], 'people': per_direction.sum(axis=1)[blocked]})
        if cfg.f_name in c.cells.columns:
            sections[cfg.f_name] = c.column(cfg.f_name)[blocked]
        sections = sections.groupby(cfg.f_fid).agg({'people': 'sum', **({cfg.f_name: 'first'}
                                                    if cfg.f_name in sections.columns else {})})
        paths = c.routes.paths[[cfg.f_origin, cfg.f_destination]].to_numpy()[c.path[entries]]
        ods = pd.Series(people[entries]).groupby([paths[:, 0], paths[:, 1]]).sum()
        return sections.sort_values('people', ascending=False), ods.sort_values(ascending=False)

    @property
    def density(self):
        """People per m per size unit (steps, cells)."""
        return self.population.sum(axis=2) / self.cells.column(cfg.f_surface)

    @property
    def flow_rate(self):
        """Flow rate per direction: people per s per size unit (steps, cells, 2)."""
        return self.flow / self.cells.column(cfg.f_size)[:, None] / self.time_step

    @property
    def clearance_time(self):
        """Time from entering the network until the last person leaves it (step 0 = on the origin connectors)."""
        occupied = np.flatnonzero(self.population[:, self.inner].sum(axis=(1, 2)) > cfg.EMPTY)
        return occupied[-1] * self.time_step if len(occupied) and not self.stuck else 0.0

    @property
    def n_steps(self):
        """Number of time steps of the dynamic table (``to_table``): the last step with people or flows, plus one"""
        used = np.flatnonzero(((self.population.sum(axis=2) > cfg.EMPTY) | (self.flow.sum(axis=2) > cfg.EMPTY)).any(axis=1))
        return int(used[-1]) + 1 if len(used) else 1

    @property
    def peak_step(self):
        """Step with the largest population in the network (connectors excluded)."""
        return int(self.population[:, self.inner].sum(axis=(1, 2)).argmax())

    def level_of_service(self):
        """Level of service index (0 = A ... 6 = Q) of every step and cell, -1 when empty."""
        density, steps = self.density, units.to_internal(self.settings.los_steps, cfg.f_density, self.type)
        return np.where(density > cfg.EMPTY, np.digitize(density, steps), -1)

    def cell_indicators(self):
        """DataFrame of indicators per cell."""
        dt, population, rate, density = self.time_step, self.population.sum(axis=2), self.flow_rate, self.density
        occupied = population > cfg.OCCUPIED
        last_occupied = np.where(occupied.any(axis=0), len(population) - 1 - occupied[::-1].argmax(axis=0), 0)
        peak, los = self.peak_step, self.level_of_service()
        indicators = {
            cfg.f_clearance_time: last_occupied * dt,
            cfg.f_pop_max: population.max(axis=0), cfg.f_pop_max_time: population.argmax(axis=0) * dt,
            cfg.f_density_max: density.max(axis=0), cfg.f_density_max_time: density.argmax(axis=0) * dt,
            cfg.f_flow_rate_max: rate.sum(axis=2).max(axis=0),
            cfg.f_flow_rate_max_d1: rate[:, :, 0].max(axis=0), cfg.f_flow_rate_max_d2: rate[:, :, 1].max(axis=0),
            cfg.f_pop_peak: population[peak], cfg.f_density_peak: density[peak],
            cfg.f_queue_max: self.queue.max(axis=0), cfg.f_queue_time: (self.queue > cfg.OCCUPIED).sum(axis=0) * dt}
        for index, label in enumerate(cfg.LOS_LABELS):
            indicators[cfg.f_time_los.format(label)] = (los == index).sum(axis=0) * dt
        return pd.DataFrame(indicators, index=self.cells.cells.index)

    def summary(self):
        """Dictionary of network indicators (connector cells excluded)."""
        dt, population = self.time_step, self.population.sum(axis=2)[:, self.inner]
        queue = self.queue[:, self.inner].sum(axis=1)
        los = self.level_of_service()[:, self.inner]
        person_time = np.array([population[los == index].sum() for index in range(len(cfg.LOS_LABELS))])
        summary = {cfg.s_n_steps: self.n_steps, cfg.s_clearance_time: self.clearance_time, cfg.s_stuck: self.stuck,
                   cfg.s_peak_time: self.peak_step * dt,
                   cfg.s_peak_population: population.sum(axis=1).max(), cfg.s_max_queue: queue.max(),
                   cfg.s_time_with_queue: (queue > cfg.OCCUPIED).sum() * dt}
        total = person_time.sum()
        summary.update({f'share_los_{label}': value / total if total else 0.0
                        for label, value in zip(cfg.LOS_LABELS, person_time)})
        return summary

    def to_table(self):
        """State of the network at every step: the cells (``cfg.f_cell`` ids of the cells layer) with people or flows,
        ``cfg.f_time`` in s, the section id and name of the cell, then the instantaneous outputs: population, density,
        queue, flow rate and speed (total and in each direction; the speed of the cell is the mean of the directions
        weighted by their population). No indicator over the simulation (max, time of the max...: cells layer).
        Without geometry."""
        steps, cells = np.nonzero((self.population.sum(axis=2) > cfg.EMPTY) | (self.flow.sum(axis=2) > cfg.EMPTY))
        population, rate, speed = self.population[steps, cells], self.flow_rate[steps, cells], self.speed[steps, cells]
        names = {cfg.f_name: self.cells.column(cfg.f_name)[cells]} if cfg.f_name in self.cells.cells.columns else {}
        total = population.sum(axis=1)
        mean_speed = np.divide((speed * population).sum(axis=1), total, out=np.zeros(len(total)), where=total > 0)
        return pd.DataFrame({
            cfg.f_cell: cells, cfg.f_time: steps * self.time_step, cfg.f_section: self.cells.column(cfg.f_section)[cells],
            **names,
            cfg.f_pop: total, cfg.f_pop_d1: population[:, 0], cfg.f_pop_d2: population[:, 1],
            cfg.f_density: self.density[steps, cells], cfg.f_queue: self.queue[steps, cells],
            cfg.f_flow_rate: rate.sum(axis=1), cfg.f_flow_rate_d1: rate[:, 0], cfg.f_flow_rate_d2: rate[:, 1],
            cfg.f_speed: mean_speed, cfg.f_speed_d1: speed[:, 0], cfg.f_speed_d2: speed[:, 1]})
