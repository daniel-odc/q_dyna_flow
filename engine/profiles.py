"""
Demand profiles: generators of the profile types, time grid of the profiles and resampling.

A profile table has one row per profile (numbered from 0, profile 0 = ASAP) and one column per interval, labelled
by its start time in minutes; values are shares of the OD demand (0 to 1, summing to 1). The grid is set by the
profile options of the scenario (``cfg.PROFILE_OPTIONS``: duration and time step, each with its unit of
``cfg.TIME_UNITS``).

To add a profile type: a generator ``n intervals -> shares`` in :data:`GENERATORS` and its name in
``cfg.PROFILE_TYPES``.
"""
import math

import numpy as np
import pandas as pd

from . import config as cfg
from .errors import InputDataError
from .translation import tr


# # Generators: number of intervals -> shares (summing to 1) ------------------------------------------
def asap(n):
    """The whole demand in the first interval (entering at its start)"""
    shares = np.zeros(n)
    shares[0] = 1.0
    return shares


def uniform(n):
    return np.full(n, 1.0 / n)


def _from_cdf(cdf, n):
    """Shares of the intervals of [0, 1] from a cumulative distribution, normalised to 1"""
    bounds = np.array([cdf(i / n) for i in range(n + 1)])
    shares = np.diff(bounds)
    return shares / shares.sum() if shares.sum() > 0 else uniform(n)


def exponential(n):
    """Decreasing demand: exp(-rate x t / duration)"""
    return _from_cdf(lambda x: 1.0 - math.exp(-cfg.EXPONENTIAL_RATE * x), n)


def gaussian(n):
    """Bell centred on the middle of the duration (duration = 2 x GAUSSIAN_SIGMAS standard deviations)"""
    sigma = 0.5 / cfg.GAUSSIAN_SIGMAS
    return _from_cdf(lambda x: 0.5 * (1.0 + math.erf((x - 0.5) / (sigma * math.sqrt(2.0)))), n)


GENERATORS = {'asap': asap, 'uniform': uniform, 'exponential': exponential, 'gaussian': gaussian}


def generate(kind, n):
    """Shares of a profile type over n intervals"""
    if kind not in GENERATORS:
        raise InputDataError(tr('Unknown profile type: {kind} (types: {kinds}).').format(
            kind=kind, kinds=', '.join(GENERATORS)))
    return GENERATORS[kind](max(int(n), 1))


# # Time grid -------------------------------------------------------------------------------------
def seconds(value, unit):
    return float(value) * cfg.TIME_UNITS[unit][1]


def grid(options):
    """
    Start times (minutes) of the intervals of the profile options (duration / time step, rounded up)
    :raise InputDataError: time step not positive, longer than the duration, or too many intervals
    """
    duration = seconds(options['duration'], options['duration_unit'])
    step = seconds(options['step'], options['step_unit'])
    if step <= 0 or duration <= 0:
        raise InputDataError(tr('The duration and the time step of the profiles must be positive.'))
    if step > duration + 1e-9:
        raise InputDataError(tr('The time step of the profiles is longer than their duration.'))
    n = int(math.ceil(duration / step - 1e-9))
    if n > cfg.MAX_PROFILE_STEPS:
        raise InputDataError(tr('{count} intervals: {most} at most (longer time step or shorter duration).').format(
            count=n, most=cfg.MAX_PROFILE_STEPS))
    return [round(i * step / 60.0, 9) for i in range(n)]


def options_of(profiles, options=None):
    """Profile options: those given (saved with the scenario), else derived from the columns of the profiles
    (time step: difference of the first two columns, else the default; duration: number of columns x step)"""
    if options:
        return {**cfg.PROFILE_OPTIONS, **options}
    columns = list(profiles.columns) if profiles is not None else []
    step = (columns[1] - columns[0]) if len(columns) > 1 else \
        seconds(cfg.PROFILE_OPTIONS['step'], cfg.PROFILE_OPTIONS['step_unit']) / 60.0      # minutes
    unit = 'min' if step >= 1 and abs(step - round(step)) < 1e-6 else 's'     # whole minutes, else seconds
    factor = 1.0 if unit == 'min' else 60.0
    duration = max(len(columns), 1) * step
    return {'duration': round(duration * factor, 6), 'duration_unit': unit, 'step': round(step * factor, 6),
            'step_unit': unit}


def resample(profiles, columns):
    """
    Profiles on another grid (start times in minutes), each share spread evenly over its interval: the cumulated
    demand is interpolated at the new bounds (beyond the old duration: no demand, the profile then sums to less
    than 100 %). Profile 0 is generated again as ASAP.
    """
    columns = list(columns)
    if profiles is None or profiles.empty:
        return pd.DataFrame([asap(len(columns))], columns=columns)
    old = list(profiles.columns)
    old_step = (old[1] - old[0]) if len(old) > 1 else (columns[1] - columns[0] if len(columns) > 1 else 1.0)
    old_bounds = np.array(old + [old[-1] + old_step], dtype=float)
    new_step = (columns[1] - columns[0]) if len(columns) > 1 else old_step
    new_bounds = np.array(columns + [columns[-1] + new_step], dtype=float)
    values = profiles.to_numpy(dtype=float)
    cumulated = np.concatenate([np.zeros((len(values), 1)), np.cumsum(values, axis=1)], axis=1)
    shares = np.array([np.diff(np.interp(new_bounds, old_bounds, row)) for row in cumulated])
    result = pd.DataFrame(shares, index=range(len(shares)), columns=columns)
    result.iloc[0] = asap(len(columns))
    return result


def with_asap_first(profiles, profile_ids=None):
    """
    Profile 0 as ASAP: if it is not, an ASAP profile inserted at 0 and the profiles moved to 1, 2... (the OD
    profiles following)
    :return: profiles, profile_ids, True if changed
    """
    if profiles is None or profiles.empty:
        return profiles, profile_ids, False
    first = profiles.iloc[0].to_numpy(dtype=float)
    if np.allclose(first, asap(len(first))):
        return profiles, profile_ids, False
    shifted = pd.DataFrame([asap(len(first))] + profiles.to_numpy(dtype=float).tolist(), columns=profiles.columns)
    return shifted, (profile_ids + 1) if profile_ids is not None else None, True


def move(profiles, profile_ids, index, offset):
    """Profile `index` moved by `offset` (-1: up, +1: down; profile 0 stays first), the OD profiles following"""
    other = index + offset
    if index < 1 or other < 1 or other >= len(profiles):
        return profiles, profile_ids
    order = list(range(len(profiles)))
    order[index], order[other] = order[other], order[index]
    moved = profiles.iloc[order].reset_index(drop=True)
    if profile_ids is not None:
        ids = profile_ids.to_numpy()
        ids = np.where(ids == index, other, np.where(ids == other, index, ids))
        profile_ids = pd.DataFrame(ids, index=profile_ids.index, columns=profile_ids.columns)
    return moved, profile_ids


def delete(profiles, profile_ids, index):
    """Profile `index` deleted (not profile 0): the OD pairs following it follow profile 0, the profiles after it
    move up"""
    if index < 1 or index >= len(profiles):
        return profiles, profile_ids
    kept = profiles.drop(index=profiles.index[index]).reset_index(drop=True)
    if profile_ids is not None:
        ids = profile_ids.to_numpy()
        ids = np.where(ids == index, 0, np.where(ids > index, ids - 1, ids))
        profile_ids = pd.DataFrame(ids, index=profile_ids.index, columns=profile_ids.columns)
    return kept, profile_ids
