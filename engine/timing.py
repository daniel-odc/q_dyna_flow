"""
Execution time of the routines of a run.

``with recording(timings):`` collects, in the dict ``timings`` ({label: seconds}, in the order the routines started,
nested routines indented), the time of every ``with timed(label):`` executed in the same thread meanwhile (nothing is
collected, and nothing is slowed down, outside a recording).
"""
import threading
import time
from contextlib import contextmanager

_local = threading.local()
INDENT = '  '


class Timings(dict):
    """{routine: seconds} of a run, in the order the routines started"""


@contextmanager
def recording(timings):
    """Collects in ``timings`` the routines timed in this thread"""
    previous = getattr(_local, 'timings', None), getattr(_local, 'depth', 0)
    _local.timings, _local.depth = timings, 0
    try:
        yield timings
    finally:
        _local.timings, _local.depth = previous


@contextmanager
def timed(label):
    """Time spent in the block added to the label (a routine run several times: the total)"""
    timings = getattr(_local, 'timings', None)
    if timings is None:
        yield
        return
    depth = _local.depth
    key = INDENT * depth + label
    timings.setdefault(key, 0.0)
    _local.depth = depth + 1
    start = time.perf_counter()
    try:
        yield
    finally:
        timings[key] += time.perf_counter() - start
        _local.depth = depth


def report(timings):
    """Lines of text: one per routine, ``label: 1.23 s``"""
    return [f'{label}: {seconds:.2f} s' for label, seconds in timings.items()]
