"""Exceptions raised by the Q Dyna Flow engine."""


class QDynaFlowError(Exception):
    """Base class for every engine error."""


class InputDataError(QDynaFlowError):
    """An input file or layer is missing, malformed or inconsistent."""


class NoRouteError(QDynaFlowError):
    """No route could be found for one or several OD pairs.

    :param od_pairs: list of ``(origin_user_id, destination_user_id)`` tuples.
    """

    def __init__(self, od_pairs):
        self.od_pairs = list(od_pairs)
        listing = ", ".join(f"{o} -> {d}" for o, d in self.od_pairs)
        super().__init__(f"No route found for OD pair(s): {listing}")


class UTurnError(QDynaFlowError):
    """A path uses the same section twice in a row (typically created by a manual path)."""


class SimulationError(QDynaFlowError):
    """The dynamic simulation met a numerical inconsistency."""


class SimulationTimeTooShortError(SimulationError):
    """The maximum simulation time was reached before the network was cleared.

    The partial result is attached as ``result`` so it can still be inspected.
    """

    def __init__(self, message, result=None):
        super().__init__(message)
        self.result = result
