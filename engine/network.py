"""
The pedestrian network: a set of polyline sections with capacity attributes.

A :class:`Network` is built from any GeoDataFrame (shapefile, GeoPackage, legacy WKT csv...)
through :meth:`Network.from_geodataframe`. Attribute names are resolved with a
:class:`~q_dyna_flow.engine.settings.FieldMap` (case insensitive).

All section attributes are stored as numpy arrays indexed by the section *record id*
(0..n-1, the order of the input records once disabled sections have been removed).
"""
import logging

import numpy as np
import shapely

from ._numeric import is_empty, legacy_float, legacy_int
from .exceptions import InputDataError
from .settings import FieldMap

log = logging.getLogger(__name__)

MIN_POSITIVE_VALUE = 0.001      # attributes below this value are considered missing
MIN_AREA = 0.1                  # areas below this value are recomputed as length * width
MAX_SECTION_LENGTH = 1_000_000  # above, coordinates are certainly not projected


def _column(frame, name, required=False):
    """Actual column name matching ``name`` case-insensitively (``None`` if absent)."""
    if name:
        lowered = name.lower()
        for column in frame.columns:
            if column.lower() == lowered:
                return column
    if required:
        raise InputDataError(f"Field '{name}' not found in the network layer.")
    return None


def _values(frame, column, parser, default):
    if column is None:
        return [default] * len(frame)
    return [parser(value) for value in frame[column].tolist()]


def _texts(frame, column):
    if column is None:
        return [""] * len(frame)
    return ["" if is_empty(value) else str(value) for value in frame[column].tolist()]


def polyline_coordinates(geometry):
    """(x, y) vertices of a (multi)linestring; parts of a multilinestring are chained."""
    if geometry is None or geometry.is_empty:
        raise InputDataError("Empty geometry in the network layer.")
    if geometry.geom_type == "MultiLineString":
        parts = list(geometry.geoms)
        if len(parts) > 1:
            log.warning("Multi-part section found ('Add part' used while editing): parts are chained.")
        coords = [xy for part in parts for xy in part.coords]
    elif geometry.geom_type == "LineString":
        coords = list(geometry.coords)
    else:
        raise InputDataError(f"Network sections must be lines, not {geometry.geom_type}.")
    return np.array([(xy[0], xy[1]) for xy in coords], dtype=float)


def add_elevation(xy, z_start, z_end, legacy=True):
    """Return (k, 3) coordinates with an elevation profile following a constant slope.

    The legacy engine interpolated intermediate vertices as ``fraction * z_end`` (ignoring
    ``z_start``); the corrected version interpolates between ``z_start`` and ``z_end``.
    """
    xyz = np.zeros((len(xy), 3))
    xyz[:, :2] = xy
    steps = np.hypot(np.diff(xy[:, 0]), np.diff(xy[:, 1]))
    total = steps.sum()
    xyz[0, 2] = z_start
    xyz[-1, 2] = z_end
    if total > 0.1:
        fraction = np.cumsum(steps) / total
        xyz[1:, 2] = fraction * z_end if legacy else z_start + fraction * (z_end - z_start)
    elif len(xy) > 1:
        log.warning("Section with a length of %.3f m found.", total)
    return xyz


def polyline_length(xyz, three_d=True):
    """Length of a polyline from its (k, 3) coordinates."""
    delta = np.diff(xyz, axis=0)
    if not three_d:
        delta = delta[:, :2]
    return float(np.sqrt((delta ** 2).sum(axis=1)).sum())


