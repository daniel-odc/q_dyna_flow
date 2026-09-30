"""Routes used by the demand."""
from dataclasses import dataclass, field


def length_and_time(sections, network):
    """Length and free-flow travel time of a list of sections.

    Values are accumulated one by one from the last section to the first, which is the order
    used by the original engine (same floating point result).
    """
    length, time = 0.0, 0.0
    for section in reversed(sections):
        length += float(network.length[section])
        time += float(network.length[section]) / float(network.free_speed[section])
    return length, time


@dataclass
class Path:
    """A route used by a share of the demand of an OD pair.

    :param origin, destination: OD-node record indexes.
    :param demand: total demand of the OD pair.
    :param share: share of the OD demand using this path (0..1).
    :param profile_id: index of the demand profile.
    :param nodes: node ids from origin to destination.
    :param sections: section record ids from origin to destination (``len(nodes) - 1``).
    :param length: length (m), boundary sections excluded once the route choice is complete.
    :param travel_time: free-flow travel time (s), boundary sections excluded likewise.
    :param rounded_length: length once sections are split into cells (dynamic assignment).
    :param rounding_error: relative difference between ``rounded_length`` and ``length``.
    :param origin_id, destination_id: user ids of the OD nodes (``OD_ID`` field), used in outputs.
    """
    origin: int
    destination: int
    demand: float
    share: float
    profile_id: int
    nodes: list = field(default_factory=list)
    sections: list = field(default_factory=list)
    length: float = 0.0
    travel_time: float = 0.0
    rounded_length: float = None
    rounding_error: float = None
    origin_id: int = None
    destination_id: int = None

    @property
    def volume(self):
        """Number of people using the path."""
        return self.demand * self.share

    def direction_on(self, position, network):
        """1 if the section at ``position`` is walked from its first to its last vertex, else 2."""
        section = self.sections[position]
        forward = (self.nodes[position] == network.node_from[section]
                   and self.nodes[position + 1] == network.node_to[section])
        return 1 if forward else 2

    def has_u_turn(self):
        """True if the same section is used twice in a row."""
        return any(a == b for a, b in zip(self.sections, self.sections[1:]))

    def copy(self):
        return Path(self.origin, self.destination, self.demand, self.share, self.profile_id, list(self.nodes),
                    list(self.sections), self.length, self.travel_time, self.rounded_length, self.rounding_error,
                    self.origin_id, self.destination_id)
