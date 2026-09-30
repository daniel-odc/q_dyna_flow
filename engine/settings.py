"""Parameters of a Q Dyna Flow run and exceptions."""
from dataclasses import dataclass, replace

FRUIN_LOS = (0.31, 0.43, 0.72, 1.08, 2.17, 4.0)  # upper densities (ppl/m2) of levels of service A to F


@dataclass(frozen=True)
class Settings:
    """All the parameters of a scenario.

    :param split_coefficients: demand shares assigned at each multi-path iteration (``(1,)`` = shortest path only).
    :param boundary_type: TYPE of the boundary sections linking OD nodes to the network.
    :param node_tolerance: distance (m) under which section ends are the same node.
    :param simulation_time: maximum simulated time (s).
    :param time_step: time resolution (s); cells are ``free speed x time step`` long.
    :param density_dependent: apply the flow/density curves (otherwise constant speed).
    :param smooth_profiles: interpolate the demand profiles linearly within their intervals.
    :param offset_walk_time: delay each path by its walk time (profiles given as arrivals).
    :param los_steps: upper densities of the levels of service A to F.
    :param stuck_steps: steps without any movement after which the network is considered stuck.
    """
    split_coefficients: tuple = (1.0,)
    boundary_type: int = 1
    node_tolerance: float = 0.005
    simulation_time: float = 3600.0
    time_step: float = 1.0
    density_dependent: bool = False
    smooth_profiles: bool = False
    offset_walk_time: bool = False
    los_steps: tuple = FRUIN_LOS
    stuck_steps: int = 10

    @property
    def n_steps(self):
        return int(round(self.simulation_time / self.time_step))

    def replace(self, **changes):
        return replace(self, **changes)


class QDynaFlowError(Exception):
    """Base class of the engine errors."""


class InputDataError(QDynaFlowError):
    """Missing or inconsistent input."""


class NoRouteError(QDynaFlowError):
    """Some OD pairs cannot be connected (``od_pairs`` lists them)."""

    def __init__(self, od_pairs):
        self.od_pairs = sorted(set(od_pairs))
        super().__init__("No route for OD pair(s): " + ", ".join(f"{o} -> {d}" for o, d in self.od_pairs))


class SimulationTimeTooShortError(QDynaFlowError):
    """The network is not empty at the end of the simulation (``result`` holds the partial result)."""

    def __init__(self, message, result=None):
        super().__init__(message)
        self.result = result