class Network:
    """Sections of the network and their attributes (see module docstring)."""

    NUMERIC_ATTRIBUTES = ("width", "max_density", "flow_rate_1w", "flow_rate_2w", "free_speed", "area", "length",
                          "initial_population", "z_start", "z_end")

    def __init__(self, n):
        self.n = n
        self.record_id = np.arange(n)
        self.user_id = np.zeros(n, dtype=int)
        self.name = [""] * n
        self.section_type = np.zeros(n, dtype=int)
        self.one_way = np.zeros(n, dtype=bool)
        for attribute in self.NUMERIC_ATTRIBUTES:
            setattr(self, attribute, np.zeros(n))
        self.coords = [None] * n        # (k, 3) arrays
        self.wkt = [""] * n             # geometry as written in outputs (unquoted)
        self.node_from = np.full(n, -1, dtype=int)
        self.node_to = np.full(n, -1, dtype=int)
        # Static assignment results
        self.static_population = np.zeros(n)
        self.static_dir1 = np.zeros(n)
        self.static_dir2 = np.zeros(n)
        self.actual_speed = np.zeros(n)
        self.fields = FieldMap()
        self.crs = None                 # coordinate reference system of the source layer, if known

    def __len__(self):
        return self.n

    # ------------------------------------------------------------------ construction
    @classmethod
    def from_geodataframe(cls, frame, fields=None, compute_length=True, nodes_computed=False,
                          filter_status=True, check_values=True, legacy=True, wkt=None):
        """Build the network from a GeoDataFrame.

        :param fields: :class:`FieldMap` (default field names if ``None``).
        :param compute_length: compute lengths from geometries (else read the LENGTH field).
        :param nodes_computed: read NodeFrom/NodeTo fields (network after route choice).
        :param filter_status: drop the records with a non-empty STATUS field.
        :param check_values: raise if width, density, flow rates or speed are null.
        :param legacy: legacy elevation interpolation (see :func:`add_elevation`).
        :param wkt: optional list of WKT strings to keep in outputs instead of re-serialising.
        """
        fields = fields or FieldMap()
        frame = frame.reset_index(drop=True)
        wkt = list(wkt) if wkt is not None else None
        status = _column(frame, fields.link_status) if filter_status else None
        if status is not None:
            keep = [is_empty(value) for value in frame[status].tolist()]
            if wkt is not None:
                wkt = [text for text, kept in zip(wkt, keep) if kept]
            frame = frame[keep].reset_index(drop=True)

        required = {name: _column(frame, getattr(fields, name), required=True)
                    for name in ("section_id", "width", "max_density", "flow_rate_1w", "free_speed", "area",
                                 "section_type")}
        network = cls(len(frame))
        network.fields = fields
        network.crs = getattr(frame, "crs", None)
        network.user_id = np.array(_values(frame, required["section_id"], legacy_int, 0), dtype=int)
        network.name = _texts(frame, _column(frame, fields.section_name))
        one_way = _column(frame, fields.one_way)
        network.one_way = np.array([not is_empty(value) and str(value) != "" for value in
                                    (frame[one_way].tolist() if one_way else [None] * len(frame))], dtype=bool)
        network.section_type = np.array(_values(frame, required["section_type"], legacy_int, 0), dtype=int)
        for attribute in ("width", "max_density", "flow_rate_1w", "free_speed", "area"):
            setattr(network, attribute, np.array(_values(frame, required[attribute], legacy_float, 0.0)))
        flow_2w = _column(frame, fields.flow_rate_2w)
        network.flow_rate_2w = (np.array(_values(frame, flow_2w, legacy_float, 0.0)) if flow_2w
                                else network.flow_rate_1w.copy())
        network.initial_population = np.array(
            _values(frame, _column(frame, fields.initial_population), legacy_float, 0.0))
        network.z_start = np.array(_values(frame, _column(frame, fields.z_start), legacy_float, 0.0))
        network.z_end = np.array(_values(frame, _column(frame, fields.z_end), legacy_float, 0.0))
        if nodes_computed:
            network.node_from = np.array(_values(frame, _column(frame, fields.node_from, True), legacy_int, -1))
            network.node_to = np.array(_values(frame, _column(frame, fields.node_to, True), legacy_int, -1))

        invalid = network.section_type[(network.section_type < 1) | (network.section_type > 999)]
        if invalid.size:
            raise InputDataError(f"{invalid[0]} is not a valid value for the TYPE field (1 to 999 expected).")

        geometries = frame.geometry.values
        for index in range(network.n):
            xy = polyline_coordinates(geometries[index])
            network.coords[index] = add_elevation(xy, network.z_start[index], network.z_end[index], legacy)
            network.wkt[index] = (wkt[index] if wkt is not None
                                  else shapely.to_wkt(geometries[index], rounding_precision=-1))
        if compute_length:
            network.length = np.array([polyline_length(xyz) for xyz in network.coords])
        else:
            network.length = np.array(_values(frame, _column(frame, fields.length, True), legacy_float, 0.0))
        small_area = network.area < MIN_AREA
        network.area[small_area] = network.length[small_area] * network.width[small_area]

        if check_values:
            network._check_values()
        if network.n and network.length.max() > MAX_SECTION_LENGTH:
            raise InputDataError("Section longer than 1000 km: check that the network is in a projected CRS.")
        network.actual_speed = network.free_speed.copy()
        log.info("Network loaded: %d sections (length %.1f m to %.1f m).", network.n,
                 network.length.min() if network.n else 0, network.length.max() if network.n else 0)
        return network

    def _check_values(self):
        checks = (("width", self.fields.width, "the width of the section in metres"),
                  ("max_density", self.fields.max_density, "the maximum density in ppl/m2 (4 for example)"),
                  ("flow_rate_1w", self.fields.flow_rate_1w, "the uni-directional max flow rate in ppl/m/min (82 for example)"),
                  ("flow_rate_2w", self.fields.flow_rate_2w, "the bi-directional max flow rate in ppl/m/min (66 for example)"),
                  ("free_speed", self.fields.free_speed, "the free walking speed in m/s (1 for example)"))
        for attribute, field_name, meaning in checks:
            bad = np.flatnonzero(getattr(self, attribute) < MIN_POSITIVE_VALUE)
            if bad.size:
                raise InputDataError(f"{field_name} = 0 on section {bad[0]}: this field is {meaning}. "
                                     "Please fill positive values on all sections.")

    # ------------------------------------------------------------------ helpers
    @property
    def x_begin(self):
        return np.array([xyz[0, 0] for xyz in self.coords])

    @property
    def y_begin(self):
        return np.array([xyz[0, 1] for xyz in self.coords])

    @property
    def x_end(self):
        return np.array([xyz[-1, 0] for xyz in self.coords])

    @property
    def y_end(self):
        return np.array([xyz[-1, 1] for xyz in self.coords])

    def lengths_2d_3d(self, index):
        """Planar and real (3D) length of a section computed from its geometry."""
        xyz = self.coords[index]
        return polyline_length(xyz, False), polyline_length(xyz, True)

    def is_boundary(self, boundary_type):
        """Boolean mask of boundary sections."""
        return self.section_type == boundary_type

    def static_clearance_time(self):
        """Static clearance time: static assignment / (flow rate * width), 2-way rate if bi-directional."""
        two_way = (self.static_dir1 > 0.1) & (self.static_dir2 > 0.1) & (self.flow_rate_2w > 0)
        rate = np.where(two_way, self.flow_rate_2w, self.flow_rate_1w)
        with np.errstate(divide="ignore", invalid="ignore"):
            return self.static_population / (rate * self.width)

    def copy(self):
        """Deep copy of the network."""
        other = Network(self.n)
        for key, value in self.__dict__.items():
            if isinstance(value, np.ndarray):
                setattr(other, key, value.copy())
            elif isinstance(value, list):
                setattr(other, key, list(value))
            else:
                setattr(other, key, value)
        return other

    def summary(self):
        """Short human-readable description."""
        return (f"Network: {self.n} sections, total length {self.length.sum():.0f} m, "
                f"speeds {self.free_speed.min():.2f}-{self.free_speed.max():.2f} m/s")


__all__ = ["Network", "polyline_coordinates", "add_elevation", "polyline_length"]
