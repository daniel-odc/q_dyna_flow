"""
A project: a folder with its GIS layers and its scenarios, run one by one or in batch.

Layout (names in [brackets] are free, the others are fixed)::

    <folder>/project.json                                   attributes of the :class:`Project`
    <folder>/layers/[layer].gpkg                            network and OD-node layers (one layer per file)
    <folder>/scenarios/[scenario]/scenario.json             settings, layer file names, fields
    <folder>/scenarios/[scenario]/od_matrix.csv ...         tables (see :class:`~q_dyna_flow.engine.scenario.Scenario`)
    <folder>/scenarios/[scenario]/results/[scenario]_sections.parquet   results: _sections, _routes, _cells
                                                            (GeoParquet) and _dynamic (no geometry), see
                                                            :meth:`~q_dyna_flow.engine.scenario.Results.tables`
    <folder>/scenarios/[scenario]/results/[scenario]_summary.json       network indicators
"""
import copy
import itertools
import json
import logging
import shutil
import time
from dataclasses import dataclass, field, fields
from pathlib import Path

import pandas as pd
import pyogrio

from . import config as cfg
from .errors import InputDataError, QDynaFlowError
from .network import crs_name, find_column, layer_geometry, read_layer
from .scenario import Scenario
from .timing import Timings, recording, timed
from .translation import tr
from . import units

log = logging.getLogger(__name__)

NOT_SAVED = {'saved': False}        # metadata of the attributes not written in the project file
TEMPLATES_DIR = Path(__file__).resolve().parent.parent / 'templates'
GEOMETRIES = {cfg.k_network: 'LineString', cfg.k_od_nodes: 'Point'}     # geometry of the layers of each kind


