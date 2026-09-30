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

from . import config as cfg
from .curves import FlowDensityCurves, SpeedCurves
from .demand import Demand
from .errors import InputDataError
from .network import Network
from .scenario import Scenario

log = logging.getLogger(__name__)

# # ARG keys of the section fields
ARG_FIELDS = {'sect_id': cfg.f_id, 'sect_name': cfg.f_name, 'link_status': cfg.f_status, 'min_width': cfg.f_width,
              'max_density': cfg.f_max_density, 'max_flowRate_1w': cfg.f_fr_1w, 'max_flowRate_2w': cfg.f_fr_2w,
              'freeSpeed': cfg.f_speed, 'area': cfg.f_area, 'typeSection': cfg.f_type, 'initialPop': cfg.f_pop_init,
              'oneWay': cfg.f_one_way, 'coord_z_start': cfg.f_z_start, 'coord_z_end': cfg.f_z_end}
ENCODING = 'latin-1'


def read_arg(path):
    """``{key: value}`` of an ARG file (first occurrence of a key wins)."""
    table = pd.read_csv(path, sep=';', dtype=str, keep_default_na=False, encoding=ENCODING, usecols=[0, 1])
    return dict(zip(table.iloc[::-1, 0], table.iloc[::-1, 1]))


def read_table(path, **options):
    """Semicolon csv without the empty column created by trailing separators."""
    table = pd.read_csv(path, sep=';', encoding=ENCODING, **options)
    return table.loc[:, ~table.columns.astype(str).str.startswith('Unnamed')]


def read_grid(path, index_type=float, column_type=float):
    """Numeric table whose first row and first column are labels (matrices, profiles, curves)."""
    raw = pd.read_csv(path, sep=';', header=None, dtype=str, encoding=ENCODING).dropna(how='all', axis=1)
    grid = raw.iloc[1:, 1:].apply(pd.to_numeric, errors='coerce').fillna(0.0)
    grid.index = raw.iloc[1:, 0].astype(float).astype(index_type)
    grid.columns = raw.iloc[0, 1:].astype(float).astype(column_type)
    return grid


def read_layer(path):
    """GIS layer, or legacy csv with a WKT first column."""
    if path.with_suffix('.shp').is_file():
        return gpd.read_file(path.with_suffix('.shp'))
    if path.suffix.lower() != '.csv':
        return gpd.read_file(path)
    table = read_table(path, dtype=str)
    return gpd.GeoDataFrame(table.iloc[:, 1:], geometry=gpd.GeoSeries.from_wkt(table.iloc[:, 0]))


def read_flow_density(path):
    """Blocks ``TYPE;<type>`` / ``label;shares...`` / ``density;factors...``."""
    rows = pd.read_csv(path, sep=';', header=None, dtype=str, encoding=ENCODING).fillna('')
    starts = np.flatnonzero(rows[0].str.upper() == 'TYPE').tolist() + [len(rows)]
    tables = {}
    for start, end in zip(starts, starts[1:]):
        block = rows.iloc[start + 1:end].apply(pd.to_numeric, errors='coerce')
        shares = block.iloc[0, 1:].dropna()
        table = block.iloc[1:].dropna(subset=[0]).set_index(0)[shares.index]
        table.columns, table.index.name = shares.to_numpy(), None
        tables[int(rows.iloc[start, 1])] = table
    return FlowDensityCurves(tables)


def read_manual_paths(path):
    """``from;to;perc path;profileID;nodes;coordinates`` (coordinates ``x y_x y``)."""
    table = read_table(path, dtype=str, keep_default_na=False)
    return pd.DataFrame({cfg.f_origin: table.iloc[:, 0].astype(int), cfg.f_destination: table.iloc[:, 1].astype(int),
                         cfg.f_share: table.iloc[:, 2].astype(float), cfg.f_profile: table.iloc[:, 3].astype(int),
                         cfg.f_via: [[tuple(map(float, xy.split())) for xy in text.split('_') if xy]
                                     for text in table.iloc[:, 5]]})


