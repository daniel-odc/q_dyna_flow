"""
Settings of a Q Dyna Flow scenario.

Three small dataclasses group every parameter the engine needs:

* :class:`FieldMap` - the attribute names used in the network and OD-node layers,
* :class:`RouteChoiceSettings` - parameters of the route choice (static assignment),
* :class:`DynamicSettings` - parameters of the dynamic assignment.

The ``legacy`` flag reproduces the original C++ engine behaviour bit for bit, including
its known quirks (see ``docs/legacy_differences.md``). It is ``True`` by default so that
results stay comparable with past studies.
"""
from dataclasses import dataclass, fields, replace
from enum import Enum

from .exceptions import InputDataError

DEFAULT_LOS_STEPS = (0.31, 0.43, 0.72, 1.08, 2.17, 4.0)  # Fruin levels of service A..F (ppl/m2)


@dataclass(frozen=True)
class FieldMap:
    """Names of the attribute fields in the network and OD-node layers (case insensitive)."""
    section_id: str = "ID"
    section_name: str = "NAME"
    link_status: str = "STATUS"
    width: str = "WIDTH"
    max_density: str = "DENS_LIMIT"
    flow_rate_1w: str = "FR_LIM_1W"
    flow_rate_2w: str = "FR_LIM_2W"
    free_speed: str = "FREE_SPEED"
    area: str = "AREA"
    length: str = "LENGTH"
    section_type: str = "TYPE"
    initial_population: str = "POP_INIT"
    one_way: str = "ONE_WAY"
    z_start: str = "Zbeg"
    z_end: str = "Zend"
    node_from: str = "NodeFrom"
    node_to: str = "NodeTo"
    od_id: str = "OD_ID"

    # Keys used in the legacy ARG files for each attribute
    ARG_KEYS = {
        "sect_id": "section_id", "sect_name": "section_name", "link_status": "link_status",
        "min_width": "width", "max_density": "max_density", "max_flowRate_1w": "flow_rate_1w",
        "max_flowRate_2w": "flow_rate_2w", "freeSpeed": "free_speed", "area": "area", "length": "length",
        "typeSection": "section_type", "initialPop": "initial_population", "oneWay": "one_way",
        "coord_z_start": "z_start", "coord_z_end": "z_end", "nodeFrom": "node_from", "nodeTo": "node_to",
        "od_id": "od_id",
    }

    @classmethod
    def from_arg(cls, arg_values):
        """Build a field map from the values of a legacy ARG file (missing keys keep defaults)."""
        values = {}
        for key, attribute in cls.ARG_KEYS.items():
            value = arg_values.get(key)
            if value:
                values[attribute] = value
        return cls(**values)


class AssignmentMethod(str, Enum):
    """Dynamic assignment method."""
    CONSTANT_SPEED = "Constant speed"
    SPEED_FUNCTION_OF_DENSITY = "Speed function of density"

    @classmethod
    def parse(cls, text):
        """Parse the method names used across SENSE versions ('PBM' applied the flow-density curves)."""
        normalised = (text or "").strip().lower()
        if normalised in ("constant speed",):
            return cls.CONSTANT_SPEED
        if normalised in ("speed function of density", "pbm", "population based"):
            return cls.SPEED_FUNCTION_OF_DENSITY
        if normalised in ("fdm", "finite differences"):
            raise InputDataError("The finite difference method (FDM) was experimental in SENSE and is not supported.")
        raise InputDataError(f"Unknown assignment method: {text!r}")


@dataclass(frozen=True)
class RouteChoiceSettings:
    """Parameters of the route choice.

    :param split_coefficients: share of the OD demand assigned at each iteration of the multi-path
        assignment (``(1.0,)`` = all-or-nothing on the shortest path).
    :param boundary_type: value of the TYPE field identifying boundary sections (OD connectors).
    :param node_tolerance: distance under which two section ends are considered the same node.
    :param legacy: reproduce the original engine exactly (see module docstring).
    """
    split_coefficients: tuple = (1.0,)
    boundary_type: int = 1
    node_tolerance: float = 0.005
    legacy: bool = True


@dataclass(frozen=True)
class DynamicSettings:
    """Parameters of the dynamic assignment.

    :param simulation_time: maximum simulated time (seconds).
    :param time_step: time resolution (seconds). Cells are ``free_speed * time_step`` long.
    :param method: :class:`AssignmentMethod`.
    :param los_density_steps: upper density bounds of levels of service A to F (ppl/m2).
    :param export_time_step: time step of the dynamic output (seconds).
    :param clear_time_category: clearance times are rounded up to this step (seconds) in outputs.
    :param date: date prefix written in the dynamic output timestamps.
    :param smooth_profiles: linearly smooth the demand profiles within each profile interval.
    :param offset_walk_time: shift each path profile by its walk time (arrivals at destination).
    :param boundary_type: value of the TYPE field identifying boundary sections.
    :param flow_density_accuracy: number of interpolation steps per unit of density and direction share.
    :param legacy: reproduce the original engine exactly.
    """
    simulation_time: float = 3600.0
    time_step: float = 1.0
    method: AssignmentMethod = AssignmentMethod.CONSTANT_SPEED
    los_density_steps: tuple = DEFAULT_LOS_STEPS
    export_time_step: float = 0.0
    clear_time_category: int = 1
    date: str = ""
    smooth_profiles: bool = False
    offset_walk_time: bool = False
    boundary_type: int = 1
    flow_density_accuracy: int = 100
    legacy: bool = True

    @property
    def n_time_steps(self):
        """Number of simulation steps (legacy rounding)."""
        from ._numeric import c_round
        return int(c_round(self.simulation_time / self.time_step))

    def with_changes(self, **changes):
        """Return a copy with some parameters changed."""
        return replace(self, **changes)


def settings_as_dict(settings):
    """Plain dictionary view of a settings dataclass (for logs and summaries)."""
    return {f.name: getattr(settings, f.name) for f in fields(settings)}


__all__ = ["FieldMap", "AssignmentMethod", "RouteChoiceSettings", "DynamicSettings", "DEFAULT_LOS_STEPS",
           "settings_as_dict"]
