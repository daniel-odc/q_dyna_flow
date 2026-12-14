"""
Checks of the input layers of a scenario.

Unlike :meth:`~q_dyna_flow.engine.network.Network.from_layer`, which stops at the first error, the checks
report every issue found, as ``(level, message)`` with level :data:`ERROR` (the network cannot be built),
:data:`WARNING` (it can, the result may not be the one expected) or :data:`INFO` (information, e.g. sections ignored).
"""
import numpy as np
import pandas as pd
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from . import config as cfg
from . import units
from .network import crs_name, find_column
from .translation import tr

ERROR, WARNING, INFO = 'error', 'warning', 'info'      # INFO: shown without colour (not a problem)
MAX_IDS = 10                # ids listed in a message


def _ids(values):
    """'1, 2, 3 (+5)': distinct values, the first MAX_IDS listed"""
    values = list(dict.fromkeys(values))
    more = f' (+{len(values) - MAX_IDS})' if len(values) > MAX_IDS else ''
    return ', '.join(map(str, values[:MAX_IDS])) + more


def _crs_issues(layer, crs):
    layer_crs = crs_name(layer.crs)
    if crs and layer_crs != crs_name(crs):
        return [(ERROR, tr('The layer is in {layer_crs}, the project CRS is {crs}.').format(
            layer_crs=layer_crs or tr('no CRS'), crs=crs))]
    return []


def check_input_network(layer, scenario_type, crs='', fields=None):
    """
    Issues of a network layer for a scenario type
    :param layer: GeoDataFrame of the sections
    :param crs: project CRS
    :param fields: ``{cfg.f_*: field}`` for the fields not named as the standard fields
    :return: list of (level, message)
    """
    if layer.empty:
        return [(WARNING, tr('The layer has no section.'))]
    section_type, fields = units.base_type(scenario_type), fields or {}
    column = {field: find_column(layer.columns, fields.get(field) or field)
              for field in cfg.SECTION_FIELDS[section_type]}
    ids = layer[column[cfg.f_id]] if column[cfg.f_id] else pd.Series(range(len(layer)), index=layer.index)
    fids = layer[cfg.f_fid] if cfg.f_fid in layer.columns else pd.Series(range(len(layer)), index=layer.index)   # shown
    issues = []

    lines = layer.geom_type.isin(['LineString', 'MultiLineString'])
    if not lines.all():
        issues.append((ERROR, tr('{count} features are not lines (fid: {ids}).').format(
            count=int((~lines).sum()), ids=_ids(fids[~lines]))))
    merged = shapely.line_merge(layer.geometry[lines].values)
    several = pd.Series(shapely.get_type_id(merged) != shapely.GeometryType.LINESTRING, index=layer.index[lines])
    if several.any():
        issues.append((ERROR, tr('{count} sections have several parts (fid: {ids}).').format(
            count=int(several.sum()), ids=_ids(fids[several[several].index]))))

    for field in cfg.REQUIRED_FIELDS[section_type]:
        if column[field] is None:
            issues.append((ERROR, tr('Required field {field} not found.').format(field=fields.get(field) or field)))
            continue
        values = pd.to_numeric(layer[column[field]], errors='coerce')
        if field == cfg.f_type:                 # integer, CONNECTOR_TYPE or more
            wrong = values.isna() | (values < cfg.CONNECTOR_TYPE) | (values % 1 != 0)
            if wrong.any():
                issues.append((ERROR, tr('{field}: {count} sections without a type (integer, {connector} = '
                                         'connector) (fid: {ids}).').format(field=column[field], count=int(wrong.sum()),
                                                                            connector=cfg.CONNECTOR_TYPE,
                                                                            ids=_ids(fids[wrong]))))
            continue
        wrong = values.isna() | (values <= 0)
        if wrong.any():
            issues.append((ERROR, tr('{field}: {count} sections without a positive value (fid: {ids}).').format(
                field=column[field], count=int(wrong.sum()), ids=_ids(fids[wrong]))))

    if column[cfg.f_status]:
        status = layer[column[cfg.f_status]]
        ignored = status.notna() & (status.astype(str).str.strip() != '')
        if ignored.all():
            issues.append((WARNING, tr('Every section has a status ({field} not empty): they are all ignored, the network '
                                       'is empty. Empty the field of the sections to use them.').format(
                field=column[cfg.f_status])))
        elif ignored.any():
            issues.append((INFO, tr('{count} sections have a status ({field} not empty, e.g. "closed"): they are ignored '
                                    'by the simulation, as if they were not in the network (fid: {ids}). Empty the field '
                                    'to use them.').format(count=int(ignored.sum()), field=column[cfg.f_status],
                                                              ids=_ids(fids[ignored]))))
    if column[cfg.f_id]:
        twice = ids.notna() & ids.duplicated(keep=False)
        if twice.any():
            issues.append((WARNING, tr('{count} sections share their id with another one (fid: {ids}).').format(
                count=int(twice.sum()), ids=_ids(fids[twice]))))
    types = pd.to_numeric(layer[column[cfg.f_type]], errors='coerce') if column[cfg.f_type] else None
    if types is not None and not (types == cfg.CONNECTOR_TYPE).any():
        issues.append((WARNING, tr('No connector section (type {type}): the OD nodes are not connected.').format(
            type=cfg.CONNECTOR_TYPE)))
    return issues + _crs_issues(layer, crs)