def read_stop_and_go(path):
    """``name;start;end;stop;go`` in minutes (end 0 = until the end)."""
    table = read_table(path)
    table.columns = [cfg.f_name, cfg.f_start, cfg.f_end, cfg.f_stop, cfg.f_go]
    table[[cfg.f_start, cfg.f_end, cfg.f_stop, cfg.f_go]] *= 60
    table.loc[table[cfg.f_end] <= 0, cfg.f_end] = np.inf
    return table


def read_sense_scenario(folder, search_dirs=()):
    """:class:`~q_dyna_flow.engine.scenario.Scenario` of a SENSE scenario folder."""
    folder = Path(folder)
    arg = {**read_arg(folder / 'inputs' / 'ARG_MESO.arg'), **read_arg(folder / 'inputs' / 'ARG_SP.arg')}
    candidates = [p for d in (folder, *search_dirs) for p in Path(d).rglob('*') if p.is_file()]

    def find(key):
        value = arg.get(key, '')
        if not value or value == '#N/A':
            return None
        name = Path(value.replace('\\', '/')).name.lower()
        path = Path(value) if Path(value).is_file() else next((p for p in candidates if p.name.lower() == name), None)
        if path is None:
            path = next((p for p in candidates if p.stem.lower() == Path(name).stem and p.suffix.lower() == '.shp'),
                        None)
        if path is None:
            log.warning('File %s (%s) not found.', value, key)
        return path

    files = {key: find(key) for key in ('network_file', 'ODnodes_file', 'OD_matrix_file', 'demand_profile')}
    if None in files.values():
        raise InputDataError(f'Network, OD nodes, OD matrix or profiles of {folder} not found.')
    od_nodes = Demand.od_nodes_from_layer(read_layer(files['ODnodes_file']), arg.get('od_id', cfg.OD_ID_FIELD))
    fields = {column: arg[key] for key, column in ARG_FIELDS.items() if arg.get(key)}
    number = lambda key, default: float(arg[key]) if arg.get(key, '') not in ('', '#N/A') else default
    matrix = read_grid(files['OD_matrix_file'], int, int)
    profile_ids = find('OD_profileID_file')
    if profile_ids is not None:
        profile_ids = read_grid(profile_ids, int, int).astype(int)
        if profile_ids.shape != matrix.shape:
            log.warning('OD profiles and OD matrix have different sizes: every OD pair uses profile 0.')
            profile_ids = None
    settings = cfg.Settings(
        split_coefficients=tuple(float(v) for v in arg.get('pathsSplit_coeff', '1').split(',') if v),
        simulation_time=number('simulation_time', 3600), time_step=number('timeStep', 1),
        density_dependent=arg.get('assignmentMethod', '').lower() != 'constant speed',
        smooth_profiles=arg.get('smoothProfile') == 'yes', offset_walk_time=arg.get('offsetWalkTime') == 'yes',
        los_steps=tuple(float(v) for v in arg['LoS_densitySteps'].split(',')) if arg.get('LoS_densitySteps')
        else cfg.FRUIN_LOS)
    optional = {key: find(key) for key in ('speedDensityCurves_file', 'flowDensityCurves_file', 'manual_paths_file',
                                           'stopAndGo_file')}
    read_if = lambda key, reader: reader(optional[key]) if optional[key] is not None else None
    return Scenario(
        name=folder.name,
        network=Network.from_layer(read_layer(files['network_file']), od_nodes, fields),
        demand=Demand(od_nodes, matrix, read_grid(files['demand_profile']).reset_index(drop=True), profile_ids),
        speed_curves=read_if('speedDensityCurves_file', lambda p: SpeedCurves(read_grid(p, float, int))),
        flow_density=read_if('flowDensityCurves_file', read_flow_density),
        manual_paths=read_if('manual_paths_file', read_manual_paths),
        stop_and_go=read_if('stopAndGo_file', read_stop_and_go),
        settings=settings)
