"""
The network: sections (lines with capacity attributes), their nodes and shortest paths.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
import shapely
from pyproj import CRS
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

from . import config as cfg
from .errors import InputDataError
from .translation import tr
from . import units


MAX_IDS = 20               # ids listed in an error message


def read_layer(source, fid=False):
    """GIS layer from a file or a QGIS source (``file.gpkg|layername=name``), or legacy SENSE csv (WKT first column).
    :param fid: add the column ``cfg.f_fid`` with the feature ids of the layer (the row numbers of a legacy csv)

    The shapefile of a legacy csv is read when there is one.
    """
    path, _, layer = str(source).partition('|layername=')
    path = Path(path)
    if path.suffix.lower() == '.csv' and path.with_suffix('.shp').is_file():
        path = path.with_suffix('.shp')
    if path.suffix.lower() != '.csv':
        if not fid:
            return gpd.read_file(path, layer=layer.split('|')[0] or None)
        frame = pyogrio.read_dataframe(path, layer=layer.split('|')[0] or None, fid_as_index=True)
        frame.insert(0, cfg.f_fid, frame.index.to_numpy())
        return frame.reset_index(drop=True)
    table = pd.read_csv(path, sep=';', dtype=str, encoding='latin-1')
    table = table.loc[:, ~table.columns.str.startswith('Unnamed')]
    frame = gpd.GeoDataFrame(table.iloc[:, 1:], geometry=gpd.GeoSeries.from_wkt(table.iloc[:, 0]))
    if fid:
        frame.insert(0, cfg.f_fid, np.arange(len(frame)))
    return frame


def layer_geometry(source):
    """Geometry type of a layer (``file`` or ``file|layername=name``): 'LineString', 'MultiPoint'... ('' if none)."""
    path, _, layer = str(source).partition('|layername=')
    try:
        return pyogrio.read_info(path, layer=layer or None)['geometry_type'] or ''
    except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError):
        return ''


def crs_name(crs):
    """``EPSG:<code>`` of a CRS (pyproj CRS or text), its WKT when it has no EPSG code, '' if ``None``."""
    if crs is None or crs == '':
        return ''
    crs = CRS(crs)
    return f'EPSG:{crs.to_epsg()}' if crs.to_epsg() else crs.to_wkt()


def check_crs(layers, crs=''):
    """Raise :class:`InputDataError` if the layers ``{name: GeoDataFrame}`` have different CRSs or, when the project
    CRS ``crs`` is given, another CRS or none."""
    found = {name: crs_name(layer.crs) for name, layer in layers.items()}
    if len(set(found.values())) > 1:
        raise InputDataError(tr('The layers have different CRSs: {layers}.').format(
            layers=', '.join('{} ({})'.format(name, c or tr('no CRS')) for name, c in found.items())))
    layers_crs = next(iter(found.values()), '')
    if crs and layers_crs != crs_name(crs):
        raise InputDataError(tr('The layers are in {layers_crs}, the project CRS is {crs}.').format(
            layers_crs=layers_crs or tr('no CRS'), crs=crs))


def find_column(columns, name, aliases=()):
    """Column among ``columns`` matching ``name`` or one of its aliases (case insensitive), else ``None``."""
    upper = {str(c).upper(): c for c in columns}
    return next((upper[n.upper()] for n in (name, *aliases) if n and n.upper() in upper), None)


class Network:
    """Sections of the network (GeoDataFrame with the ``cfg.f_*`` columns, in the internal units of
    :mod:`~q_dyna_flow.engine.units`) and their nodes.

    Node ``i`` is OD node ``i``; other nodes are section ends merged within ``tolerance``.
    """

    def __init__(self, sections, od_nodes, tolerance=0.005, scenario_type=cfg.k_ped):
        self.sections = sections.reset_index(drop=True)
        self.type = scenario_type
        self.nodes = self._build_nodes(od_nodes, tolerance)

    @classmethod
    def from_layer(cls, layer, od_nodes, fields=None, tolerance=0.005, scenario_type=cfg.k_ped,
                   vehicle_length=cfg.VEHICLE_LENGTH):
        """Network from a line layer, with the section fields of the scenario type (:data:`cfg.SECTION_FIELDS`,
        in the units of :data:`cfg.UNITS`), converted into internal units (see :mod:`~q_dyna_flow.engine.units`).

        :param fields: ``{cfg.f_*: field name}`` for fields not named as the columns.
        :param vehicle_length: cars: average length (m) of a vehicle in a queue.
        Sections with a non-empty status are ignored; the 2-way flow rate defaults to the 1-way one,
        the area to length x size; the length includes the slope between both ends.
        """
        section_type = units.base_type(scenario_type)
        fields = {column: (fields or {}).get(column) or column for column in cfg.SECTION_FIELDS[section_type]}
        required = cfg.REQUIRED_FIELDS[section_type]
        status = find_column(layer.columns, fields[cfg.f_status])
        if status:
            layer = layer[layer[status].isna() | (layer[status].astype(str).str.strip() == '')]
        s = gpd.GeoDataFrame(geometry=shapely.line_merge(layer.geometry.values), crs=layer.crs)
        for column, name in fields.items():
            source = find_column(layer.columns, name)
            if source is None and column in required:
                raise InputDataError(tr('Field {field} not found in the network layer.').format(field=name))
            s[column] = layer[source].to_numpy() if source else np.nan
        if (s.geom_type != 'LineString').any():
            raise InputDataError(tr('The network must contain single lines (a multi-part section was found).'))

        texts = [c for c in (cfg.f_id, cfg.f_name, cfg.f_one_way) if c in fields]
        text = s[texts].fillna('').astype(str).apply(lambda c: c.str.strip())
        s[cfg.f_id] = pd.to_numeric(text[cfg.f_id], errors='coerce').fillna(pd.Series(range(len(s)))).astype(int)
        s[cfg.f_name] = text[cfg.f_name]
        s[cfg.f_fid] = layer[cfg.f_fid].to_numpy() if cfg.f_fid in layer.columns else layer.index.to_numpy()
        column = find_column(layer.columns, (fields or {}).get(cfg.f_stop_and_go_id) or cfg.f_stop_and_go_id)
        s[cfg.f_stop_and_go_id] = layer[column].fillna('').astype(str).str.strip().to_numpy() if column else ''  # [stop and go]
        if cfg.f_one_way in fields:
            s[cfg.f_one_way] = text[cfg.f_one_way] != ''
        numeric = [c for c in cfg.NUMERIC_FIELDS if c in fields]
        s[numeric] = s[numeric].apply(pd.to_numeric, errors='coerce')
        wrong = s[cfg.f_type].isna() | (s[cfg.f_type] < 0) | (s[cfg.f_type] % 1 != 0)
        if wrong.any():                         # a missing type is not a connector
            raise InputDataError(tr('{field} must be an integer, {connector} or more, on every section (section '
                                    '{section}).').format(field=fields[cfg.f_type], connector=cfg.CONNECTOR_TYPE,
                                                          section=s[cfg.f_id][wrong].iloc[0]))
        s[numeric] = s[numeric].fillna(0.0)
        s[cfg.f_type] = s[cfg.f_type].astype(int)
        for column in (c for c in required if c != cfg.f_type):
            if (s[column] <= 0).any():
                raise InputDataError(tr('{field} must be positive on every section (section {section}).').format(
                    field=fields[column], section=s[cfg.f_id][s[column] <= 0].iloc[0]))
        s = units.sections_to_internal(s, section_type, vehicle_length)
        s.loc[s[cfg.f_fr_2w] <= 0, cfg.f_fr_2w] = s[cfg.f_fr_1w]
        s[cfg.f_length] = np.hypot(s.geometry.length, s[cfg.f_z_end] - s[cfg.f_z_start])
        s.loc[s[cfg.f_area] < cfg.MIN_AREA, cfg.f_area] = s[cfg.f_length] * s[cfg.f_size]
        return cls(s, od_nodes, tolerance, scenario_type)

    def _build_nodes(self, od_nodes, tolerance):
        """GeoDataFrame of nodes; fills the node columns of the sections."""
        s = self.sections
        xy = np.vstack([shapely.get_coordinates(od_nodes.geometry.values),
                        shapely.get_coordinates(shapely.get_point(s.geometry.values, 0)),
                        shapely.get_coordinates(shapely.get_point(s.geometry.values, -1))])
        pairs = cKDTree(xy).query_pairs(tolerance, output_type='ndarray')
        links = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(xy),) * 2)
        _, first, inverse = np.unique(connected_components(links, directed=False)[1], return_index=True,
                                      return_inverse=True)
        node = np.argsort(np.argsort(first))[inverse]       # numbered in order of first appearance
        n_od, n = len(od_nodes), len(s)
        if len(np.unique(node[:n_od])) < n_od:
            shared = pd.Series(node[:n_od]).duplicated(keep=False).to_numpy()
            ids = list(dict.fromkeys(od_nodes[cfg.f_od_id].to_numpy()[shared].tolist()))
            raise InputDataError(tr('{count} OD nodes are closer than the node tolerance ({tolerance:g} m), OD ids: '
                                    '{ids}.').format(count=int(shared.sum()), tolerance=tolerance,
                                                     ids=', '.join(map(str, ids[:MAX_IDS])) +
                                                     (f' (+{len(ids) - MAX_IDS})' if len(ids) > MAX_IDS else '')))
        s[cfg.f_node_from], s[cfg.f_node_to] = node[n_od:n_od + n], node[n_od + n:]
        return gpd.GeoDataFrame(geometry=gpd.points_from_xy(*xy[np.sort(first)].T), crs=s.crs)

    @property
    def links(self):
        """Directed links (start node, end node, section): both directions, except against one-way sections."""
        s = self.sections
        forward = pd.DataFrame({cfg.f_u: s[cfg.f_node_from], cfg.f_v: s[cfg.f_node_to], cfg.f_section: s.index})
        backward = forward[~s[cfg.f_one_way].to_numpy()].rename(columns={cfg.f_u: cfg.f_v, cfg.f_v: cfg.f_u})
        return pd.concat([forward, backward], ignore_index=True)

    def shortest_path_trees(self, speed, origins, by_distance=False):
        """({origin: predecessor array}, {(u, v): section}) of the shortest paths in travel time (``by_distance``: in
        length)."""
        links = self.links
        cost = self.sections[cfg.f_length] if by_distance else self.sections[cfg.f_length] / speed
        links[cfg.f_cost] = cost.to_numpy()[links[cfg.f_section]]
        links = links[np.isfinite(links[cfg.f_cost])]
        links = links.sort_values(cfg.f_cost).drop_duplicates([cfg.f_u, cfg.f_v])     # cheapest parallel section
        graph = csr_matrix((np.maximum(links[cfg.f_cost], 1e-9), (links[cfg.f_u], links[cfg.f_v])),
                           shape=(len(self.nodes),) * 2)
        _, predecessors = dijkstra(graph, indices=origins, return_predecessors=True)
        return dict(zip(origins, predecessors)), dict(zip(zip(links[cfg.f_u], links[cfg.f_v]), links[cfg.f_section]))

    @staticmethod
    def path(predecessors, section_of, origin, destination):
        """(nodes, sections) from origin to destination in a shortest path tree, ``None`` if unreachable."""
        nodes = [destination]
        while nodes[-1] != origin:
            if predecessors[nodes[-1]] < 0:
                return None
            nodes.append(int(predecessors[nodes[-1]]))
        nodes.reverse()
        return nodes, [section_of[link] for link in zip(nodes, nodes[1:])]

    def is_connector(self):
        return (self.sections[cfg.f_type] == cfg.CONNECTOR_TYPE).to_numpy()
