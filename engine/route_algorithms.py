"""
Route choice algorithms: how the demand of each OD pair is spread over paths.

An algorithm is a function ``(network, pairs, node_of, speed_curves, split_coefficients, by_distance, max_paths)``
returning ``(found, no_route)``: ``found = {(origin, destination, sections): [nodes, share]}`` (the shares of the
paths of an OD pair sum to 1) and ``no_route`` the list of the OD pairs without route (see :class:`Routes`).

To add an algorithm: a function here, registered in :data:`ALGORITHMS`, and its label in ``cfg.ROUTE_ALGORITHMS``
(same key).
"""
import numpy as np

from . import config as cfg
from . import units
from .errors import NotImplementedYetError
from .translation import tr


def assign(network, pairs, node_of, speed_curves, coefficients, by_distance=False):
    """
    The assignment repeated for each coefficient: each iteration carries its share of the demand on the shortest
    paths, then the speed of the loaded sections is reduced with the speed/density curves (if any)
    """
    s = network.sections
    free_speed = s[cfg.f_speed].to_numpy(float)
    speed, load = free_speed.copy(), s[cfg.f_pop_init].to_numpy(float).copy()
    found, no_route = {}, []
    for coefficient in coefficients:
        trees, section_of = network.shortest_path_trees(speed, sorted({node_of[o] for o, _ in pairs.index}),
                                                        by_distance)
        for (o, d), volume in pairs[cfg.f_demand].items():
            route = network.path(trees[node_of[o]], section_of, node_of[o], node_of[d])
            if route is None:
                no_route.append((o, d))
                continue
            found.setdefault((o, d, tuple(route[1])), [route[0], 0.0])[1] += coefficient
            np.add.at(load, route[1], coefficient * volume)
        loaded = load > 0
        if speed_curves is not None:
            density = units.from_internal(load[loaded] / s[cfg.f_area].to_numpy()[loaded], cfg.f_density,
                                          network.type)         # unit of the curves
            speed[loaded] = free_speed[loaded] * speed_curves(density, s[cfg.f_type].to_numpy()[loaded])
    return found, no_route


def shortest_path(network, pairs, node_of, speed_curves, split_coefficients, by_distance, max_paths):
    """All the demand of an OD pair on its shortest path (in travel time, or in distance)"""
    return assign(network, pairs, node_of, speed_curves, (1.0,), by_distance)


def multi_paths(network, pairs, node_of, speed_curves, split_coefficients, by_distance, max_paths):
    """The first share of the demand on the shortest path, the second on the next one (found once the loaded
    sections are slower)... one iteration per split coefficient (their number: the max number of paths)"""
    return assign(network, pairs, node_of, speed_curves, split_coefficients or (1.0,), False)


def equilibrium(network, pairs, node_of, speed_curves, split_coefficients, by_distance, max_paths):
    """Equilibrium between the paths of each OD pair, at most `max_paths` paths: not implemented yet"""
    raise NotImplementedYetError(tr('The equilibrium route choice is not implemented yet: choose the shortest path '
                                    'or the multi-paths.'))


ALGORITHMS = {'shortest_path': shortest_path, 'multi_paths': multi_paths, 'equilibrium': equilibrium}


def run(algorithm, network, pairs, node_of, speed_curves, split_coefficients=(1.0,), by_distance=False, max_paths=3):
    """Route choice with the algorithm of key `algorithm` (see the module)"""
    if algorithm not in ALGORITHMS:
        raise NotImplementedYetError(tr('Unknown route choice algorithm: {name} (algorithms: {names}).').format(
            name=algorithm, names=', '.join(ALGORITHMS)))
    return ALGORITHMS[algorithm](network, pairs, node_of, speed_curves, split_coefficients, by_distance, max_paths)
