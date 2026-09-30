"""Indicators computed from a :class:`~q_dyna_flow.engine.simulation.DynamicResult`."""
import numpy as np
import pandas as pd

from .settings import FRUIN_LOS

LOS = "ABCDEFQ"     # Fruin levels of service, Q = beyond F


def _los(result, los_steps):
    """Level of service index (0 = A ... 6 = Q) of every cell and step, -1 when empty."""
    density = result.density
    return np.where(density > 1e-3, np.digitize(density, los_steps), -1)


def peak_step(result):
    """Step with the largest population in the non-boundary cells."""
    inner = ~result.cells["boundary"].to_numpy()
    return int(result.population[:, inner].sum(axis=(1, 2)).argmax())


def cell_indicators(result, los_steps=FRUIN_LOS):
    """DataFrame of indicators per cell (same index as the cells)."""
    dt, population, rate = result.time_step, result.population.sum(axis=2), result.flow_rate
    peak, los = peak_step(result), _los(result, los_steps)
    occupied = population > 0.1
    last_occupied = np.where(occupied.any(axis=0), len(population) - 1 - occupied[::-1].argmax(axis=0), 0)
    indicators = {
        "clearance_time": last_occupied * dt,
        "pop_max": population.max(axis=0), "pop_max_time": population.argmax(axis=0) * dt,
        "density_max": result.density.max(axis=0), "density_max_time": result.density.argmax(axis=0) * dt,
        "flow_rate_max": rate.sum(axis=2).max(axis=0),
        "flow_rate_max_d1": rate[:, :, 0].max(axis=0), "flow_rate_max_d2": rate[:, :, 1].max(axis=0),
        "pop_peak": population[peak], "density_peak": result.density[peak],
        "queue_max": result.queue.max(axis=0), "queue_time": (result.queue > 0.1).sum(axis=0) * dt,
    }
    for index, label in enumerate(LOS):
        indicators[f"time_los_{label}"] = (los == index).sum(axis=0) * dt
    return pd.DataFrame(indicators, index=result.cells.index)


def network_indicators(result, los_steps=FRUIN_LOS):
    """Dictionary of indicators for the whole network (non-boundary cells)."""
    inner = ~result.cells["boundary"].to_numpy()
    dt, population = result.time_step, result.population.sum(axis=2)[:, inner]
    queue = result.queue[:, inner].sum(axis=1)
    los = _los(result, los_steps)[:, inner]
    person_time = np.array([population[los == index].sum() * dt for index in range(len(LOS))])
    summary = {"clearance_time": result.clearance_time, "stuck": result.stuck,
               "peak_time": peak_step(result) * dt, "peak_population": population.sum(axis=1).max(),
               "max_queue": queue.max(), "time_with_queue": (queue > 0.1).sum() * dt}
    total = person_time.sum()
    summary.update({f"share_los_{label}": value / total if total else 0.0 for label, value in zip(LOS, person_time)})
    return summary
