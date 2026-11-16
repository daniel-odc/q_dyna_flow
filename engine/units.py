"""
Units of the scenario types: the only module of the engine depending on the type.

The other modules compute in internal units: lengths in m, times in s, speeds in m/s, and a cross-section
*size* per section (``cfg.f_size``): its width (m) for pedestrians, its number of lanes for cars. Densities are
then units per m per size unit (ppl/sqm, veh/m/lane) and flow rates units per s per size unit, so that the same
cell transmission model moves people or vehicles.

* :func:`sections_to_internal`: section fields of a layer (``cfg.SECTION_FIELDS`` of the type, in ``cfg.UNITS``)
  -> engine columns, in internal units;
* :func:`to_type`: engine results -> fields and units of the type (result files);
* :func:`to_internal` / :func:`from_internal`: values of a field or quantity (curves, levels of service).

Units are given by ``cfg.UNITS``, converted with ``cfg.UNIT_FACTORS`` and translated when shown if listed in
``cfg.TRANSLATED_UNITS``. Abstract scenarios use the fields and units of pedestrians for now.
"""
import numpy as np

from . import config as cfg
from .translation import tr

# # Columns measured as a quantity of cfg.UNITS (other columns: their own entry in cfg.UNITS, or no unit)
QUANTITIES = {
    **dict.fromkeys((cfg.f_density_max, cfg.f_density_peak), cfg.f_density),
    **dict.fromkeys((cfg.f_flow_rate_d1, cfg.f_flow_rate_d2, cfg.f_flow_rate_max, cfg.f_flow_rate_max_d1,
                     cfg.f_flow_rate_max_d2), cfg.f_flow_rate),
    **dict.fromkeys((cfg.f_speed_d1, cfg.f_speed_d2), cfg.f_speed),
    **dict.fromkeys((cfg.f_pop_d1, cfg.f_pop_d2, cfg.f_pop_max, cfg.f_pop_peak, cfg.f_queue, cfg.f_queue_max,
                     cfg.f_static, cfg.f_static_d1, cfg.f_static_d2), cfg.f_pop),
    **dict.fromkeys((cfg.f_clearance_time, cfg.f_static_clearance_time, cfg.f_pop_max_time, cfg.f_density_max_time, cfg.f_queue_time,
                     cfg.f_travel_time), cfg.f_time),
}
# # Engine columns renamed in the result files, and engine columns without meaning for the type
TYPE_COLUMNS = {cfg.k_ped: {cfg.f_size: cfg.f_width},
                cfg.k_cars: {cfg.f_size: cfg.f_nb_lanes, cfg.f_fr_1w: cfg.f_throughput}}
NOT_WRITTEN = {cfg.k_ped: (), cfg.k_cars: (cfg.f_fr_2w, cfg.f_area, cfg.f_surface, cfg.f_one_way)}


def base_type(scenario_type):
    """Type giving the fields and units (abstracts: pedestrians)"""
    return scenario_type if scenario_type in cfg.SECTION_FIELDS else cfg.k_ped


def unit(field, scenario_type):
    """Unit of a field or quantity for a scenario type ('' if none)"""
    value = cfg.UNITS.get(field, cfg.UNITS.get(QUANTITIES.get(field), ''))
    return value.get(base_type(scenario_type), '') if isinstance(value, dict) else value


def to_internal(values, field, scenario_type):
    """Values of a field (in its unit for the type) in internal units"""
    return np.asarray(values, dtype=float) * cfg.UNIT_FACTORS.get(unit(field, scenario_type), 1.0)


def from_internal(values, field, scenario_type):
    """Values in internal units -> unit of the field for the type"""
    return np.asarray(values, dtype=float) / cfg.UNIT_FACTORS.get(unit(field, scenario_type), 1.0)


def unit_text(field, scenario_type):
    """Unit of a field or quantity shown to the user (translated)"""
    field_unit = unit(field, scenario_type)
    return tr(field_unit) if field_unit in cfg.TRANSLATED_UNITS else field_unit


def label(text, field, scenario_type):
    """Text followed by the unit of the field, if any: 'Free speed (km/h)'"""
    field_unit = unit_text(field, scenario_type)
    return f'{text} ({field_unit})' if field_unit else text


def sections_to_internal(sections, scenario_type, vehicle_length=cfg.VEHICLE_LENGTH):
    """Sections read with the fields of the type (numeric, in their units) -> engine columns in internal units:
    ``cfg.f_size``, ``f_max_density``, ``f_fr_1w``, ``f_fr_2w``, ``f_speed``, ``f_area``, ``f_one_way``...
    Cars: one way, max density ``1 / vehicle_length`` per lane, same flow rate in both cases (one way)."""
    s, t = sections, base_type(scenario_type)
    for field in cfg.SECTION_FIELDS[t]:
        if field in cfg.NUMERIC_FIELDS:
            s[field] = to_internal(s[field], field, t)
    if t == cfg.k_cars:
        s[cfg.f_size] = s.pop(cfg.f_nb_lanes)
        s[cfg.f_fr_1w] = s.pop(cfg.f_throughput)
        s[cfg.f_fr_2w] = s[cfg.f_fr_1w]
        s[cfg.f_max_density] = 1.0 / vehicle_length
        s[cfg.f_area] = 0.0                                 # length x lanes
        s[cfg.f_one_way] = True
    else:
        s[cfg.f_size] = s.pop(cfg.f_width)
    return s


def to_type(frame, scenario_type):
    """Copy of an engine table (sections, cells, routes, dynamic table) with the fields and units of the type"""
    t = base_type(scenario_type)
    frame = frame.drop(columns=[c for c in NOT_WRITTEN[t] if c in frame.columns])
    frame = frame.rename(columns=TYPE_COLUMNS[t])
    for column in frame.columns:
        factor = cfg.UNIT_FACTORS.get(unit(column, t), 1.0)
        if factor != 1.0:
            frame[column] = frame[column] / factor
    return frame
