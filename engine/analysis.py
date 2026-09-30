"""
Analysis of the dynamic results: peak time, maxima per cell, levels of service and queues.

The *peak time* is the time step with the largest population in the network (boundary cells
excluded). Levels of service follow Fruin's density thresholds (A to F, and Q beyond F).
"""
from dataclasses import dataclass

import numpy as np

LOS_LABELS = ("A", "B", "C", "D", "E", "F", "Q")


def _first_argmax(values, axis=0):
    """Index of the first maximum (strictly greater values replace the current one)."""
    return np.argmax(values, axis=axis)


def _sequential_total(values):
    flat = np.asarray(values, dtype=float).ravel()
    return float(np.cumsum(flat)[-1]) if flat.size else 0.0


@dataclass
class PeakAnalysis:
    """Indicators per cell (arrays of length n_cells) and for the whole network."""
    peak_step: int
    peak_time: float
    static_assignment: np.ndarray
    max_population: np.ndarray
    time_max_population: np.ndarray
    max_density: np.ndarray
    time_max_density: np.ndarray
    max_flow_rate: np.ndarray
    time_max_flow_rate: np.ndarray
    max_flow_rate_d1: np.ndarray
    max_flow_rate_d2: np.ndarray
    max_queue: np.ndarray
    peak_population: np.ndarray
    peak_density: np.ndarray
    peak_queue: np.ndarray
    clearance_time: np.ndarray
    time_in_queue: np.ndarray
    time_at_los: dict
    network_max_queue: float
    network_time_in_queue: float
    network_time_at_los: dict
    network_weighted_time_at_los: dict

    @classmethod
    def compute(cls, result, static_assignment, los_steps, boundary_type=1, legacy=True):
        """Compute the indicators of a :class:`~q_dyna_flow.engine.simulation.DynamicResult`.

        :param static_assignment: static assignment of each section of the network.
        :param los_steps: 6 increasing density thresholds (upper bounds of LoS A to F).
        :param legacy: reproduce the original network totals of time at each level of service
            (they accumulated running totals instead of time steps); per-cell values are unaffected.
        """
        cells, dt = result.cells, result.time_step
        population, queue = result.population, result.queue
        with np.errstate(divide="ignore", invalid="ignore"):
            density = population / cells.surface
        flow_rate = result.flow_rate()
        flow_rate_d1 = result.flow_rate(result.flow_out_d1)
        flow_rate_d2 = result.flow_rate(result.flow_out_d2)
        inner = cells.section_type != boundary_type

        population_sum = np.cumsum(population[:, inner], axis=1)[:, -1] if inner.any() else np.zeros(len(population))
        queue_sum = np.cumsum(queue[:, inner], axis=1)[:, -1] if inner.any() else np.zeros(len(queue))
        peak_step = int(_first_argmax(population_sum))

        max_population = population.max(axis=0)
        occupied = population > 0.1
        ever = occupied.any(axis=0)
        last_occupied = np.where(ever, population.shape[0] - 1 - np.argmax(occupied[::-1], axis=0), 0)
        if legacy and not ever.all():
            # The original kept the value of the previous cell when a cell never exceeded 0.1 people
            carried = np.where(ever, np.arange(len(ever)), -1)
            carried = np.maximum.accumulate(carried)
            last_occupied = np.where(carried >= 0, last_occupied[np.maximum(carried, 0)], 0)
        clearance = np.where(max_population > 0.01, last_occupied * dt, 0.0)

        steps = np.asarray(los_steps, dtype=float)
        bands = [(density > 0.001) & (density < steps[0])]
        bands += [(density > steps[k - 1]) & (density < steps[k]) for k in range(1, 6)]
        bands += [density > steps[5]]
        time_at_los, network_time, network_weighted = {}, {}, {}
        for label, band in zip(LOS_LABELS, bands):
            time_at_los[label] = band.sum(axis=0) * dt
            if legacy:
                weight = np.cumsum(band, axis=0) * band * dt   # running time of the cell at each step
            else:
                weight = band * dt
            weight = weight[:, inner]
            network_time[label] = _sequential_total(weight.T)
            network_weighted[label] = _sequential_total((population[:, inner] * weight).T)
        total_weighted = sum(network_weighted.values())
        clearance_network = result.clearance_time
        for label in LOS_LABELS:
            network_weighted[label] = (network_weighted[label] / total_weighted * clearance_network
                                       if total_weighted > 0 else 0.0)

        return cls(
            peak_step=peak_step, peak_time=peak_step * dt,
            static_assignment=np.asarray(static_assignment)[cells.section],
            max_population=max_population, time_max_population=_first_argmax(population) * dt,
            max_density=density.max(axis=0), time_max_density=_first_argmax(density) * dt,
            max_flow_rate=flow_rate.max(axis=0), time_max_flow_rate=_first_argmax(flow_rate) * dt,
            max_flow_rate_d1=flow_rate_d1.max(axis=0), max_flow_rate_d2=flow_rate_d2.max(axis=0),
            max_queue=queue.max(axis=0),
            peak_population=population[peak_step], peak_density=density[peak_step], peak_queue=queue[peak_step],
            clearance_time=clearance, time_in_queue=(queue > 0.1).sum(axis=0) * dt,
            time_at_los=time_at_los,
            network_max_queue=float(queue_sum.max()) if len(queue_sum) else 0.0,
            network_time_in_queue=float((queue_sum > 0.0001).sum() * dt),
            network_time_at_los=network_time, network_weighted_time_at_los=network_weighted)
