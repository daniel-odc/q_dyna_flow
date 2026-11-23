"""
Link types (section field "type") of the scenario types (cars, pedestrians): their names, their default values and the
template curves of each type.

Three levels, the first found wins:

* the project (``link_types`` of ``cfg.PROJECT_FILE`` and ``<project>/curves/``): kept when the project folder is copied;
* the user (``<user folder>/link_types.json`` and ``<user folder>/curves/``): used by the new projects, where it is
  copied when they are created;
* the plugin (``cfg.LINK_TYPES``, ``cfg.DEFAULT_VALUES`` and ``templates/curves/``): the types the plugin comes with.

Configuration format (JSON keys are strings)::

    {"cars": {"types": {"5": "Bus lane"}, "defaults": {"5": {"speed": 40, ...}}}, "pedestrians": {...}}

``types`` holds every type of the scenario type (name as typed, or the source text of a name of the plugin: translated
when shown), ``defaults`` the default values of the types added.
"""
import copy
import json
import logging
import shutil
from pathlib import Path

import pandas as pd

from . import config as cfg
from . import units

log = logging.getLogger(__name__)

FILE = 'link_types.json'            # in the user folder
CURVES_DIR = 'curves'               # <root>/curves/<scenario type>/static|dynamic (as templates/curves)
KINDS = ('static', 'dynamic')
_state = {'user': None, 'project': None, 'folder': None}        # user folder, config and folder of the project open


# # Where the configuration is ----------------------------------------------------------------------------------------
def set_user_dir(folder):
    """Folder of the user configuration (None: no user configuration)"""
    _state['user'] = Path(folder) if folder else None
    _state['cache'] = None


def set_project(config, folder=None):
    """Configuration (``Project.link_types``, empty: the user one) and folder of the project open"""
    _state['project'] = config or None
    _state['folder'] = Path(folder) if folder else None


def user_dir():
    return _state['user']


def read_user():
    """Configuration of the user folder ({} if none or not readable)"""
    folder = _state['user']
    if _state.get('cache') is None:
        data = {}
        try:
            if folder is not None and (folder / FILE).is_file():
                data = json.loads((folder / FILE).read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            log.warning('Link types file %s not read: %s', folder / FILE, error)
        _state['cache'] = data
    return copy.deepcopy(_state['cache'])


def write_user(config):
    folder = _state['user']
    _state['cache'] = None
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / FILE).write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding='utf-8')


def config():
    """Configuration in use: the project's, else the user's"""
    return _state['project'] if _state['project'] is not None else read_user()


def curve_roots():
    """Folders of the curve templates in order of priority: the project's, the user's"""
    roots = [_state['folder'] / CURVES_DIR if _state['project'] is not None and _state['folder'] is not None else None,
             _state['user'] / CURVES_DIR if _state['user'] is not None else None]
    return [root for root in roots if root is not None]


# # Types and default values --------------------------------------------------------------------------------------------
def link_types(scenario_type):
    """{link type: name} of a scenario type: those of the plugin and those added by the user (names not translated)"""
    base = units.base_type(scenario_type)
    section = config().get(base, {})
    removed = set(section.get('removed', ()))
    types = {t: name for t, name in cfg.LINK_TYPES[base].items() if t not in removed}
    types.update({int(t): name for t, name in section.get('types', {}).items()})
    return dict(sorted(types.items()))


def default_values(scenario_type):
    """{link type: {field: value}} default values of a scenario type: those of the plugin and those of the types
    added (a new copy)"""
    base = units.base_type(scenario_type)
    section = config().get(base, {})
    removed = set(section.get('removed', ()))
    values = {t: v for t, v in copy.deepcopy(cfg.DEFAULT_VALUES[base]).items() if t not in removed}
    values.update({int(t): dict(v) for t, v in section.get('defaults', {}).items()})
    return values


def is_builtin(scenario_type, link_type):
    return link_type in cfg.LINK_TYPES[units.base_type(scenario_type)]


def add_to_config(conf, scenario_type, names, additions, defaults=None):
    """Configuration `conf` (changed) with the types ``names`` ({type: name}, all of the scenario type) and the default
    values of the types added (``additions``: [(type, copied type or None)], given the types in use before);
    ``defaults``: {type: {field: value}} default values set by the user (replace those of the plugin or of the copy)"""
    base = units.base_type(scenario_type)
    current = default_values(base)
    section = conf.setdefault(base, {})
    section['types'] = {str(t): name for t, name in sorted(names.items())}
    section['removed'] = sorted(t for t in cfg.LINK_TYPES[base] if t not in names)      # types of the plugin removed
    section['defaults'] = {t: v for t, v in section.get('defaults', {}).items() if int(t) in names}
    for new, source in additions:
        template = current.get(source if source is not None else cfg.DEFAULT_LINK_TYPE[base], {})
        section['defaults'][str(new)] = dict(template)
    for code, values in (defaults or {}).items():
        section['defaults'][str(code)] = dict(values)
    return conf


