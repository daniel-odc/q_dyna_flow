"""
Reading of SENSE scenario folders (``<folder>/inputs/ARG_SP.arg`` and ``ARG_MESO.arg``).

File paths stored in the ARG files often point to old locations: files are also searched by name in
the scenario folder and in ``search_dirs``. A layer is read from its shapefile when there is one
(SENSE exported the shapefiles to csv before each run).
"""
import logging
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd

from .network import read_od_nodes, read_sections
from .scenario import Scenario
from .settings import FRUIN_LOS, InputDataError, Settings

log = logging.getLogger(__name__)

# ARG key -> standard section column (see network.FIELDS)
ARG_FIELDS = {"sect_id": "id", "sect_name": "name", "link_status": "status", "min_width": "width",
              "max_density": "max_density", "max_flowRate_1w": "fr_1w", "max_flowRate_2w": "fr_2w",
              "freeSpeed": "speed", "area": "area", "typeSection": "type", "initialPop": "pop_init",
              "oneWay": "one_way", "coord_z_start": "z_start", "coord_z_end": "z_end"}


def read_arg(path):
    """``{key: value}`` of an ARG file (first occurrence of a key wins)."""
    table = pd.read_csv(path, sep=";", dtype=str, keep_default_na=False, encoding="latin-1", usecols=[0, 1])
    return dict(zip(table.iloc[::-1, 0], table.iloc[::-1, 1]))


def read_table(path, **options):
    """Semicolon csv without the empty column created by trailing separators."""
    table = pd.read_csv(path, sep=";", encoding="latin-1", **options)
    return table.loc[:, ~table.columns.astype(str).str.startswith("Unnamed")]


def read_grid(path, index_type=float, column_type=float):
    """Numeric table whose first row and first column are labels (matrices, profiles, curves)."""
    raw = pd.read_csv(path, sep=";", header=None, dtype=str, encoding="latin-1").dropna(how="all", axis=1)
    grid = raw.iloc[1:, 1:].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    grid.index = raw.iloc[1:, 0].astype(float).astype(index_type)
    grid.columns = raw.iloc[0, 1:].astype(float).astype(column_type)
    return grid


def read_layer(path):
    """GIS layer, or legacy csv with a WKT first column."""
    if path.with_suffix(".shp").is_file():
        return gpd.read_file(path.with_suffix(".shp"))
    if path.suffix.lower() != ".csv":
        return gpd.read_file(path)
    table = read_table(path, dtype=str)
    return gpd.GeoDataFrame(table.iloc[:, 1:], geometry=gpd.GeoSeries.from_wkt(table.iloc[:, 0]))


def read_flow_density(path):
    """``{type: DataFrame}``: blocks ``TYPE;<type>`` / ``label;shares...`` / ``density;factors...``."""
    rows = pd.read_csv(path, sep=";", header=None, dtype=str, encoding="latin-1").fillna("")
    starts = np.flatnonzero(rows[0].str.upper() == "TYPE").tolist() + [len(rows)]
    tables = {}
    for start, end in zip(starts, starts[1:]):
        block = rows.iloc[start + 1:end].apply(pd.to_numeric, errors="coerce")
        shares = block.iloc[0, 1:].dropna()
        table = block.iloc[1:].dropna(subset=[0]).set_index(0)[shares.index]
        table.columns, table.index.name = shares.to_numpy(), None
        tables[int(rows.iloc[start, 1])] = table
    return tables


def read_sense_scenario(folder, search_dirs=()):
    """:class:`~q_dyna_flow.engine.scenario.Scenario` of a SENSE scenario folder."""
    folder = Path(folder)
    arg = {**read_arg(folder / "inputs" / "ARG_MESO.arg"), **read_arg(folder / "inputs" / "ARG_SP.arg")}
    candidates = [p for d in (folder, *search_dirs) for p in Path(d).rglob("*") if p.is_file()]

    def find(key):
        value = arg.get(key, "")
        if not value or value == "#N/A":
            return None
        name = Path(value.replace("\\", "/")).name.lower()
        path = Path(value) if Path(value).is_file() else next((p for p in candidates if p.name.lower() == name),
                                                              None)
        if path is None:
            stem = Path(name).stem
            path = next((p for p in candidates if p.stem.lower() == stem and p.suffix.lower() == ".shp"), None)
        if path is None:
            log.warning("File %s (%s) not found.", value, key)
        return path

    fields = {column: arg[key] for key, column in ARG_FIELDS.items() if arg.get(key)}
    network, od_nodes, matrix = find("network_file"), find("ODnodes_file"), find("OD_matrix_file")
    if network is None or od_nodes is None or matrix is None:
        raise InputDataError(f"Network, OD nodes or OD matrix of {folder} not found.")
    matrix = read_grid(matrix, int, int)
    profile_ids = find("OD_profileID_file")
    if profile_ids is not None:
        profile_ids = read_grid(profile_ids, int, int).astype(int)
        if profile_ids.shape != matrix.shape:
            log.warning("OD profiles and OD matrix have different sizes: every OD pair uses profile 0.")
            profile_ids = None
    profiles = read_grid(find("demand_profile")).reset_index(drop=True)     # profiles are numbered from 0

    curves = find("speedDensityCurves_file")
    if curves is not None:
        curves = read_grid(curves, float, int)
    flow_density = find("flowDensityCurves_file")
    manual = find("manual_paths_file")
    if manual is not None:
        manual = read_table(manual, dtype=str, keep_default_na=False)
        manual = pd.DataFrame({"origin": manual.iloc[:, 0].astype(int), "destination": manual.iloc[:, 1].astype(int),
                               "share": manual.iloc[:, 2].astype(float), "profile": manual.iloc[:, 3].astype(int),
                               "via": [[tuple(map(float, xy.split())) for xy in text.split("_") if xy]
                                       for text in manual.iloc[:, 5]]})
    stop_and_go = find("stopAndGo_file")
    if stop_and_go is not None:
        stop_and_go = read_table(stop_and_go)
        stop_and_go.columns = ["name", "start", "end", "stop", "go"]
        stop_and_go[["start", "end", "stop", "go"]] *= 60
        stop_and_go.loc[stop_and_go["end"] <= 0, "end"] = np.inf

    number = lambda key, default: float(arg[key]) if arg.get(key, "") not in ("", "#N/A") else default
    settings = Settings(
        split_coefficients=tuple(float(v) for v in arg.get("pathsSplit_coeff", "1").split(",") if v),
        simulation_time=number("simulation_time", 3600), time_step=number("timeStep", 1),
        density_dependent=arg.get("assignmentMethod", "").lower() != "constant speed" and flow_density is not None,
        smooth_profiles=arg.get("smoothProfile") == "yes", offset_walk_time=arg.get("offsetWalkTime") == "yes",
        los_steps=tuple(float(v) for v in arg["LoS_densitySteps"].split(",")) if arg.get("LoS_densitySteps")
        else FRUIN_LOS)
    return Scenario(read_sections(read_layer(network), fields), read_od_nodes(read_layer(od_nodes),
                                                                               arg.get("od_id", "OD_ID")),
                    matrix, profiles, profile_ids, curves,
                    read_flow_density(flow_density) if flow_density is not None else None,
                    manual, stop_and_go, settings)