def check_input_od_nodes(layer, crs='', tolerance=0.005, id_field=cfg.f_od_id):
    """
    Issues of an OD-node layer
    :param layer: GeoDataFrame of the OD nodes
    :param crs: project CRS
    :param tolerance: node tolerance of the scenario (m)
    :param id_field: field of the OD ids
    :return: list of (level, message)
    """
    if layer.empty:
        return [(WARNING, tr('The layer has no OD node.'))]
    issues = []
    points = layer.geom_type.isin(['Point', 'MultiPoint'])
    if not points.all():
        issues.append((ERROR, tr('{count} features are not points.').format(count=int((~points).sum()))))
    column = find_column(layer.columns, id_field)
    if column is None:
        issues.append((ERROR, tr('Field {field} (OD ids) not found.').format(field=id_field)))
        ids = pd.Series(range(len(layer)), index=layer.index)
    else:
        ids = pd.to_numeric(layer[column], errors='coerce')
        if ids.isna().any():
            issues.append((ERROR, tr('{count} OD nodes without OD id.').format(count=int(ids.isna().sum()))))
        twice = ids.notna() & ids.duplicated(keep=False)
        if twice.any():
            issues.append((ERROR, tr('{count} duplicated node IDs: {ids}.').format(
                count=int(twice.sum()), ids=_ids(ids[twice].astype(int)))))
    xy = shapely.get_coordinates(layer.geometry.centroid.values)
    pairs = cKDTree(xy).query_pairs(tolerance) if len(xy) > 1 else set()
    values = ids.to_numpy()
    close = sorted({i for pair in pairs if values[pair[0]] != values[pair[1]] for i in pair})   # duplicates aside
    if close:
        issues.append((ERROR, tr('{count} OD nodes are closer than the node tolerance ({tolerance:g} m) (OD ids: '
                                 '{ids}).').format(count=len(close), tolerance=tolerance,
                                                   ids=_ids(int(v) if pd.notna(v) else '?' for v in ids.iloc[close]))))
    return issues + _crs_issues(layer, crs)


def unconnected_od_ids(od_nodes, network, tolerance=0.005, fields=None, id_field=cfg.f_od_id):
    """
    OD ids of the OD nodes not connected to the network: no end of a connector section (type
    ``cfg.CONNECTOR_TYPE``, not ignored by its status) closer than the node tolerance
    :param od_nodes, network: GeoDataFrames of the OD nodes and of the sections
    :param fields: ``{cfg.f_*: field}`` of the network fields not named as the standard fields
    :return: set of OD ids
    """
    fields = fields or {}
    id_column = find_column(od_nodes.columns, id_field)
    type_column = find_column(network.columns, fields.get(cfg.f_type) or cfg.f_type)
    if id_column is None or od_nodes.empty:
        return set()
    ids = pd.to_numeric(od_nodes[id_column], errors='coerce')
    connectors = network.iloc[0:0]
    if type_column is not None and not network.empty:
        connectors = network[pd.to_numeric(network[type_column], errors='coerce') == cfg.CONNECTOR_TYPE]
        status_column = find_column(network.columns, fields.get(cfg.f_status) or cfg.f_status)
        if status_column is not None:
            status = connectors[status_column]
            connectors = connectors[status.isna() | (status.astype(str).str.strip() == '')]
    lines = shapely.get_parts(connectors.geometry.values)
    ends = shapely.get_coordinates(shapely.boundary(lines)) if len(lines) else []
    if not len(ends):
        return {int(i) for i in ids.dropna()}
    distances, _ = cKDTree(ends).query(shapely.get_coordinates(od_nodes.geometry.centroid.values))
    return {int(i) for i, d in zip(ids, distances) if pd.notna(i) and d > tolerance}


