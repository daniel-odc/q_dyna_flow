"""
Dynamic assignment: population-based cell transmission model.

The population of every cell is tracked per path (an *entry* = a (cell, path) pair, see
:mod:`~q_dyna_flow.engine.cells`). At each time step ``t``:

1. **Outflow demand** - each entry wants to send its whole population to the next cell; per
   cell and direction, the total is capped by the actual max flow rate of the cell and shared
   among the entries in proportion to their population.
2. **Inflows** - each cell receives the outflow demand of the previous cells (or the demand
   profile for the first cell of a path), capped by its spare space
   ``max population - population(t-1)`` and shared in proportion to the demands.
3. **Populations** - ``population(t) = population(t-1) + inflow(t) - outflow(t)`` where the
   outflow is the inflow of the next cell (or the capped outflow at the end of the path).
4. **Flow rates** - the actual max flow rate of each cell and direction is updated for the
   next step, with the uni/bi-directional capacities, the flow-density factors (method
   "Speed function of density") and the stop and go factors.

The simulation stops when every profile has injected its demand and the network is empty.
All operations are vectorised over the entries; sums are accumulated in the entry order of the
original engine so that results are identical.
"""
import logging
from dataclasses import dataclass, field

import numpy as np

from ._numeric import c_round
from .exceptions import SimulationError, SimulationTimeTooShortError
from .settings import AssignmentMethod, DynamicSettings

log = logging.getLogger(__name__)

EMPTY_NETWORK_PRECISION = 0.001     # below this total population the network is considered empty
STUCK_STEPS = 10                    # steps computed after the network is detected as stuck
TWO_WAY_THRESHOLD = 0.02            # share of the minor direction above which the 2-way capacity applies
MIN_POPULATION_FOR_FACTOR = 0.1     # below, the flow-density factor is not applied


def _sequential_sum(values):
    """Sum accumulated left to right (as a C loop), unlike numpy's pairwise summation."""
    return float(np.cumsum(values)[-1]) if len(values) else 0.0


def _bincount(index, weights, n):
    return np.bincount(index, weights=weights, minlength=n)


@dataclass
class DynamicResult:
    """Output of the dynamic assignment.

    Time series are arrays of shape (n_steps + 1, n_cells), from time 0 to ``final_step``.
    """
    cells: object
    paths: list
    time_step: float
    final_step: int
    clearance_time: float
    last_entry_time: float
    stuck: bool
    population: np.ndarray
    population_d1: np.ndarray
    population_d2: np.ndarray
    flow_out: np.ndarray
    flow_out_d1: np.ndarray
    flow_out_d2: np.ndarray
    queue: np.ndarray
    speed_d1: np.ndarray
    speed_d2: np.ndarray
    stop_and_go: np.ndarray
    total_demand: float = 0.0
    warnings: list = field(default_factory=list)

    @property
    def density(self):
        return self.population / self.cells.surface

    def flow_rate(self, flows=None):
        """Flow rate in ppl/m/min for a flow array (default: total flow out)."""
        flows = self.flow_out if flows is None else flows
        return flows / self.cells.width * (60.0 / self.time_step)

    @property
    def times(self):
        return np.arange(self.final_step + 1) * self.time_step


