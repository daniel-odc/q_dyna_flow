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
from dataclasses import dataclass, field, fields
from pathlib import Path

import pyogrio

from . import config as cfg
from .errors import InputDataError, QDynaFlowError
from .network import crs_name, read_layer
from .scenario import Scenario
from .translation import tr

log = logging.getLogger(__name__)

NOT_SAVED = {'saved': False}        # metadata of the attributes not written in the project file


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
            project.scenarios[scenario.name] = scenario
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

    def import_layer(self, source):
        """Copy a GIS layer (any source read by :func:`~q_dyna_flow.engine.network.read_layer`) to the layers
        folder as a GeoPackage named after it (in the project CRS if it has none); returns the file name."""
        stem = Path(str(source).partition('|')[0]).stem
        names = itertools.chain([f'{stem}.gpkg'], (f'{stem}_{n}.gpkg' for n in itertools.count(2)))
        path = next(self.layers_folder / name for name in names if not (self.layers_folder / name).exists())
        self.layers_folder.mkdir(parents=True, exist_ok=True)
        layer = read_layer(source)
        if layer.crs is None and self.crs:
            layer = layer.set_crs(self.crs)
        layer.to_file(path, driver='GPKG')
        return path.name

    @classmethod
    def from_sense_folder(cls, folder, target=None, crs=''):
        """Project from a SENSE project folder (scenario folders one level below, e.g. ``sense_scenarios/sc_01``).

        :param target: folder where the project is saved, with the layers imported (not saved if ``None``).
        :param crs: project CRS; by default the CRS of the first network having one, else ``cfg.DEFAULT_CRS``
            (SENSE csv layers have no CRS: they are imported in the project CRS).
        """
        from .sense import read_sense_scenario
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
                for key in (cfg.k_network, cfg.k_od_nodes):
                    source = scenario.sources[key]
                    imported[source] = imported.get(source) or project.import_layer(source)
                    scenario.sources[key] = imported[source]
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
        self.scenarios[scenario.name] = scenario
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

    def run_scenario(self, name, write=True, dynamic_layer=True, dynamic=True):
        """Run a scenario (static assignment only if not ``dynamic``) and write its results in its results folder,
        replacing those of the previous run; returns its Results or the error raised."""
        try:
            results = self.scenarios[name].run(dynamic)
        except QDynaFlowError as error:
            log.error(tr('Scenario {name}: {error}').format(name=name, error=error))
            return error
        if write:
            if self.results_folder(name).exists():
                shutil.rmtree(self.results_folder(name))
            self.results_folder(name).mkdir(parents=True)
            for kind, table in results.tables(dynamic_layer).items():       # GDAL: pyarrow is not usable in QGIS
                pyogrio.write_dataframe(table, self.result_path(name, kind), driver='Parquet')
            summary = {k: float(v) for k, v in results.summary.items()}
            self.summary_path(name).write_text(json.dumps(summary, indent=2), encoding='utf-8')
        return results