# # Curves of a new type: a copy of those of another type, or 1 everywhere --------------------------------------------
def new_static_column(table, source=None):
    """Column of a new type for a static table (density x types): the one of `source`, else 1 on the same rows"""
    if source is not None and source in table.columns:
        return table[source].copy()
    return pd.Series(1.0, index=table.index)


def new_dynamic_table(tables, source=None):
    """Table of a new type for dynamic tables {type: table}: the one of `source`, else 1 on the rows and columns of
    another (None if there is none)"""
    if source is not None and source in tables:
        return tables[source].copy()
    if not tables:
        return None
    other = tables[min(tables)]
    return pd.DataFrame(1.0, index=other.index, columns=other.columns)


def add_to_scenario(scenario, new, source=None, values=None):
    """Curves and default values of the link type `new` added to a scenario (curves it has already are kept); `values`:
    its default values (default: those of `source`, else of the default link type)"""
    from .curves import FlowDensityCurves, SpeedCurves
    if scenario.speed_curves is not None and new not in scenario.speed_curves.table.columns:
        table = scenario.speed_curves.table.copy()
        table[new] = new_static_column(table, source)
        scenario.speed_curves = SpeedCurves(table)
    if scenario.flow_density is not None and new not in scenario.flow_density.tables:
        tables = dict(scenario.flow_density.tables)
        added = new_dynamic_table(tables, source)
        if added is not None:
            tables[new] = added
            scenario.flow_density = FlowDensityCurves(tables)
    if new not in scenario.link_defaults:
        defaults = default_values(scenario.type)
        scenario.link_defaults[new] = dict(values) if values is not None else dict(scenario.link_defaults.get(source, defaults.get(
            source if source is not None else cfg.DEFAULT_LINK_TYPE[units.base_type(scenario.type)], {})))


# # Template curves (files) ------------------------------------------------------------------------------------------
def _source_folder(root, base, kind):
    """Folder holding the templates `root` starts from: those of the user, else those of the plugin"""
    from .curves import TEMPLATES_DIR
    user = _state['user'] / CURVES_DIR if _state['user'] is not None else None
    for candidate in (user, TEMPLATES_DIR):
        if candidate is not None and candidate != root and (candidate / base / kind).is_dir():
            return candidate / base / kind
    return TEMPLATES_DIR / base / kind


def add_to_templates(root, scenario_type, new, source=None):
    """Curves of the link type `new` written in the template files of `root` (``<root>/<scenario type>/static|dynamic``,
    created from the user's or the plugin's if missing): a copy of those of `source`, else 1 everywhere"""
    from .curves import read_grid
    base = units.base_type(scenario_type)
    root = Path(root)
    for kind in KINDS:
        folder = root / base / kind
        if not folder.is_dir():
            shutil.copytree(_source_folder(root, base, kind), folder)
        for path in sorted(folder.glob('*.csv')):
            if base == cfg.k_ped and kind == 'dynamic':        # one file per type: flow_density_type_<type>.csv
                continue
            table = read_grid(path, float, int)
            if new not in table.columns:
                table[new] = new_static_column(table, source)
                table.to_csv(path, index_label='', lineterminator='\r\n')
        if base == cfg.k_ped and kind == 'dynamic':
            target = folder / cfg.FLOW_DENSITY_FILE.format(new)
            files = {int(p.stem.rsplit('_', 1)[1]): p for p in folder.glob(cfg.FLOW_DENSITY_FILE.format('*'))
                     if p.stem.rsplit('_', 1)[1].isdigit()}
            if not target.is_file() and files:
                tables = {t: read_grid(p) for t, p in files.items()}
                new_dynamic_table(tables, source).to_csv(target, index_label='', lineterminator='\r\n')


# # Removing a type ----------------------------------------------------------------------------------------------------
def remove_from_scenario(scenario, old):
    """Curves and default values of the link type `old` removed from a scenario"""
    from .curves import FlowDensityCurves, SpeedCurves
    if scenario.speed_curves is not None and old in scenario.speed_curves.table.columns:
        table = scenario.speed_curves.table.drop(columns=[old])
        scenario.speed_curves = SpeedCurves(table) if len(table.columns) else None
    if scenario.flow_density is not None and old in scenario.flow_density.tables:
        tables = {t: table for t, table in scenario.flow_density.tables.items() if t != old}
        scenario.flow_density = FlowDensityCurves(tables) if tables else None
    scenario.link_defaults.pop(old, None)


def remove_from_templates(root, scenario_type, old):
    """Curves of the link type `old` removed from the template files of `root` (created like `add_to_templates`)"""
    from .curves import read_grid
    base = units.base_type(scenario_type)
    root = Path(root)
    for kind in KINDS:
        folder = root / base / kind
        if not folder.is_dir():
            shutil.copytree(_source_folder(root, base, kind), folder)
        if base == cfg.k_ped and kind == 'dynamic':
            (folder / cfg.FLOW_DENSITY_FILE.format(old)).unlink(missing_ok=True)
            continue
        for path in sorted(folder.glob('*.csv')):
            table = read_grid(path, float, int)
            if old in table.columns:
                table.drop(columns=[old]).to_csv(path, index_label='', lineterminator='\r\n')
