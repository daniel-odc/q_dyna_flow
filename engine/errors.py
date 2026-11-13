"""Exceptions of the engine."""
from .translation import tr


class QDynaFlowError(Exception):
    """Base class of the engine errors."""


class InputDataError(QDynaFlowError):
    """Missing or inconsistent input."""


class NoRouteError(QDynaFlowError):
    """Some OD pairs cannot be connected (``od_pairs`` lists them)."""

    def __init__(self, od_pairs):
        self.od_pairs = sorted(set(od_pairs))
        super().__init__(tr('No route for OD pair(s): {pairs}').format(
            pairs=', '.join(f'{o} -> {d}' for o, d in self.od_pairs)))


class NotImplementedYetError(QDynaFlowError):
    """A feature selected in the settings is not implemented yet (e.g. the equilibrium route choice)."""


class SimulationTimeTooShortError(QDynaFlowError):
    """The network is not empty at the end of the simulation (``result`` holds the partial result)."""

    def __init__(self, message, result=None):
        super().__init__(message)
        self.result = result
