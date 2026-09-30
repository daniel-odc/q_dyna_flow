"""Helpers shared by the tests: small synthetic networks built in memory."""
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import LineString, Point

from q_dyna_flow.engine import DemandProfiles, ODMatrix, ODNodes, Network

DATA = Path(__file__).parent / "data"
VALIDATION = DATA / "validation"


def section_table(lines, width=1.0, density=4.0, fr_1w=60.0, fr_2w=40.0, speed=1.0, types=None, one_way=None,
                  names=None):
    """GeoDataFrame of sections with the default SENSE field names."""
    n = len(lines)
    return gpd.GeoDataFrame({
        "ID": range(n), "NAME": names or [""] * n, "TYPE": types or [2] * n, "WIDTH": [width] * n,
        "DENS_LIMIT": [density] * n, "FR_LIM_1W": [fr_1w] * n, "FR_LIM_2W": [fr_2w] * n,
        "FREE_SPEED": [speed] * n, "AREA": [0.0] * n, "POP_INIT": [0.0] * n,
        "ONE_WAY": one_way or [""] * n,
    }, geometry=[LineString(line) for line in lines])


def corridor(length=100.0, boundary_length=10.0, **attributes):
    """Straight corridor: boundary - corridor - boundary, OD nodes 1 (west) and 2 (east)."""
    b, l = boundary_length, length
    lines = [[(0, 0), (b, 0)], [(b, 0), (b + l, 0)], [(b + l, 0), (2 * b + l, 0)]]
    network = Network.from_geodataframe(section_table(lines, types=[1, 2, 1], **attributes))
    nodes = ODNodes([1, 2], [0.0, 2 * b + l], [0.0, 0.0])
    return network, nodes


def od_matrix(nodes, demand):
    """OD matrix from a ``{(origin id, destination id): demand}`` dict, all profiles 0."""
    matrix = np.zeros((len(nodes), len(nodes)))
    for (o, d), value in demand.items():
        matrix[nodes.index_of(o), nodes.index_of(d)] = value
    return ODMatrix(matrix, np.zeros_like(matrix, dtype=int))


def everything_at_start(n_intervals=4, minutes=15):
    """Profile 0: the whole demand enters in the first interval."""
    shares = np.zeros(n_intervals)
    shares[0] = 1.0
    return DemandProfiles(np.arange(n_intervals) * minutes, [shares])


def od_points(nodes):
    return gpd.GeoDataFrame({"OD_ID": nodes.user_id}, geometry=[Point(x, y) for x, y in zip(nodes.x, nodes.y)])
