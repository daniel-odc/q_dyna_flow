"""
Automatic max simulation time and time step of the dynamic assignment, from the static assignment (routes) and the demand
profiles of a scenario.

* Max simulation time = (static clearance time + longest travel time + last entry of the profiles) x a ratio:

  1. the static clearance time (max over the sections: people assigned / flow rate capacity) is the time the busiest section
     needs to let its people through;
  2. the longest travel time of a path (free flow, connectors left out) is the time the last person needs to get there;
  3. the last entry: the end of the last interval of the profiles used by the paths with some demand (plus the delay of the
     departures when the profiles are arrivals, ``offset_walk_time``);

  the ratio (``Settings.simulation_time_ratio``, 1.5) leaves room for the congestion, which the three terms do not see.
  If the network is still not empty at the end, the dynamic assignment is run again with a max simulation time
  raised by 50 % (4 times at most, ``extended_time``).

* Time step: the cells of a section are ``free speed x time step`` long, a section holding ``round(length / cell)`` of them
  (1 at least): the time to cross the section is rounded to a multiple of the step, an error of up to half a step per
  section. The cost grows as ``cells x steps``, i.e. about as ``1 / step^2``, and so do the memory and the size of the
  result files. ``suggest_time_step`` takes the largest "round" step that
  * divides the interval of the profiles (the demand enters in whole steps),
  * is not longer than the time to cross the short sections (5th percentile of the sections used, never below the shortest),
  * keeps the rounding error of the sections under ``TIME_STEP_ERROR`` (weighted by their time),
  * is at least ``MIN_AUTOMATIC_STEP`` (1 s: a shorter step is for the user to ask), and has no upper limit but the above (the
    steps go from 1 s to a day: ``ROUND_STEPS``),
  and, if that costs more than ``CELL_STEPS_BUDGET`` cell-steps, takes the next larger steps until it does not (the error
  then grows: it is reported), up to the time to cross the short sections: beyond, the cells would be longer than the sections
  and the run is left over budget (reported).
"""
import logging

import numpy as np

from . import config as cfg
from .translation import tr

log = logging.getLogger(__name__)

# # Global parameters ------------------------------------------------------------------------------------------------
TIME_STEP_ERROR = 0.05              # largest mean relative rounding error of the time to cross the sections
CELL_STEPS_BUDGET = 2.0e7           # cells x steps: about 0.3 GB of populations, a result table of that many rows at most
MIN_AUTOMATIC_STEP = 1.0            # s: the automatic time step is never shorter (a shorter one can only be set by hand)
SHORT_SECTIONS_QUANTILE = 5         # % of the sections that may be crossed in less than a step
MAX_EXTENSIONS = 4                  # automatic max simulation time: times it is raised if the network is not empty at its end
EXTENSION_GROWTH = 1.5
# #     the round steps the automatic one is chosen among (s): from 1 s to a day (trains across a continent: 30 min...)
ROUND_STEPS = tuple(sorted({float(m * unit) for unit in (1, 60, 3600) for m in (1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30)
                            if m * unit >= MIN_AUTOMATIC_STEP}))
DEFAULT_TIME_STEP = MIN_AUTOMATIC_STEP


def simulation_time_parts(routes, demand, offset_walk_time=False):
    """The three terms of the max simulation time (s): ``{'clearance', 'travel', 'entries'}`` (see the module)"""
    sections, paths = routes.network.sections, routes.paths
    inner = ~routes.network.is_connector()
    clearance = float(sections.loc[inner, cfg.f_static_clearance_time].max()) if inner.any() else 0.0
    travel = float(paths[cfg.f_travel_time].max()) if len(paths) else 0.0
    entries = 0.0
    if len(paths):
        columns = np.asarray(demand.profiles.columns, dtype=float)               # minutes
        shares = demand.profiles.to_numpy(dtype=float)[np.unique(paths[cfg.f_profile].to_numpy())]
        interval = (columns[1] - columns[0]) * 60.0 if len(columns) > 1 else 0.0
        used = np.flatnonzero((shares > 0).any(axis=0))
        entries = float(columns[used.max()] * 60.0 + interval) if len(used) else 0.0
        if offset_walk_time:                                                      # departures delayed by up to the difference
            entries += float(paths[cfg.f_travel_time].max() - paths[cfg.f_travel_time].min())
    return {'clearance': clearance, 'travel': travel, 'entries': entries}


def section_times(routes):
    """Time (s) to cross at free speed the sections (connectors left out) used by the paths"""
    sections = routes.network.sections
    used = np.zeros(len(sections), dtype=bool)
    used[routes.legs()[cfg.f_sections].to_numpy()] = True
    used &= ~np.asarray(routes.network.is_connector())
    return (sections[cfg.f_length] / sections[cfg.f_speed]).to_numpy(dtype=float)[used], int((~used).sum())


def profile_interval(demand):
    """Interval (s) of the demand profiles (None: one column, everything enters at once)"""
    columns = np.asarray(demand.profiles.columns, dtype=float)
    return float((columns[1] - columns[0]) * 60.0) if len(columns) > 1 else None


