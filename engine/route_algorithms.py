"""
Route choice algorithms: how the demand of each OD pair is spread over paths.

An algorithm is a function ``(network, volumes, origins, destinations, speed_curves, split_coefficients, by_distance,
max_paths)``: ``volumes`` is the demand of each OD pair, ``origins`` and ``destinations`` their node numbers (the
pairs of an origin follow each other). It returns ``(paths, no_route)``: ``paths`` is a :class:`PathArrays` (the paths
of the OD pairs as flat arrays; the shares of the paths of an OD pair sum to 1) and ``no_route`` the indexes of the OD
pairs without route (see :class:`Routes`).

To add an algorithm: a function here, registered in :data:`ALGORITHMS`, and its label in ``cfg.ROUTE_ALGORITHMS``
(same key).
"""
import numpy as np
import pandas as pd

from . import config as cfg
from . import units
from .errors import NotImplementedYetError
from .translation import tr


class PathArrays:
    """Paths of OD pairs as flat arrays (no Python object per path): ``pair`` (index of the OD pair), ``share`` of the
    demand of the pair, ``counts`` (number of sections of each path), ``sections`` and ``directions`` of all the paths
    one after the other"""

    def __init__(self, pair, share, counts, sections, directions):
        self.pair, self.share, self.counts = pair, share, counts
        self.sections, self.directions = sections, directions

    @classmethod
    def empty(cls):
        return cls(np.empty(0, np.int64), np.empty(0), np.empty(0, np.int64), np.empty(0, np.int32),
                   np.empty(0, np.int8))

    @classmethod
    def concatenate(cls, parts):
        parts = [part for part in parts if len(part.pair)]
        if not parts:
            return cls.empty()
        return cls(*(np.concatenate([getattr(part, name) for part in parts])
                     for name in ('pair', 'share', 'counts', 'sections', 'directions')))

    def merged(self):
        """Paths of the same OD pair with the same sections (found by several iterations) merged, their shares added;
        the order of first appearance is kept"""
        n = len(self.pair)
        offsets = np.r_[0, np.cumsum(self.counts)]
        position = np.arange(offsets[-1]) - np.repeat(offsets[:-1], self.counts)
        weights = np.random.default_rng(0).integers(1, 2 ** 62, size=int(self.counts.max()) + 1, dtype=np.int64)
        terms = (self.sections.astype(np.int64) + 1) * weights[position]          # wraps around: a 64 bit hash
        sums = np.add.reduceat(terms, offsets[:-1]) if len(terms) else np.zeros(n, np.int64)
        key = pd.DataFrame({'pair': self.pair, 'count': self.counts, 'hash': sums}).groupby(
            ['pair', 'count', 'hash'], sort=False).ngroup().to_numpy()
        unique, first = np.unique(key, return_index=True)
        if len(unique) == n:
            return self
        share = np.bincount(key, weights=self.share)
        keep = np.zeros(n, dtype=bool)
        keep[first] = True
        legs = np.repeat(keep, self.counts)
        return PathArrays(self.pair[keep], share[key[keep]], self.counts[keep], self.sections[legs],
                          self.directions[legs])


def assign(network, volumes, origins, destinations, speed_curves, coefficients, by_distance=False):
    """
    The assignment repeated for each coefficient: each iteration carries its share of the demand on the shortest
    paths, then the speed of the loaded sections is reduced with the speed/density curves (if any)
    """
    s = network.sections
    free_speed = s[cfg.f_speed].to_numpy(float)
    speed, load = free_speed.copy(), s[cfg.f_pop_init].to_numpy(float).copy()
    parts, lost = [], np.empty(0, np.int64)
    for coefficient in coefficients:
        chunks, lost = [], []
        for pair, counts, sections, directions, no_route in network.iter_shortest_paths(speed, origins, destinations,
                                                                                         by_distance):
            load += np.bincount(sections, weights=np.repeat(coefficient * volumes[pair], counts),
                                minlength=len(load))
            chunks.append(PathArrays(pair, np.full(len(pair), float(coefficient)), counts, sections, directions))
            lost.append(no_route)
        parts.append(PathArrays.concatenate(chunks))
        lost = np.concatenate(lost) if lost else np.empty(0, np.int64)
        loaded = load > 0
        if speed_curves is not None:
            density = units.from_internal(load[loaded] / s[cfg.f_area].to_numpy()[loaded], cfg.f_density,
                                          network.type)         # unit of the curves
            speed[loaded] = free_speed[loaded] * speed_curves(density, s[cfg.f_type].to_numpy()[loaded])
    paths = PathArrays.concatenate(parts)
    return (paths.merged() if len(coefficients) > 1 else paths), np.unique(lost)


def shortest_path(network, volumes, origins, destinations, speed_curves, split_coefficients, by_distance, max_paths):
    """All the demand of an OD pair on its shortest path (in travel time, or in distance)"""
    return assign(network, volumes, origins, destinations, speed_curves, (1.0,), by_distance)


def multi_paths(network, volumes, origins, destinations, speed_curves, split_coefficients, by_distance, max_paths):
    """The first share of the demand on the shortest path, the second on the next one (found once the loaded
    sections are slower)... one iteration per split coefficient (their number: the max number of paths)"""
    return assign(network, volumes, origins, destinations, speed_curves, split_coefficients or (1.0,), False)


def equilibrium(network, volumes, origins, destinations, speed_curves, split_coefficients, by_distance, max_paths):
    """Equilibrium between the paths of each OD pair, at most `max_paths` paths: not implemented yet"""
    raise NotImplementedYetError(tr('The equilibrium route choice is not implemented yet: choose the shortest path '
                                    'or the multi-paths.'))


ALGORITHMS = {'shortest_path': shortest_path, 'multi_paths': multi_paths, 'equilibrium': equilibrium}


def run(algorithm, network, volumes, origins, destinations, speed_curves, split_coefficients=(1.0,),
        by_distance=False, max_paths=3):
    """Route choice with the algorithm of key `algorithm` (see the module)"""
    if algorithm not in ALGORITHMS:
        raise NotImplementedYetError(tr('Unknown route choice algorithm: {name} (algorithms: {names}).').format(
            name=algorithm, names=', '.join(ALGORITHMS)))
    return ALGORITHMS[algorithm](network, volumes, origins, destinations, speed_curves, split_coefficients, by_distance,
                                 max_paths)
