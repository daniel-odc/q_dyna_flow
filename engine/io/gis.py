"""
GIS input / output with geopandas.

* :func:`read_gis_layer` reads any vector layer (shapefile, GeoPackage, GeoJSON...) and
  upgrades the field names of networks made with the first SENSE version.
* :func:`write_geopackage` writes the results as GeoPackage layers, ready to be styled in QGIS.
"""
import logging
import warnings

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

log = logging.getLogger(__name__)

# Fields of the first SENSE version and their current names
V1_FIELDS = {"FR_LIMIT": "FR_LIM_1W", "FLOW_RATE": "FR_LIM_1W", "MAX_DENS": "DENS_LIMIT", "SURFACE": "AREA"}


def upgrade_v1_fields(frame):
    """Rename SENSE v1 fields and drop an empty FR_LIM_2W field (it then defaults to FR_LIM_1W)."""
    upper = {c.upper(): c for c in frame.columns}
    renames = {}
    for old, new in V1_FIELDS.items():
        if old in upper and new not in upper and new not in renames.values():
            renames[upper[old]] = new
    if renames:
        log.warning("SENSE v1 fields renamed: %s", ", ".join(f"{k} -> {v}" for k, v in renames.items()))
        frame = frame.rename(columns=renames)
    for column in list(frame.columns):
        if column.upper() == "FR_LIM_2W":
            values = pd.to_numeric(frame[column], errors="coerce").fillna(0)
            if (values == 0).all():
                log.warning("FR_LIM_2W is empty: the uni-directional flow rate FR_LIM_1W is used instead.")
                frame = frame.drop(columns=column)
    return frame


def read_gis_layer(path, layer=None):
    """Read a vector layer, dropping records without geometry."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        frame = gpd.read_file(path, layer=layer)
    missing = frame.geometry.isna() | frame.geometry.is_empty
    if missing.any():
        log.warning("%d records without geometry ignored in %s.", int(missing.sum()), path)
        frame = frame[~missing].reset_index(drop=True)
    return upgrade_v1_fields(frame)


def _lines(wkt_list):
    return list(shapely.from_wkt(wkt_list))


def network_frame(network, crs=None):
    """GeoDataFrame of the sections with the route choice results."""
    frame = gpd.GeoDataFrame({
        "record_id": network.record_id, "user_id": network.user_id, "name": network.name,
        "type": network.section_type, "length": network.length, "width": network.width, "area": network.area,
        "max_density": network.max_density, "fr_lim_1w": network.flow_rate_1w, "fr_lim_2w": network.flow_rate_2w,
        "free_speed": network.free_speed, "pop_init": network.initial_population,
        "one_way": network.one_way, "node_from": network.node_from, "node_to": network.node_to,
        "static_assignment": network.static_population, "static_d1": network.static_dir1,
        "static_d2": network.static_dir2, "static_clearance": network.static_clearance_time(),
    }, geometry=_lines(network.wkt), crs=crs)
    return frame


def routes_frame(paths, network, crs=None):
    """GeoDataFrame with one line per path."""
    geometries = []
    for path in paths:
        coords = []
        for k, section in enumerate(path.sections):
            xy = network.coords[section][:, :2]
            coords.extend(xy if path.nodes[k] == network.node_from[section] else xy[::-1])
        geometries.append(shapely.LineString(coords) if len(coords) > 1 else None)
    return gpd.GeoDataFrame({
        "path_index": np.arange(len(paths)),
        "origin": [p.origin_id for p in paths], "destination": [p.destination_id for p in paths],
        "demand": [p.demand for p in paths], "share": [p.share for p in paths],
        "volume": [p.volume for p in paths], "profile_id": [p.profile_id for p in paths],
        "length": [p.length for p in paths], "travel_time": [p.travel_time for p in paths],
    }, geometry=geometries, crs=crs)


def cells_frame(cells, analysis, crs=None):
    """GeoDataFrame of the cells with the peak-time indicators."""
    data = {"cell": np.arange(cells.n), "section": cells.section, "name": cells.name, "type": cells.section_type,
            "length": cells.length, "width": cells.width, "area": cells.surface,
            "static_assignment": analysis.static_assignment, "clearance_time": analysis.clearance_time,
            "max_population": analysis.max_population, "time_max_population": analysis.time_max_population,
            "max_density": analysis.max_density, "max_flow_rate": analysis.max_flow_rate,
            "max_flow_rate_d1": analysis.max_flow_rate_d1, "max_flow_rate_d2": analysis.max_flow_rate_d2,
            "peak_population": analysis.peak_population, "peak_density": analysis.peak_density,
            "peak_queue": analysis.peak_queue, "max_queue": analysis.max_queue,
            "time_in_queue": analysis.time_in_queue}
    for label, values in analysis.time_at_los.items():
        data[f"time_los_{label.lower()}"] = values
    return gpd.GeoDataFrame(data, geometry=_lines(cells.wkt), crs=crs)


def dynamic_frame(result, min_population=0.009):
    """Long table (time, cell) of the dynamic results, without geometry (join on ``cell``)."""
    n_steps, n_cells = result.population.shape
    step = np.repeat(np.arange(n_steps), n_cells)
    cell = np.tile(np.arange(n_cells), n_steps)
    frame = pd.DataFrame({
        "time": step * result.time_step, "cell": cell,
        "population": result.population.ravel(), "population_d1": result.population_d1.ravel(),
        "population_d2": result.population_d2.ravel(), "density": result.density.ravel(),
        "flow_out": result.flow_out.ravel(), "flow_rate": result.flow_rate().ravel(),
        "queue": result.queue.ravel(), "speed_d1": result.speed_d1.ravel(), "speed_d2": result.speed_d2.ravel(),
    })
    keep = (frame["population"] > min_population) | (frame["flow_out"] > min_population)
    return frame[keep].reset_index(drop=True)


def write_geopackage(path, layers):
    """Write ``{layer name: (Geo)DataFrame}`` into a GeoPackage (tables without geometry allowed)."""
    for name, frame in layers.items():
        if isinstance(frame, gpd.GeoDataFrame):
            frame.to_file(path, layer=name, driver="GPKG")
        else:
            gpd.GeoDataFrame(frame, geometry=[None] * len(frame)).to_file(path, layer=name, driver="GPKG")
    log.info("Results written to %s", path)