def time_step_cost(times, others, step, simulation_time):
    """(mean relative rounding error, cells, cell-steps) of a time step: `times` of the sections, `others` cells besides"""
    cells = np.maximum(np.round(times / step), 1.0)
    error = float(np.abs(cells * step - times).sum() / times.sum()) if times.sum() > 0 else 0.0
    n_cells = float(cells.sum()) + others
    return error, n_cells, n_cells * simulation_time / step


def suggest_time_step(times, simulation_time, interval=None, others=0, error=TIME_STEP_ERROR, budget=CELL_STEPS_BUDGET,
                      steps=ROUND_STEPS):
    """
    Time step (s) for sections crossed in `times` (s) over `simulation_time` (s), see the module
    :param interval: interval of the demand profiles (s): the step divides it
    :param others: cells besides those of the sections (the connectors: one each)
    :return: (step, info) with info ``{'error', 'cells', 'cell_steps', 'shortest', 'limit', 'limited_by'}``, limited_by:
        ``'accuracy'`` (the largest step that is accurate enough), ``'budget'`` (a larger one: too many cells x steps),
        ``'over budget'`` (the largest step the short sections allow still costs more than the budget)
    """
    times = np.asarray(times, dtype=float)
    times = times[times > 0]
    if not len(times):
        return DEFAULT_TIME_STEP, {'error': 0.0, 'cells': others, 'cell_steps': 0.0, 'shortest': 0.0, 'limit': 0.0,
                                   'limited_by': 'accuracy'}
    allowed = [s for s in steps if interval is None or (s <= interval and abs(interval / s - round(interval / s)) < 1e-6)]     # (profile columns are rounded minutes)
    allowed = allowed or [min(steps)]
    # (the automatic step is at least the minimum: the steps are those of ROUND_STEPS)
    shortest = float(times.min())
    limit = max(float(np.percentile(times, SHORT_SECTIONS_QUANTILE)), shortest)
    accurate = [s for s in allowed if s <= limit and time_step_cost(times, others, s, simulation_time)[0] <= error]
    step = max(accurate) if accurate else min(allowed)
    limited_by = 'accuracy'
    while time_step_cost(times, others, step, simulation_time)[2] > budget:
        larger = [s for s in allowed if step < s <= limit]       # (never longer than the short sections take to cross)
        if not larger:
            limited_by = 'over budget'
            break
        step, limited_by = min(larger), 'budget'
    rounding, cells, cell_steps = time_step_cost(times, others, step, simulation_time)
    return step, {'error': rounding, 'cells': cells, 'cell_steps': cell_steps, 'shortest': shortest, 'limit': limit,
                  'limited_by': limited_by}


def extended_time(settings):
    """Max simulation time (s) raised by ``EXTENSION_GROWTH`` (whole steps)"""
    return float(np.ceil(settings.simulation_time * EXTENSION_GROWTH / settings.time_step) * settings.time_step)


def automatic_settings(routes, demand, settings):
    """
    The settings with the max simulation time and the time step computed (those the settings ask to be automatic:
    ``auto_simulation_time``, ``auto_time_step``); returns (settings, info) with info ``{'parts', 'time', 'step'}``
    """
    parts = simulation_time_parts(routes, demand, settings.offset_walk_time)
    total = sum(parts.values()) * settings.simulation_time_ratio
    times, others = section_times(routes)
    step = settings.time_step
    step_info = None
    if settings.auto_time_step:
        step, step_info = suggest_time_step(times, max(total, 1.0), profile_interval(demand), others)
    simulation_time = settings.simulation_time
    if settings.auto_simulation_time:
        simulation_time = float(max(np.ceil(total / step), 10) * step)       # whole steps, 10 at least
    changes = {'time_step': float(step), 'simulation_time': simulation_time}
    return settings.replace(**changes), {'parts': parts, 'time': total, 'step': step_info}


def describe(info, settings):
    """Message of the log: what was computed and why"""
    parts = info['parts']
    lines = []
    if settings.auto_simulation_time:
        lines.append(tr('automatic max simulation time {time:.0f} s = (static clearance {clearance:.0f} s + longest travel '
                        '{travel:.0f} s + last entry {entries:.0f} s) x {ratio:g}').format(
            time=settings.simulation_time, ratio=settings.simulation_time_ratio, **parts))
    step = info['step']
    if settings.auto_time_step and step is not None:
        lines.append(tr('automatic time step {step:g} s (shortest section {shortest:.1f} s, rounding error of the sections '
                        '{error:.1%}, {cells:,.0f} cells x {steps:,.0f} steps){budget}').format(
            step=settings.time_step, shortest=step['shortest'], error=step['error'], cells=step['cells'],
            steps=settings.n_steps,
            budget=' ' + (tr('(larger than the accuracy needs: the cells x steps would be above {budget:,.0f})')
                          if step['limited_by'] == 'budget' else tr('(above the budget of {budget:,.0f} cells x steps: the '
                                                                    'network is large for its short sections)')).format(
                budget=CELL_STEPS_BUDGET) if step['limited_by'] != 'accuracy' else ''))
    return '; '.join(lines)