def check_demand(matrix, od_nodes=None, network=None, tolerance=0.005, fields=None, id_field=cfg.f_od_id):
    """
    Warnings of an OD matrix: origins and destinations not in the OD-node layer, or not connected to the network
    (see :func:`unconnected_od_ids`)
    :param matrix: DataFrame, index = origins, columns = destinations
    :param od_nodes, network: GeoDataFrames of the OD-node and network layers (None: not checked)
    :return: list of (WARNING, message)
    """
    if matrix is None or matrix.empty or od_nodes is None:
        return []
    issues = []
    column = find_column(od_nodes.columns, id_field)
    known = set(pd.to_numeric(od_nodes[column], errors='coerce').dropna().astype(int)) if column else set()
    for what, ids in ((tr('Origins'), matrix.index), (tr('Destinations'), matrix.columns)):
        missing = [int(i) for i in ids if int(i) not in known]
        if missing:
            issues.append((WARNING, tr('{what} not in the OD-node layer ({count}): {ids}').format(
                count=len(missing), what=what, ids=_ids(missing))))
    if network is not None:
        unconnected = unconnected_od_ids(od_nodes, network, tolerance, fields, id_field)
        for what, ids in ((tr('Origins'), matrix.index), (tr('Destinations'), matrix.columns)):
            alone = [int(i) for i in ids if int(i) in unconnected]
            if alone:
                issues.append((WARNING, tr('{what} not connected to a connector section of the network ({count}): '
                                           '{ids}').format(count=len(alone), what=what, ids=_ids(alone))))
    return issues


def od_id_duplicates(layer, id_field=cfg.f_od_id, tolerance=0.005):
    """
    Duplicated OD ids of an OD-node layer
    :return: number of OD nodes dropped by keeping the first node of each OD id, and
        {OD id: [(x, y), ...]} of the OD ids found at several locations (farther than `tolerance`)
    """
    column = find_column(layer.columns, id_field)
    if column is None or layer.empty:
        return 0, {}
    ids = pd.to_numeric(layer[column], errors='coerce')
    twice = ids.notna() & ids.duplicated(keep=False)
    xy = pd.DataFrame(shapely.get_coordinates(layer.geometry.centroid.values), index=layer.index, columns=['x', 'y'])
    places = {}
    for od_id, group in xy[twice].groupby(ids[twice]):
        if (((group - group.iloc[0]) ** 2).sum(axis=1) ** 0.5 > tolerance).any():
            places[int(od_id)] = [(round(x, 2), round(y, 2)) for x, y in group.to_numpy()]
    return int((ids.notna() & ids.duplicated()).sum()), places


# # Links of a network: errors and warnings shown in the Network tab ----------------------------------------------------
# #     fields compared to know if the attributes change from a link to the next one (ids, names, status, altitudes and
# #     the initial population do not count: they do not change the way the link is simulated)
COMPARED_FIELDS = (cfg.f_type, cfg.f_speed, cfg.f_width, cfg.f_nb_lanes, cfg.f_max_density, cfg.f_fr_1w, cfg.f_fr_2w,
                   cfg.f_throughput, cfg.f_one_way)


def _end_points(geometries):
    """(start, end) coordinates (n, 2) of lines (NaN for a geometry that is not a line once merged)"""
    merged = shapely.line_merge(geometries)
    lines = shapely.get_type_id(merged) == shapely.GeometryType.LINESTRING
    start, end = (shapely.get_coordinates(shapely.get_point(merged[lines], i)) for i in (0, -1))
    xy = np.full((2, len(geometries), 2), np.nan)
    xy[0, lines], xy[1, lines] = start, end
    return xy[0], xy[1]


def _node_ids(points, tolerance):
    """Node number of each point: the points closer than the tolerance are the same node (connected groups)"""
    pairs = cKDTree(points).query_pairs(tolerance, output_type='ndarray')
    graph = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(points), len(points)))
    return connected_components(graph, directed=False)[1]


