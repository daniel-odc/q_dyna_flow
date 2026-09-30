"""
Readers of the legacy SENSE input files.

Each reader returns engine objects (:class:`~q_dyna_flow.engine.network.Network`,
:class:`~q_dyna_flow.engine.demand.ODMatrix`, ...). Network and OD-node layers can be legacy
WKT csv files or any GIS file readable by geopandas (see :mod:`q_dyna_flow.engine.io.gis`).
"""
import logging
from pathlib import Path as FilePath

import geopandas as gpd
import pandas as pd
import shapely

from .._numeric import legacy_float, legacy_int
from ..curves import FlowDensityTable, SpeedDensityCurves
from ..demand import DemandProfiles, ODMatrix, ODNodes
from ..exceptions import InputDataError
from ..manual_paths import ManualPaths
from ..network import Network
from ..paths import Path
from ..stop_and_go import StopAndGo
from .legacy_text import find_column, read_table

log = logging.getLogger(__name__)

PATH_LIST_SEPARATOR = "-"


class ArgFile(dict):
    """Parameters of a legacy ``.arg`` file (``PARAM_NAME;PARAM_VALUE;COMMENTS``).

    Behaves like a dict; the first occurrence of a key wins, as in the original engine.
    """

    def __init__(self, path=None):
        super().__init__()
        self.path = path
        if path is not None:
            for row in read_table(path, first_line=2):
                if row and row[0] and row[0] not in self:
                    self[row[0]] = row[1] if len(row) > 1 else ""

    def text(self, key, default=None):
        """Value of a key, ``default`` if the key is absent."""
        return self.get(key, default)

    def number(self, key, default=0.0):
        value = self.get(key)
        return default if value is None or value == "" else legacy_float(value)


def _strip_quotes(text):
    return text[1:-1] if len(text) >= 2 and text[0] == '"' and text[-1] == '"' else text


def read_wkt_csv(path):
    """Read a legacy semicolon csv with the WKT geometry in the first column.

    :returns: (GeoDataFrame with string attributes, list of the original WKT strings)
    """
    rows = read_table(path)
    header, records = rows[0], rows[1:]
    records = [r for r in records if any(value != "" for value in r)]
    wkt = [_strip_quotes(r[0]) for r in records]
    geometries = shapely.from_wkt(wkt, on_invalid="warn")
    frame = pd.DataFrame([r[1:] for r in records], columns=header[1:]) if records else \
        pd.DataFrame(columns=header[1:])
    frame = frame.loc[:, ~frame.columns.duplicated()]
    return gpd.GeoDataFrame(frame, geometry=list(geometries)), wkt


def read_layer(path):
    """Read a network / OD-node layer: legacy WKT csv or any GIS format.

    :returns: (GeoDataFrame, original WKT strings or ``None``)
    """
    path = FilePath(path)
    if path.suffix.lower() == ".csv":
        return read_wkt_csv(path)
    from .gis import read_gis_layer
    return read_gis_layer(path), None


def read_network(path, fields, legacy=True, after_route_choice=False):
    """Network from a layer file.

    :param after_route_choice: the layer is a ``networkAfterSP`` output (nodes and lengths known,
        no STATUS filtering).
    """
    frame, wkt = read_layer(path)
    return Network.from_geodataframe(frame, fields, compute_length=not after_route_choice,
                                     nodes_computed=after_route_choice, filter_status=not after_route_choice,
                                     check_values=True, legacy=legacy, wkt=wkt)


def read_od_nodes(path, id_field="OD_ID"):
    frame, _ = read_layer(path)
    return ODNodes.from_geodataframe(frame, id_field)


def read_od_matrix(matrix_path, profiles_path, od_nodes):
    """OD matrix and OD profile ids (the profile file is optional: all profiles 0 if missing)."""
    matrix_rows = read_table(matrix_path)
    profile_rows = None
    if profiles_path and FilePath(profiles_path).is_file():
        profile_rows = read_table(profiles_path)
    else:
        log.warning("OD profiles file %s not found: every OD uses profile 0.", profiles_path)
    return ODMatrix.from_tables(matrix_rows, profile_rows, od_nodes)


def read_demand_profiles(path):
    return DemandProfiles.from_table(read_table(path))


def read_speed_density_curves(path):
    return SpeedDensityCurves.from_table(read_table(path))


def read_flow_density_table(path, accuracy=100):
    return FlowDensityTable.from_table(read_table(path), accuracy)


def read_manual_paths(path, od_nodes):
    return ManualPaths.from_table(read_table(path), od_nodes)


def write_manual_paths(path, manual_paths, od_nodes):
    from .legacy_text import write_table
    write_table(path, manual_paths.to_table(od_nodes))


def read_stop_and_go(path, time_step, legacy=True):
    return StopAndGo.from_table(read_table(path, first_line=2), time_step, legacy)


def read_paths_list(path, od_nodes=None):
    """Path list file (``pathsListFile.csv``).

    OD user ids are kept in ``origin_id`` / ``destination_id``; record indexes are filled only
    if the OD nodes are given.
    """
    rows = read_table(path)
    header = rows[0]
    columns = {name: find_column(header, name, required=False) for name in
               ("Path rounded length", "Path length rounding error")}
    paths = []
    for row in rows[1:]:
        if not any(row):
            continue
        origin_id, destination_id = legacy_int(row[0]), legacy_int(row[1])
        nodes = [legacy_int(v) for v in row[5].split(PATH_LIST_SEPARATOR)] if row[5] else []
        sections = [legacy_int(v) for v in row[6].split(PATH_LIST_SEPARATOR)] if row[6] else []
        if not sections:
            raise InputDataError(f"Path from {origin_id} to {destination_id} is empty: check the OD matrix.")
        path = Path(od_nodes.index_of(origin_id) if od_nodes is not None else -1,
                    od_nodes.index_of(destination_id) if od_nodes is not None else -1,
                    legacy_float(row[2]), legacy_float(row[3]), legacy_int(row[4]), nodes, sections,
                    legacy_float(row[7]), legacy_float(row[8]), origin_id=origin_id, destination_id=destination_id)
        if columns["Path rounded length"] >= 0:
            path.rounded_length = legacy_float(row[columns["Path rounded length"]])
        paths.append(path)
    if not paths:
        raise InputDataError("Empty path file: check the OD matrix.")
    return paths
