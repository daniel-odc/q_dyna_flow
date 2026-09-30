"""
The network: sections (lines with capacity attributes) and nodes.

:func:`read_sections` turns any line layer into a GeoDataFrame with standard column names;
:func:`add_nodes` numbers the nodes (OD nodes first, then section ends merged within a tolerance).
"""
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from .settings import InputDataError

# Standard column -> field name in SENSE layers (fields of the first SENSE version as aliases)
FIELDS = {"id": "ID", "name": "NAME", "status": "STATUS", "type": "TYPE", "width": "WIDTH",
          "max_density": "DENS_LIMIT", "fr_1w": "FR_LIM_1W", "fr_2w": "FR_LIM_2W", "speed": "FREE_SPEED",
          "area": "AREA", "pop_init": "POP_INIT", "one_way": "ONE_WAY", "z_start": "ZBEG", "z_end": "ZEND"}
ALIASES = {"max_density": ("MAX_DENS",), "fr_1w": ("FR_LIMIT", "FLOW_RATE"), "area": ("SURFACE",)}
REQUIRED = ("type", "width", "max_density", "fr_1w", "speed")


def _column(frame, name, aliases=()):
    upper = {c.upper(): c for c in frame.columns}
    return next((upper[n.upper()] for n in (name, *aliases) if n and n.upper() in upper), None)


def read_sections(layer, fields=None):
    """Standardised sections from a line GeoDataFrame.

    :param fields: ``{standard column: field name}`` overriding :data:`FIELDS` (case insensitive).
    Sections with a non-empty STATUS are ignored; FR_LIM_2W defaults to FR_LIM_1W; AREA to
    length x width; the length is the 3D length for a constant slope between ZBEG and ZEND.
    """
    fields = {**FIELDS, **(fields or {})}
    status = _column(layer, fields["status"])
    if status:
        layer = layer[layer[status].isna() | (layer[status].astype(str).str.strip() == "")]
    sections = gpd.GeoDataFrame(geometry=shapely.line_merge(layer.geometry.values), crs=layer.crs)
    for key, name in fields.items():
        column = _column(layer, name, ALIASES.get(key, ()))
        if column is None and key in REQUIRED:
            raise InputDataError(f"Field {name} not found in the network layer.")
        sections[key] = layer[column].to_numpy() if column else np.nan
    if (sections.geom_type != "LineString").any():
        raise InputDataError("The network must contain single lines (a multi-part section was found).")

    text = sections[["id", "name", "one_way"]].fillna("").astype(str).apply(lambda s: s.str.strip())
    sections["id"] = pd.to_numeric(text["id"], errors="coerce").fillna(pd.Series(range(len(sections)))).astype(int)
    sections["name"] = text["name"]
    sections["one_way"] = text["one_way"] != ""
    numeric = ["type", "width", "max_density", "fr_1w", "fr_2w", "speed", "area", "pop_init", "z_start", "z_end"]
    sections[numeric] = sections[numeric].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    sections["type"] = sections["type"].astype(int)
    s = sections   # (column access with brackets: length, area and type are also geometry properties)
    s.loc[s["fr_2w"] <= 0, "fr_2w"] = s["fr_1w"]
    s["length"] = np.hypot(s.geometry.length, s["z_end"] - s["z_start"])
    s.loc[s["area"] < 0.1, "area"] = s["length"] * s["width"]
    for key in REQUIRED:
        if (s[key] <= 0).any():
            raise InputDataError(f"{fields[key]} must be positive on every section "
                                 f"(section {s['id'][s[key] <= 0].iloc[0]}).")
    return sections.reset_index(drop=True)


def read_od_nodes(layer, id_field="OD_ID"):
    """OD nodes as a GeoDataFrame with an integer ``id`` column."""
    column = _column(layer, id_field)
    if column is None:
        raise InputDataError(f"Field {id_field} not found in the OD-node layer.")
    return gpd.GeoDataFrame({"id": pd.to_numeric(layer[column]).astype(int).to_numpy()},
                            geometry=layer.geometry.centroid.values, crs=layer.crs)


def add_nodes(sections, od_nodes, tolerance=0.005):
    """Fill ``node_from`` / ``node_to`` in ``sections`` and return the node coordinates (n, 2).

    Points closer than ``tolerance`` are merged. Node ``i`` is OD node ``i``.
    """
    ends = [shapely.get_coordinates(od_nodes.geometry.values),
            shapely.get_coordinates(shapely.get_point(sections.geometry.values, 0)),
            shapely.get_coordinates(shapely.get_point(sections.geometry.values, -1))]
    xy = np.vstack(ends)
    pairs = cKDTree(xy).query_pairs(tolerance, output_type="ndarray")
    links = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(xy), len(xy)))
    labels = connected_components(links, directed=False)[1]
    _, first, inverse = np.unique(labels, return_index=True, return_inverse=True)
    rank = np.argsort(np.argsort(first))            # number the nodes in order of first appearance
    ids = rank[inverse]
    n_od, n = len(od_nodes), len(sections)
    if len(np.unique(ids[:n_od])) < n_od:
        raise InputDataError("Two OD nodes are closer than the node tolerance.")
    sections["node_from"], sections["node_to"] = ids[n_od:n_od + n], ids[n_od + n:]
    return xy[np.sort(first)]
