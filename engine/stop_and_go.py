"""
Stop and go: sections periodically closed (e.g. a crossing controlled by traffic lights).

Each rule applies to every cell of the sections having a given NAME: between ``start`` and
``end``, the flow is stopped during ``stop`` then released during ``go``, repeatedly. Times are
given in minutes in the input file and snapped to multiples of the time step.
"""
import logging
from dataclasses import dataclass

import numpy as np

from ._numeric import c_round, c_trunc, legacy_float

log = logging.getLogger(__name__)


@dataclass
class StopAndGoRule:
    """Times in seconds, already snapped to the time step."""
    name: str
    start: float
    end: float
    stop: float
    go: float


class StopAndGo(list):
    """List of :class:`StopAndGoRule`."""

    @classmethod
    def from_table(cls, rows, time_step, legacy=True):
        """Legacy table (header skipped): ``name;start;end;stop;go`` in minutes."""
        rules = cls()
        step_int = c_trunc(10 * time_step)
        for row in rows:
            row = row + [""] * (5 - len(row))
            name = row[0]
            start, end, stop, go = (60 * legacy_float(value) for value in row[1:5])

            def snapped(value, label):
                if c_trunc(10 * value) % step_int != 0:
                    value = c_round(value / time_step) * time_step
                    log.warning("Stop and go '%s': %s time snapped to %.0f s.", name, label, value)
                return value

            if 0 < start < time_step:
                log.warning("Stop and go '%s': start time shorter than the time step, 0 used.", name)
                start = 0.0
            else:
                start = snapped(start, "start")
            if end < time_step:
                end = 1439.0 if legacy else 86340.0      # legacy intended 23:59:00 but used 1439 s
                log.warning("Stop and go '%s': end time shorter than the time step, %.0f s used.", name, end)
            else:
                end = snapped(end, "end")
            stop = time_step if stop < time_step else snapped(stop, "stop")
            go = time_step if go < time_step else snapped(go, "go")
            rules.append(StopAndGoRule(name, start, end, stop, go))
        return rules

    def factors(self, cell_names, time_step, n_steps):
        """Array (n_cells, n_steps) of flow factors: 0 when stopped, 1 otherwise."""
        factors = np.ones((len(cell_names), n_steps))
        for cell, name in enumerate(cell_names):
            if name == "":
                continue
            rule = next((r for r in self if r.name == name), None)
            if rule is None:
                continue
            first, last = c_trunc(rule.start / time_step), c_trunc(rule.end / time_step)
            n_stop, n_go = c_trunc(rule.stop / time_step), c_trunc(rule.go / time_step)
            for cycle_start in range(first, last + 1, max(n_stop + n_go, 1)):
                stop_steps = np.arange(cycle_start, cycle_start + n_stop)
                factors[cell, stop_steps[stop_steps < n_steps - 1]] = 0.0
        return factors
