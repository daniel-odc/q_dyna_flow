"""
Demand time profiles.

A profile table has one row per profile (referenced by its row number, from 0) and one column per
interval, the column labels being the interval start times in minutes. Each value is the share of
the OD demand entering during the interval. A share of 100 % enters at once at the start of its
interval; other shares are spread evenly over the interval, or linearly towards the next interval
when smoothing.
"""
import numpy as np

from .settings import InputDataError


def split_profiles(profiles, time_step, n_steps, smooth=False):
    """Share of the demand entering at each time step: array (n_profiles, n_steps)."""
    times = profiles.columns.astype(float).to_numpy() * 60
    interval = times[1] - times[0]
    n_sub = int(round(interval / time_step))
    if n_sub < 1:
        raise InputDataError(f"The profile interval ({interval:.0f} s) is shorter than the time step.")
    shares = profiles.to_numpy(dtype=float)
    if smooth:
        start = np.arange(n_sub) / n_sub
        following = np.concatenate([shares[:, 1:], np.zeros((len(shares), 1))], axis=1)
        weights = shares[:, :, None] + start * (following - shares)[:, :, None]
        total = weights.sum(axis=2, keepdims=True)
        per_step = np.divide(weights * shares[:, :, None], total, out=np.zeros_like(weights), where=total > 0)
    else:
        per_step = np.repeat(shares[:, :, None] / n_sub, n_sub, axis=2)
    full = np.isclose(shares, 1.0)
    per_step[full] = np.eye(1, n_sub)
    split = per_step.reshape(len(shares), -1)[:, :n_steps]
    return np.pad(split, ((0, 0), (0, n_steps - split.shape[1])))


def offset_by_walk_time(split, walk_times, time_step):
    """One profile per path, delayed by ``max walk time - walk time`` so that the profile is followed at arrival."""
    delays = np.round((max(walk_times) - np.asarray(walk_times)) / time_step).astype(int)
    shifted = np.zeros_like(split)
    for row, delay in enumerate(delays):
        shifted[row, delay:] = split[row, :split.shape[1] - delay]
    return shifted