def unreachable_flow_rate(values, scenario_type, vehicle_length=cfg.VEHICLE_LENGTH):
    """Links whose flow rate the dynamic assignment cannot reach (array of bool): the cells are as long as a time step
    at free speed, so a cell holds at most max density x free speed x time step (per size unit) and accepts only its
    free space; when this is less than twice what it passes in a step (flow rate x time step), the model passes at
    most half of it: max density x free speed / 2. Pedestrians: the larger of the one-way and two-way flow rates (two
    ways share the space); cars: max density 1 / vehicle length per lane. Connectors (no storage limit) are not checked.
    :param values: ``{cfg.f_*: array}`` of the section fields, in the units of the type (missing values: not checked;
        without ``cfg.f_type``, every link is checked)
    """
    t = units.base_type(scenario_type)
    speed = units.to_internal(values[cfg.f_speed], cfg.f_speed, t)
    if t == cfg.k_cars:
        flow_rate = units.to_internal(values[cfg.f_throughput], cfg.f_throughput, t)
        max_density = np.full(len(speed), 1.0 / vehicle_length)
    else:
        flow_rate = units.to_internal(values[cfg.f_fr_1w], cfg.f_fr_1w, t)
        if cfg.f_fr_2w in values:
            flow_rate = np.fmax(flow_rate, units.to_internal(values[cfg.f_fr_2w], cfg.f_fr_2w, t))
        max_density = units.to_internal(values[cfg.f_max_density], cfg.f_max_density, t)
    with np.errstate(invalid='ignore'):
        wrong = np.nan_to_num(max_density * speed < 2 * flow_rate * (1 - 1e-9), nan=False).astype(bool)
    if cfg.f_type in values:
        wrong &= np.asarray(values[cfg.f_type]) != cfg.CONNECTOR_TYPE
    return wrong