@dataclass(eq=False)
class Project:
    """Scenarios of a study.

    Every attribute is written in ``cfg.PROJECT_FILE``, except those declared with ``metadata=NOT_SAVED``.

    :param folder: project folder.
    :param name: defaults to the folder name.
    :param crs: CRS of the project layers (``EPSG:<code>``), chosen at creation.
    :param scenarios: ``{name: Scenario}``, saved in their own folders.
    """
    folder: Path = field(metadata=NOT_SAVED)
    name: str = ''
    crs: str = ''
    client: str = ''
    description: str = ''
    scenarios: dict = field(default_factory=dict, metadata=NOT_SAVED)

    def __post_init__(self):
        self.folder = Path(self.folder)
        self.name = self.name or self.folder.name
        self.crs = crs_name(self.crs)

    @classmethod
    def saved_attributes(cls):
        return [f.name for f in fields(cls) if f.metadata.get('saved', True)]

    @property
    def layers_folder(self):
        return self.folder / cfg.LAYERS_DIR

    # # Storage --------------------------------------------------------------------------------------
    @classmethod
    def create(cls, folder, name='', crs=cfg.DEFAULT_CRS):
        """New empty project saved in ``folder``."""
        project = cls(folder, name=name, crs=crs)
        project.save()
        return project

    @classmethod
    def load(cls, folder, build_networks=True):
        """Project saved with :meth:`save` (keys of the project file that are not attributes are ignored); without
        CRS, it takes the CRS of its layers (saved in the project file)."""
        folder = Path(folder)
        if not (folder / cfg.PROJECT_FILE).is_file():
            raise InputDataError(tr('{folder} is not a Q Dyna Flow project ({file} not found).').format(
                folder=folder, file=cfg.PROJECT_FILE))
        data = json.loads((folder / cfg.PROJECT_FILE).read_text(encoding='utf-8'))
        project = cls(folder, **{k: v for k, v in data.items() if k in cls.saved_attributes()})
        if not project.crs:
            project.crs = project.layers_crs()
            if project.crs:
                log.info(tr('Project {name}: CRS {crs}, from its layers.').format(name=project.name, crs=project.crs))
                project.save(names=[])
        for scenario_file in sorted((folder / cfg.SCENARIOS_DIR).glob(f'*/{cfg.SCENARIO_FILE}')):
            try:
                scenario = Scenario.load(scenario_file.parent, project.layers_folder, build_networks, project.crs)
            except (QDynaFlowError, OSError) as error:       # keep the scenario, its layers can be fixed later
                log.warning(tr('Scenario {name}: {error}').format(name=scenario_file.parent.name, error=error))
                scenario = Scenario.load(scenario_file.parent, build_network=False)
            project.scenarios[scenario.name] = project._attach(scenario)
        return project

    def save(self, names=None):
        """Write the project file and the scenarios (all if ``names`` is None)."""
        for path in (self.layers_folder, self.folder / cfg.SCENARIOS_DIR):
            path.mkdir(parents=True, exist_ok=True)
        (self.folder / cfg.PROJECT_FILE).write_text(json.dumps(
            {k: getattr(self, k) for k in self.saved_attributes()}, indent=2), encoding='utf-8')
        for name in list(self.scenarios) if names is None else names:
            self.scenarios[name].save(self.scenario_folder(name))

    def layers_crs(self):
        """CRS of the first GeoPackage of the layers folder having one ('' if none)."""
        layers = sorted(self.layers_folder.glob('*.gpkg'))
        return next((crs_name(crs) for crs in (pyogrio.read_info(path)['crs'] for path in layers) if crs), '')

    # # Layers (one GeoPackage per layer in the layers folder) ----------------------------------------------
    def layer_names(self, kind=None):
        """File names of the layers folder; of the network layers (lines) or OD-node layers (points) if ``kind``
        is ``cfg.k_network`` or ``cfg.k_od_nodes``."""
        paths = sorted(self.layers_folder.glob('*.gpkg'))
        return [p.name for p in paths if kind is None or GEOMETRIES[kind] in (layer_geometry(p) or '')]

    def free_layer_name(self, stem):
        """``<stem>.gpkg``, or ``<stem>_2.gpkg``... if it exists"""
        names = itertools.chain([f'{stem}.gpkg'], (f'{stem}_{n}.gpkg' for n in itertools.count(2)))
        return next(name for name in names if not (self.layers_folder / name).exists())

    def check_layer_name(self, name):
        """File name of a new layer (``.gpkg`` added); raise :class:`InputDataError` if not valid or existing."""
        name = name.strip()
        name = name if name.lower().endswith('.gpkg') else f'{name}.gpkg'
        if name[:-5].strip() == '' or set(name) & set(cfg.INVALID_NAME_CHARACTERS):
            raise InputDataError(tr('"{name}" is not a valid layer name.').format(name=name))
        if (self.layers_folder / name).exists():
            raise InputDataError(tr('The layer {name} already exists in the project.').format(name=name))
        return name

    def _write_layer(self, frame, name, geometry_type=None):
        """Write a GeoDataFrame as ``layers/<name>`` in the project CRS (reprojected; set if it has none)."""
        if frame.crs is None and self.crs:
            frame = frame.set_crs(self.crs)
        elif self.crs and crs_name(frame.crs) != self.crs:
            frame = frame.to_crs(self.crs)
        self.layers_folder.mkdir(parents=True, exist_ok=True)
        pyogrio.write_dataframe(frame, self.layers_folder / name, layer=Path(name).stem, driver='GPKG',
                                geometry_type=geometry_type)
        return name

    def import_layer(self, source, name=None, fields=None, defaults=None, drop=None):
        """Copy a GIS layer (any source read by :func:`~q_dyna_flow.engine.network.read_layer`) to the layers
        folder; returns the file name.

        :param name: file name (default: named after the source).
        :param fields: ``{standard field: field of the source}``: the field of the source becomes the standard field
            (a field of the source may give several standard fields); the other fields are kept.
        :param defaults: ``{standard field: value}`` of the standard fields not in ``fields``.
        :param drop: fields of the source not imported (unless given by ``fields``).
        """
        stem = Path(str(source).partition('|')[0]).stem
        name = self.check_layer_name(name) if name else self.free_layer_name(stem)
        frame = read_layer(source)
        fields = {field: find_column(frame.columns, column) for field, column in (fields or {}).items() if column}
        fields = {field: column for field, column in fields.items() if column is not None}     # case insensitive
        defaults = {field: value for field, value in (defaults or {}).items() if field not in fields}
        standard = {**{field: frame[column].to_numpy() for field, column in fields.items()}, **defaults}
        replaced = {str(c).upper() for c in (*fields.values(), *standard, *(drop or ()))}  # given, named alike, dropped
        kept = [c for c in frame.columns if c == frame.geometry.name or str(c).upper() not in replaced]
        frame = frame[kept].assign(**standard)
        frame = frame[[*standard, *(c for c in kept if c != frame.geometry.name), frame.geometry.name]]
        return self._write_layer(frame, name)

    def drop_duplicate_od_nodes(self, name, id_field=cfg.f_od_id):
        """Rewrite the OD-node layer ``layers/<name>`` with the first node of each OD id; returns the nodes dropped."""
        path = self.layers_folder / name
        layer = read_layer(path)
        column = find_column(layer.columns, id_field)
        if column is None:
            return 0
        ids = pd.to_numeric(layer[column], errors='coerce')
        dropped = ids.notna() & ids.duplicated()
        if dropped.any():
            pyogrio.write_dataframe(layer[~dropped], path, layer=pyogrio.list_layers(path)[0][0], driver='GPKG',
                                    geometry_type=layer_geometry(path))
        return int(dropped.sum())

    def copy_layer(self, name, new_name):
        """Copy ``layers/<name>`` as ``new_name``; returns the new file name."""
        new_name = self.check_layer_name(new_name)
        path = self.layers_folder / name
        return self._write_layer(read_layer(path), new_name, layer_geometry(path))

    def layer_from_template(self, kind, scenario_type, name):
        """New empty layer ``name`` of a kind (``cfg.k_network`` or ``cfg.k_od_nodes``), with the fields of the scenario
        type (``templates/``); returns the file name."""
        name = self.check_layer_name(name)
        template = TEMPLATES_DIR / cfg.TEMPLATE_FILES[kind].format(units.base_type(scenario_type))
        return self._write_layer(read_layer(template), name, layer_geometry(template))

    @classmethod
    def from_sense_folder(cls, folder, target=None, crs=''):
        """Project from a SENSE project folder (scenario folders one level below, e.g. ``sense_scenarios/sc_01``).

        :param target: folder where the project is saved, with the layers imported (not saved if ``None``).
        :param crs: project CRS; by default the CRS of the first network having one, else ``cfg.DEFAULT_CRS``
            (SENSE csv layers have no CRS: they are imported in the project CRS).
        """
        from .sense import read_sense_scenario, sense_types
        folder = Path(folder)
        project = cls(target or folder, name=folder.name)
        for arg in sorted(folder.glob('*/*/inputs/ARG_SP.arg')):
            scenario_folder = arg.parent.parent
            try:
                project.add(read_sense_scenario(scenario_folder, [folder]))
            except QDynaFlowError as error:
                log.warning('Scenario %s not loaded: %s', scenario_folder.name, error)
        if target is not None:
            project.crs = crs_name(crs or next((s.network.sections.crs for s in project.scenarios.values()
                                                if s.network.sections.crs), cfg.DEFAULT_CRS))
            imported = {}               # {SENSE file: GeoPackage}: layers shared by scenarios are imported once
            for scenario in project.scenarios.values():
                sources = scenario.sources          # imported with the standard field names
                renamed = {cfg.k_network: sources.pop(cfg.k_fields, {}),
                           cfg.k_od_nodes: {cfg.f_od_id: sources.pop(cfg.k_od_id_field, cfg.f_od_id)}}
                for key in (cfg.k_network, cfg.k_od_nodes):
                    source = sources[key]
                    if source not in imported:
                        imported[source] = project.import_layer(source, fields=renamed[key])
                        if key == cfg.k_network:            # section types of SENSE (connectors)
                            path = project.layers_folder / imported[source]
                            layer = read_layer(path)
                            layer[cfg.f_type] = sense_types(layer[cfg.f_type])
                            project._write_layer(layer, imported[source], layer_geometry(path))
                    sources[key] = imported[source]
                project._attach(scenario)                   # project CRS known now
            project.save()
        return project

    # # Scenarios ------------------------------------------------------------------------------------
    def scenario_folder(self, name):
        return self.folder / cfg.SCENARIOS_DIR / name

    def results_folder(self, name):
        return self.scenario_folder(name) / cfg.RESULTS_DIR

    def result_path(self, name, kind):
        """Result file of a scenario; ``kind`` in ``cfg.RESULT_KINDS``."""
        return self.results_folder(name) / cfg.RESULT_FILE.format(name, kind)

    def summary_path(self, name):
        return self.results_folder(name) / cfg.SUMMARY_FILE.format(name)

    def result_files(self, name):
        return [*(self.result_path(name, kind) for kind in cfg.RESULT_KINDS), self.summary_path(name)]

    def summary(self, name):
        """Network indicators of the last run of the scenario (``None`` if not run)."""
        path = self.summary_path(name)
        return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None

    def warnings(self, name):
        """Warnings of the last run of the scenario: [(cfg.WARNING_*, message)] (empty if none, or not run)."""
        summary = self.summary(name) or {}
        return [tuple(warning) for warning in summary.get('warnings', [])]

    def add_warning(self, name, kind, message):
        """Warning added to those of the last run (e.g. a later run that failed: the results are from the one before);
        nothing if the scenario has no results."""
        summary = self.summary(name)
        if summary is not None:
            summary['warnings'] = [*summary.get('warnings', []), [kind, message]]
            self.summary_path(name).write_text(json.dumps(summary, indent=2), encoding='utf-8')

    def results_outdated(self, name):
        """The results of the scenario are older than the latest change of an input (files of the scenario, layers):
        they may not be those of the inputs now (False if no results)."""
        written = [path.stat().st_mtime_ns for path in self.result_files(name) if path.is_file()]
        scenario = self.scenarios.get(name)
        return bool(written) and scenario is not None and min(written) < scenario.last_input_change(
            self.scenario_folder(name))

    def check_name(self, name):
        """Raise :class:`InputDataError` if ``name`` cannot be the name of a new scenario (it names its folder)."""
        if name in self.scenarios:
            raise InputDataError(tr('A scenario named "{name}" already exists.').format(name=name))
        if not name.strip() or name.lower() == cfg.RESULTS_DIR or name[-1] in ' .' or not name.isprintable() or \
                set(name) & set(cfg.INVALID_NAME_CHARACTERS):
            raise InputDataError(tr('"{name}" is not a valid scenario name: it cannot be "{reserved}", contain '
                                    '{characters} or end with a space or a dot.').format(
                name=name, reserved=cfg.RESULTS_DIR, characters=' '.join(cfg.INVALID_NAME_CHARACTERS)))

    def add(self, scenario):
        self.check_name(scenario.name)
        self.scenarios[scenario.name] = self._attach(scenario)
        return scenario

    def _attach(self, scenario):
        """The scenario reads its layers in the layers folder of the project, in its CRS"""
        scenario.layers_folder, scenario.crs = self.layers_folder, self.crs
        return scenario

    def copy(self, name, new_name):
        """New scenario copied from ``name`` (without its results)."""
        scenario = copy.deepcopy(self.scenarios[name])
        scenario.name = new_name
        return self.add(scenario)

    def rename(self, name, new_name):
        """Rename the scenario, its folder and its result files."""
        self.check_name(new_name)
        scenario = self.scenarios.pop(name)
        scenario.name = new_name
        self.scenarios[new_name] = scenario
        if self.scenario_folder(name).exists():
            self.scenario_folder(name).rename(self.scenario_folder(new_name))
            for old, new in zip(self.result_files(name), self.result_files(new_name)):
                if (new.parent / old.name).exists():
                    (new.parent / old.name).rename(new)
        return scenario

    def remove(self, name):
        """Delete the scenario with its folder (inputs and results)."""
        self.scenarios.pop(name)
        shutil.rmtree(self.scenario_folder(name), ignore_errors=True)

    # # Runs -----------------------------------------------------------------------------------------
    def run(self, names=None, write=True, dynamic_layer=True, dynamic=True):
        """Run scenarios (all by default); returns ``{name: Results or the error raised}``."""
        return {name: self.run_scenario(name, write, dynamic_layer, dynamic) for name in names or list(self.scenarios)}

    def run_scenario(self, name, write=True, dynamic_layer=True, dynamic=True, static_layers=True):
        """Run a scenario (static assignment only if not ``dynamic``) and write its results in its results folder,
        replacing those of the previous run (the static assignment layers only if ``static_layers``: the routes are
        computed anyway); returns its Results or the error raised."""
        results = self.compute_scenario(name, dynamic)
        if write and not isinstance(results, Exception):
            self.write_results(name, results, dynamic_layer, static_layers)
        return results

    def refresh_scenario(self, name):
        """The input files of a scenario (OD matrix, profiles, curves, settings...) read again if they changed outside
        the plugin: True if they did (the tabs must then be refreshed)"""
        return self.scenarios[name].refresh_inputs(self.scenario_folder(name))

    def compute_scenario(self, name, dynamic=True):
        """Run a scenario (static assignment only if not ``dynamic``) without writing anything: returns its Results or
        the error raised (logged). The last version of its input files is read first. Does not call PROJ (pyproj), so it can run in a background thread while the
        main thread uses PROJ (QGIS): :meth:`write_results` must then be called from the main thread."""
        try:
            timings = Timings()
            with recording(timings):
                with timed(tr('read the input files')):
                    self.refresh_scenario(name)
                results = self.scenarios[name].run(dynamic)
            results.timings = timings
            return results
        except QDynaFlowError as error:
            log.error(tr('Scenario {name}: {error}').format(name=name, error=error))
            return error

    def write_results(self, name, results, dynamic_layer=True, static_layers=True, progress=None):
        """Write the results of a run in the results folder of the scenario, replacing those of the previous run.
        The result tables have a CRS: pyproj / PROJ are called (from the main thread only, with QGIS).
        :param progress: function(share) called with the share (0 to 1) of the files written"""
        with recording(results.timings):
            with timed(tr('write the results')):
                with timed(tr('empty the results folder')):
                    self._empty_folder(self.results_folder(name))
                with timed(tr('result tables')):
                    tables = results.tables(dynamic_layer, static_layers)
                for i, (kind, table) in enumerate(tables.items()):         # GDAL: pyarrow is not usable in QGIS
                    with timed(tr('write {kind}').format(kind=kind)):
                        pyogrio.write_dataframe(table, self.result_path(name, kind), driver='Parquet')
                    if progress is not None:
                        progress((i + 1) / (len(tables) + 1))
                summary = {k: float(v) for k, v in results.summary.items()}
                summary['warnings'] = [list(warning) for warning in results.warnings()]
                self.summary_path(name).write_text(json.dumps(summary, indent=2), encoding='utf-8')
        if progress is not None:
            progress(1.0)

    @staticmethod
    def _empty_folder(folder, tries=20, delay=0.25):
        """Results folder created if needed, emptied: the folder itself is kept (Windows refuses to delete a folder
        opened by Dropbox, the Explorer or an indexer: WinError 32), a file still open (a layer being closed) is tried
        again for a few seconds"""
        folder.mkdir(parents=True, exist_ok=True)
        for path in folder.iterdir():
            for attempt in range(tries):
                try:
                    shutil.rmtree(path) if path.is_dir() else path.unlink()
                    break
                except OSError:
                    if attempt == tries - 1:
                        raise
                    time.sleep(delay)