class DynamicAssignment:
    """Population-based dynamic assignment of paths on a :class:`~q_dyna_flow.engine.cells.CellNetwork`.

    :param cells: the cell network (with the paths).
    :param profiles: array (n_profiles, n_steps) of the demand share entering at each step.
    :param settings: :class:`~q_dyna_flow.engine.settings.DynamicSettings`.
    :param last_entry_time: time (s) after which no more demand enters.
    :param flow_density: optional :class:`~q_dyna_flow.engine.curves.FlowDensityTable`.
    :param stop_and_go: optional array (n_cells, n_steps) of flow factors.
    :param stop_and_go_active: disables the detection of stuck networks (the legacy engine did so
        as soon as a stop and go file was referenced, even empty).
    :param path_profile_index: row of ``profiles`` used by each path (default: the path profile ids).
    """

    def __init__(self, cells, profiles, settings=None, last_entry_time=0.0, flow_density=None,
                 stop_and_go=None, stop_and_go_active=None, path_profile_index=None):
        self.cells = cells
        self.paths = cells.paths
        self.profiles = profiles
        self.settings = settings or DynamicSettings()
        self.last_entry_time = last_entry_time
        use_curves = self.settings.method == AssignmentMethod.SPEED_FUNCTION_OF_DENSITY
        self.flow_density = flow_density if use_curves else None
        n_steps = self.settings.n_time_steps
        self.stop_and_go = stop_and_go if stop_and_go is not None else np.ones((cells.n, n_steps))
        self.stop_and_go_active = (stop_and_go is not None) if stop_and_go_active is None else stop_and_go_active
        self.path_profile_index = (np.array([p.profile_id for p in self.paths], dtype=int)
                                   if path_profile_index is None else np.asarray(path_profile_index, dtype=int))
        self.warnings = []

    # ------------------------------------------------------------------ main loop
    def run(self):
        """Run the simulation and return a :class:`DynamicResult`."""
        cells, settings = self.cells, self.settings
        dt, n_steps = settings.time_step, settings.n_time_steps
        n_cells, n_entries = cells.n, cells.n_entries
        cell, path = cells.entry_cell, cells.entry_path
        direction = cells.entry_direction
        dir1, dir2 = direction == 1, direction == 2
        first, last = cells.entry_is_first, cells.entry_is_last
        previous, following = cells.entry_previous, cells.entry_next
        boundary = cells.is_boundary
        path_demand = np.array([p.demand * p.share for p in self.paths])
        path_profile = self.path_profile_index
        last_entry_step = int(c_round(self.last_entry_time / dt))

        # State at t-1
        population = np.zeros(n_entries)
        total = np.zeros((n_cells, 3))                  # [both directions, direction 1, direction 2]
        capacity = np.column_stack([cells.flow_rate_1w, cells.flow_rate_1w])     # actual max flow rates
        speed = np.column_stack([cells.free_speed, cells.free_speed])
        record = _Recorder(n_cells)

        self._allocate_initial_population(population, total, path_demand)
        self._allocate_initial_demand(population, total, path_demand, path_profile)
        total_demand = _sequential_sum([p.demand * p.share for p in self.paths]) + \
            _sequential_sum(cells.initial_population)
        remaining = total_demand
        total_out_flow, stuck_count, stuck = 0.0, 0, False

        t = 1
        while t <= last_entry_step or remaining > EMPTY_NETWORK_PRECISION:
            # 1. Outflow demand (entries capped by the cell capacity per direction)
            wanted_d1 = _bincount(cell[dir1], population[dir1], n_cells)
            wanted_d2 = _bincount(cell[dir2], population[dir2], n_cells)
            with np.errstate(divide="ignore", invalid="ignore"):
                factor_d1 = np.where(wanted_d1 > capacity[:, 0], capacity[:, 0] / wanted_d1, 1.0)
                factor_d2 = np.where(wanted_d2 > capacity[:, 1], capacity[:, 1] / wanted_d2, 1.0)
            constrained = np.where(dir1, factor_d1[cell], factor_d2[cell]) * population
            remaining = record.total_population_previous() if t > 1 else total_demand
            if remaining < EMPTY_NETWORK_PRECISION:
                remaining = 0.0
            if not self.stop_and_go_active and total_out_flow < EMPTY_NETWORK_PRECISION and \
                    t > last_entry_step and t > 1:
                stuck_count += 1
                self._warn(f"Time step {t}: opposite flows block the network (no outflow).")
                if stuck_count == STUCK_STEPS:
                    stuck = True
                    self._warn("OPPOSING FLOWS IN EXCESS OF CAPACITY: people are stuck and won't move again.")
                    break

            # 2. Inflows (capped by the spare space of the cell)
            spare = np.clip(cells.max_population - total[:, 0], 0.0, cells.max_population)
            injected = path_demand[path] * self.profiles[path_profile[path], t]
            demand = np.where(first, injected, constrained[np.maximum(previous, 0)])
            total_inflow_demand = _bincount(cell, demand, n_cells)
            with np.errstate(divide="ignore", invalid="ignore"):
                factor = np.where(total_inflow_demand > spare, spare / total_inflow_demand, 1.0)
            inflow = np.where(first, demand, factor[cell] * demand)
            inflow = np.where(total_inflow_demand[cell] > 0, inflow, 0.0)

            # 3. Populations
            population_boundary = total[cell, direction]
            capacity_entry = np.where(dir1, capacity[cell, 0], capacity[cell, 1])
            with np.errstate(divide="ignore", invalid="ignore"):
                end_outflow = np.where(capacity_entry < population_boundary,
                                       capacity_entry * (population / population_boundary), population)
            outflow = np.where(last, end_outflow, inflow[np.maximum(following, 0)])
            new_population = population + inflow - outflow
            if np.any(new_population < 0):
                log.debug("Time step %d: negative population set to 0.", t)
                new_population = np.maximum(new_population, 0.0)
            new_total = np.column_stack([_bincount(cell, new_population, n_cells),
                                         _bincount(cell[dir1], new_population[dir1], n_cells),
                                         _bincount(cell[dir2], new_population[dir2], n_cells)])
            flow_out = _bincount(cell, outflow, n_cells)
            flow_d1 = _bincount(cell[dir1], outflow[dir1], n_cells)
            flow_d2 = _bincount(cell[dir2], outflow[dir2], n_cells)
            self._check(t, cell, outflow, last, total, new_total, boundary)
            total_out_flow = _sequential_sum(flow_out)
            if t == 1:
                record.initial(total)
            with np.errstate(divide="ignore", invalid="ignore"):
                density = new_total[:, 0] / cells.surface
            has_people = new_total[:, 0] > 0.001
            record.step(new_total, density, flow_out, flow_d1, flow_d2,
                        np.maximum(0.0, total[:, 0] - flow_out),
                        np.where(has_people, speed[:, 0], 0.0), np.where(has_people, speed[:, 1], 0.0))

            # 4. Flow rates for the next step
            self._update_capacities(t, new_total, density, capacity, speed)

            population, total = new_population, new_total
            t += 1
            if t == n_steps:
                result = self._result(record, t, 0.0, stuck, total_demand)
                share = 100.0 * remaining / total_demand if total_demand else 0.0
                raise SimulationTimeTooShortError(
                    f"Simulation time not long enough to clear the network: about {round(remaining)} people "
                    f"({round(share)} %) are still in the network. Increase the simulation time.", result)

        t -= 1
        clearance = 0.0
        if t > last_entry_step and remaining <= EMPTY_NETWORK_PRECISION:
            clearance = (t - 3) * dt    # first and last boundary cells are not counted
        log.info("Dynamic assignment done: %d steps, clearance time %.0f s.", t, clearance)
        return self._result(record, t, clearance, stuck, total_demand)

    # ------------------------------------------------------------------ initialisation
    def _allocate_initial_population(self, population, total, path_demand):
        """Initial population of each cell shared among its paths in proportion to their demand."""
        cells = self.cells
        entry_demand = path_demand[cells.entry_path]
        demand_per_cell = _bincount(cells.entry_cell, entry_demand, cells.n)
        for c in np.flatnonzero(cells.initial_population > 0.01):
            entries = np.flatnonzero(cells.entry_cell == c)
            if not entries.size:
                continue            # no path through the cell: this population never moves
            factor = cells.initial_population[c] / demand_per_cell[c]
            population[entries] = factor * entry_demand[entries]
            for e in entries:
                total[c, 0] += population[e]
                # The legacy engine used the direction of the last path of the cell for all of them
                d = cells.entry_direction[entries[-1]] if self.settings.legacy else cells.entry_direction[e]
                total[c, d] += population[e]
        missing = [c for c in np.flatnonzero(cells.initial_population > 0.01)
                   if not np.any(cells.entry_cell == c)]
        if missing:
            self._warn(f"{len(missing)} cells have an initial population but no path through them: "
                       "this population won't move.")

    def _allocate_initial_demand(self, population, total, path_demand, path_profile):
        """Demand entering at time 0 placed in the first cell of each path."""
        cells = self.cells
        for p, entry in enumerate(cells.first_entry_of_path):
            injected = path_demand[p] * self.profiles[path_profile[p], 0]
            c = cells.entry_cell[entry]
            if self.settings.legacy:
                population[entry] = injected    # replaced the initial population of the path in its first cell
            else:
                population[entry] += injected
            total[c, 0] += injected
            total[c, cells.entry_direction[entry]] += injected

    # ------------------------------------------------------------------ steps
    def _update_capacities(self, t, total, density, capacity, speed):
        cells = self.cells
        active = ~cells.is_boundary
        population, pop_d1, pop_d2 = total[:, 0], total[:, 1], total[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            share_d1 = np.where(population > 0.000001, pop_d1 / population, 1.0)
        share_d2 = np.maximum(0.0, 1.0 - share_d1)
        if self.flow_density is not None:
            factor_d1 = self.flow_density.lookup(density, share_d1, cells.section_type)
            factor_d2 = self.flow_density.lookup(density, share_d2, cells.section_type)
        else:
            factor_d1 = np.ones(cells.n)
            factor_d2 = np.ones(cells.n)
        two_way = (share_d1 > TWO_WAY_THRESHOLD) & (share_d2 > TWO_WAY_THRESHOLD)
        d1_dominant = share_d1 > share_d2
        max_d1 = np.where(two_way | ~d1_dominant, share_d1 * cells.flow_rate_2w, share_d1 * cells.flow_rate_1w)
        max_d2 = np.where(two_way | d1_dominant, share_d2 * cells.flow_rate_2w, share_d2 * cells.flow_rate_1w)
        stop_go = self.stop_and_go[:, t]
        factor_d1 = factor_d1 * stop_go
        factor_d2 = factor_d2 * stop_go
        new_d1 = np.where(pop_d1 > MIN_POPULATION_FOR_FACTOR, np.minimum(factor_d1 * pop_d1, max_d1), max_d1)
        new_d2 = np.where(pop_d2 > MIN_POPULATION_FOR_FACTOR, np.minimum(factor_d2 * pop_d2, max_d2), max_d2)
        capacity[active, 0] = new_d1[active]
        capacity[active, 1] = new_d2[active]
        speed[active, 0] = (factor_d1 * cells.free_speed)[active]
        speed[active, 1] = (factor_d2 * cells.free_speed)[active]

    def _check(self, t, cell, outflow, last, total, new_total, boundary):
        """Consistency checks of the original engine."""
        over = (new_total[:, 0] > 2 * self.cells.max_population) & ~boundary
        if np.any(over):
            c = int(np.flatnonzero(over)[0])
            raise SimulationError(f"Time step {t}: population exceeds twice the maximum population in cell {c} "
                                  f"(section {self.cells.section[c]}).")
        # Cumulated outflow of a cell compared with its population at t-1 (checked on inner entries)
        cumulated = np.cumsum(outflow)
        starts = np.searchsorted(cell, cell, side="left")
        offset = np.where(starts > 0, cumulated[np.maximum(starts - 1, 0)], 0.0)
        within = cumulated - offset
        bad = (~last) & (within > total[cell, 0] * (1 + 1e-12) + 1e-9)     # tolerance for rounding noise
        if np.any(bad):
            c = int(cell[np.flatnonzero(bad)[0]])
            raise SimulationError(f"Time step {t}: outflow greater than the population of cell {c} "
                                  f"(section {self.cells.section[c]}).")

    def _result(self, record, final_step, clearance, stuck, total_demand):
        arrays = record.arrays(final_step)
        return DynamicResult(self.cells, self.paths, self.settings.time_step, final_step, clearance,
                             self.last_entry_time, stuck, stop_and_go=self.stop_and_go[:, :final_step + 1].T.copy(),
                             total_demand=total_demand, warnings=list(self.warnings), **arrays)

    def _warn(self, message):
        log.warning(message)
        self.warnings.append(message)


class _Recorder:
    """Stores the time series step by step (only the computed steps are kept)."""

    NAMES = ("population", "population_d1", "population_d2", "flow_out", "flow_out_d1", "flow_out_d2", "queue",
             "speed_d1", "speed_d2")

    def __init__(self, n_cells):
        self.n_cells = n_cells
        self.series = {name: [np.zeros(n_cells)] for name in self.NAMES}
        self._density = [np.zeros(n_cells)]

    def initial(self, total):
        """Values at time 0 (known once the first step starts)."""
        self.series["population"][0] = total[:, 0].copy()
        self.series["population_d1"][0] = total[:, 1].copy()
        self.series["population_d2"][0] = total[:, 2].copy()

    def total_population_previous(self):
        return _sequential_sum(self.series["population"][-1])

    def step(self, total, density, flow_out, flow_d1, flow_d2, queue, speed_d1, speed_d2):
        values = (total[:, 0], total[:, 1], total[:, 2], flow_out, flow_d1, flow_d2, queue, speed_d1, speed_d2)
        for name, value in zip(self.NAMES, values):
            self.series[name].append(np.asarray(value, dtype=float).copy())

    def arrays(self, final_step):
        return {name: np.vstack(values[:final_step + 1]) for name, values in self.series.items()}