def check_network_links(layer, od_nodes=None, scenario_type=cfg.k_ped, tolerance=0.005, fields=None,
                        id_field=cfg.f_od_id, vehicle_length=cfg.VEHICLE_LENGTH):
    """
    Issues of the links of a network (those without status), by link: the links are identified by their fid, the
    feature id of the layer (column ``cfg.f_fid``, else the row numbers), to select them in QGIS
    * errors: a required attribute is not filled in; a link connected to an OD node is not a connector (type
      ``cfg.CONNECTOR_TYPE``);
    * warnings: a link split for no reason. The links are split into cells of the length of a time step: the shorter the
      links, the larger the rounding error. A link should end where there is a crossroad (at least 3 links, connectors
      included, meet at its end; cars, whose links are one way: at least 3 neighbouring nodes) or where the attributes
      change (``COMPARED_FIELDS``); the OD nodes are ends too;
    * warnings: a flow rate the dynamic assignment cannot reach (:func:`unreachable_flow_rate`).
    :param layer: GeoDataFrame of the links
    :param od_nodes: GeoDataFrame of the OD nodes (None: the connectors are not checked)
    :param fields: ``{cfg.f_*: field}`` for the fields not named as the standard fields
    :param vehicle_length: cars: length of a vehicle (m), giving the max density
    :return: list of (level, message, feature ids)
    """
    section_type, fields = units.base_type(scenario_type), fields or {}
    if layer.empty:
        return []
    column = {field: find_column(layer.columns, fields.get(field) or field) for field in cfg.SECTION_FIELDS[section_type]}
    fid = layer[cfg.f_fid].to_numpy() if cfg.f_fid in layer.columns else np.arange(len(layer))
    names = fid                                     # the links are identified by their fid
    active = np.ones(len(layer), bool)
    if column[cfg.f_status]:
        status = layer[column[cfg.f_status]]
        active = (status.isna() | (status.astype(str).str.strip() == '')).to_numpy()
    issues = []

    def issue(level, text, mask):
        issues.append((level, text.format(count=int(mask.sum()), ids=_ids(names[mask])), [int(i) for i in fid[mask]]))

    # # Attributes to fill in:
    for field in cfg.REQUIRED_FIELDS[section_type]:
        if column[field] is None:
            issues.append((ERROR, tr('Required field {field} not found.').format(field=fields.get(field) or field), []))
            continue
        values = pd.to_numeric(layer[column[field]], errors='coerce')
        if field == cfg.f_type:
            wrong = (values.isna() | (values < cfg.CONNECTOR_TYPE) | (values % 1 != 0)).to_numpy()
        else:
            wrong = (values.isna() | (values <= 0)).to_numpy()
        wrong = wrong & active
        if wrong.any():
            issue(ERROR, tr('{field}: {count} links without a value (fid: {ids}).').format(
                field=column[field], count='{count}', ids='{ids}'), wrong)

    # # Links connected to an OD node: connectors
    start, end = _end_points(layer.geometry.values)
    valid = active & ~np.isnan(start[:, 0])
    od_xy = shapely.get_coordinates(od_nodes.geometry.centroid.values) if od_nodes is not None and len(od_nodes) else None
    if od_xy is not None and column[cfg.f_type]:
        tree = cKDTree(od_xy)
        touching = np.zeros(len(layer), bool)
        for ends in (start, end):
            distance = np.full(len(layer), np.inf)
            distance[valid] = tree.query(ends[valid])[0]
            touching |= distance <= tolerance
        types = pd.to_numeric(layer[column[cfg.f_type]], errors='coerce').to_numpy()
        wrong = touching & valid & (types != cfg.CONNECTOR_TYPE)
        if wrong.any():
            issue(ERROR, tr('{count} links connected to an OD node are not connectors (type {type}) (fid: {ids}).').format(
                count='{count}', ids='{ids}', type=cfg.CONNECTOR_TYPE), wrong)

    # # Flow rates the dynamic assignment cannot reach
    if all(column[field] for field in cfg.REQUIRED_FIELDS[section_type]):
        values = {field: pd.to_numeric(layer[column[field]], errors='coerce').to_numpy()
                  for field in (cfg.f_type, cfg.f_speed, cfg.f_max_density, cfg.f_fr_1w, cfg.f_fr_2w, cfg.f_throughput)
                  if column.get(field)}
        wrong = unreachable_flow_rate(values, section_type, vehicle_length) & active
        if wrong.any():
            issue(WARNING, tr('{count} links have a flow rate the dynamic assignment cannot reach: their max density x '
                              'free speed is less than twice their flow rate (cars: 1 / vehicle length x free speed). '
                              'The model passes at most max density x free speed / 2 on them, and their densities '
                              'alternate from a time step to the next (fid: {ids}).').format(
                count='{count}', ids='{ids}'), wrong)

    # # Links split for no reason
    index = np.flatnonzero(valid)
    if len(index) > 1:
        points = np.vstack([start[index], end[index]])
        node = _node_ids(points, tolerance)
        first, last = node[:len(index)], node[len(index):]
        od_nodes_ids = set()
        if od_xy is not None:
            tree = cKDTree(points)
            od_nodes_ids = {int(node[j]) for found in tree.query_ball_point(od_xy, tolerance) for j in found}
        signature = [tuple(None if (isinstance(v, float) and np.isnan(v)) or v is None else (round(v, 6) if isinstance(v, float) else v)
                           for v in row)
                     for row in layer.iloc[index][[column[f] for f in COMPARED_FIELDS if column.get(f)]].itertuples(index=False)]
        cars = section_type == cfg.k_cars
        incident = {}                                   # {node: [(link, role)]}, role 0: start, 1: end
        for link, (a, b) in enumerate(zip(first, last)):
            incident.setdefault(int(a), []).append((link, 0))
            incident.setdefault(int(b), []).append((link, 1))
        useless = np.zeros(len(layer), bool)
        for n, links in incident.items():
            if n in od_nodes_ids:
                continue
            if cars:
                other = lambda link, role: int((last if role == 0 else first)[link])
                if len({other(*item) for item in links}) != 2:
                    continue
                for (l1, r1) in links:
                    for (l2, r2) in links:
                        if l1 != l2 and r1 != r2 and other(l1, r1) != other(l2, r2) and signature[l1] == signature[l2]:
                            useless[index[l1]] = useless[index[l2]] = True
            elif len(links) == 2 and links[0][0] != links[1][0] and signature[links[0][0]] == signature[links[1][0]]:
                useless[index[links[0][0]]] = useless[index[links[1][0]]] = True
        if useless.any():
            issue(WARNING, tr('{count} links are split for no reason: they meet at a vertex that is not a crossroad and '
                              'their attributes do not change, so they could be one longer link (shorter links make a '
                              'larger rounding error when they are split into cells) (fid: {ids}).').format(
                count='{count}', ids='{ids}'), useless)
    return issues
