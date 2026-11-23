"""
Behavioural curves, linearly interpolated and constant beyond their range. Section types without a
curve keep a factor of 1.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

from . import config as cfg
from . import link_types
from . import units


class SpeedCurves:
    """Route choice: share of the free speed kept as a function of the static density.

    :param table: DataFrame indexed by density, one column per section type.
    """

    def __init__(self, table):
        self.table = table

    def __call__(self, density, section_type):
        factors = np.ones(len(density))
        for value in np.intersect1d(section_type, self.table.columns):
            mask = section_type == value
            factors[mask] = np.interp(density[mask], self.table.index.to_numpy(float),
                                      self.table[value].to_numpy(float))
        return factors


class FlowDensityCurves:
    """Dynamic assignment: factor on flow and speed as a function of (density, share of the direction).

    :param tables: ``{section type: DataFrame}`` indexed by density, columns = direction shares (0 to 1).
    """

    def __init__(self, tables):
        self.tables = tables
        self._interpolators = {t: RegularGridInterpolator((table.index.to_numpy(float),
                                                            table.columns.to_numpy(float)), table.to_numpy(float))
                               for t, table in tables.items()}

    def __call__(self, density, share, section_type):
        factors = np.ones(len(density))
        for value, interpolate in self._interpolators.items():
            mask = section_type == value
            (d0, d1), (s0, s1) = ((axis[0], axis[-1]) for axis in interpolate.grid)
            factors[mask] = interpolate(np.column_stack([np.clip(density[mask], d0, d1),
                                                         np.clip(share[mask], s0, s1)]))
        return factors

    def both_directions(self, density, share, section_type):
        """Factors of the two directions at once: ``share`` (n, 2) -> array (n, 2), the same values as calling the
        curves for each direction, with one interpolation per section type"""
        factors = np.ones(share.shape)
        for value, interpolate in self._interpolators.items():
            mask = section_type == value
            count = int(mask.sum())
            if not count:
                continue
            (d0, d1), (s0, s1) = ((axis[0], axis[-1]) for axis in interpolate.grid)
            points = np.column_stack([np.tile(np.clip(density[mask], d0, d1), 2),
                                      np.clip(share[mask].T.ravel(), s0, s1)])
            factors[mask] = interpolate(points).reshape(2, count).T
        return factors


# # Cars: curves of the road types (see docs/model.md, "Cars: density curves", for the sources) -----------------------
# #     densities in veh/km/lane, free speed in km/h, capacity in veh/h/lane (the units of a cars scenario)
CARS_SPEED_MODELS = ('bpr', 'triangular')           # static curves
CARS_FLOW_MODELS = ('triangular', 'greenshields')   # dynamic curves
CARS_STATIC_FLOOR = 0.1                             # lowest share of the free speed kept in the route choice
CARS_DENSITY_STEP = 2.5                             # veh/km/lane between the rows of the tables
CARS_SHARES = (0.0, 1.0)                            # columns of the dynamic tables: the same values (one way links)


def cars_densities(free_speed, capacity, vehicle_length=cfg.VEHICLE_LENGTH):
    """Rows of the tables of a road type: 0 to the jam density by ``CARS_DENSITY_STEP``, and the critical density"""
    jam, critical = cars_jam_density(vehicle_length), cars_critical_density(free_speed, capacity)
    return np.unique(np.round(np.r_[np.arange(0.0, jam, CARS_DENSITY_STEP), critical, jam], 4))


def cars_jam_density(vehicle_length=cfg.VEHICLE_LENGTH):
    """Jam density (veh/km/lane): one vehicle per ``vehicle_length`` (m, gap included) and lane"""
    return 1000.0 / vehicle_length


def cars_critical_density(free_speed, capacity):
    """Density (veh/km/lane) at capacity, in free flow: ``capacity / free speed``"""
    return capacity / free_speed


def cars_wave_speed(free_speed, capacity, vehicle_length=cfg.VEHICLE_LENGTH):
    """Speed (km/h) of the backward waves of the congested branch of the triangular diagram, which goes from the
    capacity at the critical density to zero at the jam density: ``capacity / (jam density - critical density)``"""
    jam, critical = cars_jam_density(vehicle_length), cars_critical_density(free_speed, capacity)
    if critical >= jam:
        raise ValueError('The capacity cannot be above the free speed x the jam density.')
    return capacity / (jam - critical)


def cars_flow_density(free_speed, capacity, vehicle_length=cfg.VEHICLE_LENGTH, model='triangular', densities=None):
    """
    Flow / density curve of a road type of cars (dynamic assignment): the factor ``speed / free speed`` as a function
    of the density, the same for the two (columns ``CARS_SHARES``) shares of the direction (the engine needs two; the
    links are one way: no opposite flow, see `cars_flow_density_table` for the table of a file)
    * ``triangular`` (Newell 1993, Daganzo 1994): free flow up to the critical density, then the flow falls linearly
      to zero at the jam density: ``min(1, w (jam - k) / (free speed k))``, ``w`` = ``cars_wave_speed``;
    * ``greenshields`` (1935): ``1 - k / jam`` (the speed falls linearly with the density).
    :param densities: rows (veh/km/lane), default ``cars_densities``
    :return: DataFrame indexed by the density (veh/km/lane)
    """
    k = cars_densities(free_speed, capacity, vehicle_length) if densities is None else np.asarray(densities, float)
    jam = cars_jam_density(vehicle_length)
    if model == 'triangular':
        wave = cars_wave_speed(free_speed, capacity, vehicle_length)
        with np.errstate(divide='ignore', invalid='ignore'):
            factor = np.where(k > 0, np.minimum(1.0, wave * (jam - k) / (free_speed * k)), 1.0)
    elif model == 'greenshields':
        factor = np.clip(1.0 - k / jam, 0.0, 1.0)
    else:
        raise ValueError(f'Unknown flow / density model: {model} (models: {", ".join(CARS_FLOW_MODELS)}).')
    return pd.DataFrame(np.tile(np.round(factor, 4)[:, None], (1, len(CARS_SHARES))), index=k,
                        columns=list(CARS_SHARES))


def cars_speed_curve(free_speed, capacity, vehicle_length=cfg.VEHICLE_LENGTH, model='bpr', densities=None):
    """
    Speed / density curve of a road type of cars (route choice): share of the free speed kept as a function of the static
    density (veh/km/lane: the vehicles assigned to the section per km and lane, as if they were all in it at once)
    * ``bpr`` (Bureau of Public Roads 1964): ``1 / (1 + 0.15 (k / critical density)^4)``, the travel time function
      with the flow of free flow, ``k x free speed``, over the capacity;
    * ``triangular``: the factor of the dynamic curve (``cars_flow_density``).
    Never below ``CARS_STATIC_FLOOR`` (the route choice needs a positive speed).
    :return: Series indexed by the density
    """
    k = cars_densities(free_speed, capacity, vehicle_length) if densities is None else np.asarray(densities, float)
    if model == 'bpr':
        factor = 1.0 / (1.0 + 0.15 * (k / cars_critical_density(free_speed, capacity)) ** 4)
    elif model == 'triangular':
        factor = np.interp(k, *(lambda t: (t.index.to_numpy(float), t[CARS_SHARES[-1]].to_numpy(float)))(
            cars_flow_density(free_speed, capacity, vehicle_length)))
    else:
        raise ValueError(f'Unknown speed / density model: {model} (models: {", ".join(CARS_SPEED_MODELS)}).')
    return pd.Series(np.round(np.maximum(factor, CARS_STATIC_FLOOR), 4), index=k)


def cars_type_values(only=None):
    """{road type: (free speed km/h, capacity veh/h/lane)} of the default values of the cars link types (the
    connectors, type 0, have no curve)"""
    values = link_types.default_values(cfg.k_cars)
    return {t: (v[cfg.f_speed], v[cfg.f_throughput]) for t, v in values.items()
            if t != cfg.CONNECTOR_TYPE and (only is None or t in only)}


def cars_flow_density_table(model='triangular', vehicle_length=cfg.VEHICLE_LENGTH):
    """Flow / density table of the default road types of cars: one column per road type (no opposite flow between
    cars), all on the same rows"""
    values = cars_type_values()
    rows = np.unique(np.concatenate([cars_densities(speed, capacity, vehicle_length) for speed, capacity in
                                     values.values()]))
    return pd.DataFrame({t: cars_flow_density(speed, capacity, vehicle_length, model, rows)[CARS_SHARES[-1]].to_numpy()
                         for t, (speed, capacity) in values.items()}, index=rows)


def cars_columns_to_tables(table):
    """{road type: table of the engine} of a cars table (one column per road type): the factor in both columns
    ``CARS_SHARES`` (the engine reads the share of the direction, which is always 1 on one way links)"""
    return {int(t): pd.DataFrame({share: table[t] for share in CARS_SHARES}).dropna() for t in table.columns}


def cars_tables_to_columns(tables):
    """Cars table (one column per road type, on the rows of all the curves) of the tables of the engine"""
    rows = np.unique(np.concatenate([t.index.to_numpy(float) for t in tables.values()])) if tables else np.zeros(0)
    return pd.DataFrame({t: np.interp(rows, table.index.to_numpy(float), table[table.columns.max()].to_numpy(float))
                         for t, table in sorted(tables.items())}, index=rows)


def cars_flow_density_tables(model='triangular', vehicle_length=cfg.VEHICLE_LENGTH):
    """{road type: table of the engine} of the default road types of cars"""
    return cars_columns_to_tables(cars_flow_density_table(model, vehicle_length))


def cars_speed_table(model='bpr', vehicle_length=cfg.VEHICLE_LENGTH):
    """Speed / density table of the default road types of cars: one column per road type, all on the same rows"""
    values = cars_type_values()
    rows = np.unique(np.concatenate([cars_densities(speed, capacity, vehicle_length) for speed, capacity in
                                     values.values()]))
    return pd.DataFrame({t: cars_speed_curve(speed, capacity, vehicle_length, model, rows).to_numpy()
                         for t, (speed, capacity) in values.items()}, index=rows)


def cars_curve_files(vehicle_length=cfg.VEHICLE_LENGTH):
    """{path in templates/curves/cars: table} of the curves of cars: ``static/`` and ``dynamic/``, each with the file
    to copy in a scenario folder (``cfg.SPEED_CURVES_FILE``, ``cfg.FLOW_DENSITY_CARS_FILE``: one column per road type,
    the default model) and the file of the other model (``_triangular`` and ``_greenshields``)"""
    return {f'static/{cfg.SPEED_CURVES_FILE}': cars_speed_table('bpr', vehicle_length),
            f'static/{cfg.SPEED_CURVES_FILE.replace(".csv", "_triangular.csv")}':
                cars_speed_table('triangular', vehicle_length),
            f'dynamic/{cfg.FLOW_DENSITY_CARS_FILE}': cars_flow_density_table('triangular', vehicle_length),
            f'dynamic/{cfg.FLOW_DENSITY_CARS_FILE.replace(".csv", "_greenshields.csv")}':
                cars_flow_density_table('greenshields', vehicle_length)}


def write_cars_curve_files(folder, vehicle_length=cfg.VEHICLE_LENGTH):
    """The files of `cars_curve_files` written in `folder` (templates/curves/cars)"""
    for name, table in cars_curve_files(vehicle_length).items():
        path = Path(folder) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(path, index_label='', lineterminator='\r\n')


# # Templates of the curves (templates/curves/<scenario type>/static|dynamic) -------------------------------------------
TEMPLATES_DIR = Path(__file__).resolve().parents[1] / 'templates' / 'curves'


def template_folder(scenario_type, kind):
    """Folder of the template curves of a scenario type (abstracts: as pedestrians); kind: 'static' or 'dynamic': the
    project's, the user's (see link_types.py: curves of the types added), else those of the plugin"""
    base = units.base_type(scenario_type)
    for root in link_types.curve_roots():
        if (root / base / kind).is_dir():
            return root / base / kind
    return TEMPLATES_DIR / base / kind


def read_grid(path, index_type=float, column_type=float):
    """Table of a curve file: first column = rows (density), first row = columns (section types or shares)"""
    table = pd.read_csv(path, sep=None, engine='python', index_col=0)
    table.index = table.index.astype(float).astype(index_type)
    table.columns = table.columns.astype(float).astype(column_type)
    return table.sort_index()


def default_speed_table(scenario_type):
    """Static curves of the template of the scenario type (None if there is none)"""
    path = template_folder(scenario_type, 'static') / cfg.SPEED_CURVES_FILE
    return read_grid(path, float, int) if path.is_file() else None


def default_flow_density_columns(scenario_type):
    """Cars: the table (one column per road type) of the dynamic template (None for the other types)"""
    path = template_folder(scenario_type, 'dynamic') / cfg.FLOW_DENSITY_CARS_FILE
    return read_grid(path, float, int) if units.base_type(scenario_type) == cfg.k_cars and path.is_file() else None


def default_flow_density_tables(scenario_type):
    """{section type: table of the engine} of the dynamic template of the scenario type"""
    columns = default_flow_density_columns(scenario_type)
    if columns is not None:
        return cars_columns_to_tables(columns)
    folder = template_folder(scenario_type, 'dynamic')
    return {int(p.stem.rsplit('_', 1)[1]): read_grid(p) for p in sorted(folder.glob(cfg.FLOW_DENSITY_FILE.format('*')))
            if p.stem.rsplit('_', 1)[1].isdigit()}


# # Opposite flows: a dynamic table has one column per share of the people walking in the direction (0 to 1); shown as
# # the share of the people walking the other way (0 %: one direction only, 50 %: as many people each way)
def to_opposite_flows(table):
    """Dynamic table with its columns as the % of opposite flow (100 x (1 - share)), in increasing order"""
    shown = table.copy()
    shown.columns = np.round(100.0 * (1.0 - shown.columns.to_numpy(float)), 4)
    return shown.sort_index(axis=1)


def from_opposite_flows(table):
    """Table of `to_opposite_flows` back to the shares of the direction (increasing order)"""
    shares = table.copy()
    shares.columns = np.round(1.0 - shares.columns.to_numpy(float) / 100.0, 6)
    return shares.sort_index(axis=1)
