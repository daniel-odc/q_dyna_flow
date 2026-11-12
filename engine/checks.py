"""
Checks of the input layers of a scenario.

Unlike :meth:`~q_dyna_flow.engine.network.Network.from_layer`, which stops at the first error, the checks
report every issue found, as ``(level, message)`` with level :data:`ERROR` (the network cannot be built) or
:data:`WARNING` (it can, the result may not be the one expected).
"""
import pandas as pd
import shapely
from scipy.spatial import cKDTree

from . import config as cfg
from . import units
from .network import crs_name, find_column
from .translation import tr

ERROR, WARNING = 'error', 'warning'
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
    issues = []

    lines = layer.geom_type.isin(['LineString', 'MultiLineString'])
    if not lines.all():
        issues.append((ERROR, tr('{count} features are not lines (ids: {ids}).').format(
            count=int((~lines).sum()), ids=_ids(ids[~lines]))))
    merged = shapely.line_merge(layer.geometry[lines].values)
    several = pd.Series(shapely.get_type_id(merged) != shapely.GeometryType.LINESTRING, index=layer.index[lines])
    if several.any():
        issues.append((ERROR, tr('{count} sections have several parts (ids: {ids}).').format(
            count=int(several.sum()), ids=_ids(ids[several[several].index]))))

    for field in cfg.REQUIRED_FIELDS[section_type]:
        if column[field] is None:
            issues.append((ERROR, tr('Required field {field} not found.').format(field=fields.get(field) or field)))
            continue
        values = pd.to_numeric(layer[column[field]], errors='coerce')
        if field == cfg.f_type:                 # integer, CONNECTOR_TYPE or more
            wrong = values.isna() | (values < cfg.CONNECTOR_TYPE) | (values % 1 != 0)
            if wrong.any():
                issues.append((ERROR, tr('{field}: {count} sections without a type (integer, {connector} = '
                                         'connector) (ids: {ids}).').format(field=column[field], count=int(wrong.sum()),
                                                                            connector=cfg.CONNECTOR_TYPE,
                                                                            ids=_ids(ids[wrong]))))
            continue
        wrong = values.isna() | (values <= 0)
        if wrong.any():
            issues.append((ERROR, tr('{field}: {count} sections without a positive value (ids: {ids}).').format(
                field=column[field], count=int(wrong.sum()), ids=_ids(ids[wrong]))))

    if column[cfg.f_status]:
        status = layer[column[cfg.f_status]]
        ignored = status.notna() & (status.astype(str).str.strip() != '')
        if ignored.all():
            issues.append((WARNING, tr('Every section has a status ({field}): they are all ignored.').format(
                field=column[cfg.f_status])))
        elif ignored.any():
            issues.append((WARNING, tr('{count} sections have a status ({field}): they are ignored.').format(
                count=int(ignored.sum()), field=column[cfg.f_status])))
    if column[cfg.f_id]:
        twice = ids.notna() & ids.duplicated(keep=False)
        if twice.any():
            issues.append((WARNING, tr('{count} sections share their id with another one (ids: {ids}).').format(
                count=int(twice.sum()), ids=_ids(ids[twice]))))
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
