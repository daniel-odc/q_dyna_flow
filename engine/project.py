"""
A project: a folder with its scenarios, run one by one or in batch.

Layout::

    <folder>/project.json                    name, client, description
    <folder>/scenarios/<scenario>/...        see :class:`~q_dyna_flow.engine.scenario.Scenario`
    <folder>/results/<scenario>.gpkg         layers (see :meth:`~q_dyna_flow.engine.scenario.Results.to_geopackage`)
    <folder>/results/<scenario>.json         network indicators (summary)
"""
import copy
import json
import logging
import shutil
from pathlib import Path

from . import config as cfg
from .errors import InputDataError, QDynaFlowError
from .scenario import Scenario

log = logging.getLogger(__name__)


class Project:
    """Scenarios of a study.

    :param folder: project folder.
    :param scenarios: ``{name: Scenario}``.
    """

    def __init__(self, folder, scenarios=None, name='', client='', description=''):
        self.folder = Path(folder)
        self.scenarios = dict(scenarios or {})
        self.name = name or self.folder.name
        self.client = client
        self.description = description

    # # Storage --------------------------------------------------------------------------------------
    @classmethod
    def create(cls, folder, name=''):
        """New empty project saved in ``folder``."""
        project = cls(folder, name=name)
        project.save()
        return project

    @classmethod
    def load(cls, folder, build_networks=True):
        """Project saved with :meth:`save`."""
        folder = Path(folder)
        if not (folder / cfg.PROJECT_FILE).is_file():
            raise InputDataError(f'{folder} is not a Q Dyna Flow project ({cfg.PROJECT_FILE} not found).')
        data = json.loads((folder / cfg.PROJECT_FILE).read_text(encoding='utf-8'))
        project = cls(folder, name=data.get(cfg.k_name, ''), client=data.get(cfg.k_client, ''),
                      description=data.get(cfg.k_description, ''))
        for scenario_file in sorted((folder / cfg.SCENARIOS_DIR).glob(f'*/{cfg.SCENARIO_FILE}')):
            try:
                scenario = Scenario.load(scenario_file.parent, folder, build_networks)
            except (QDynaFlowError, OSError) as error:       # keep the scenario, its layers can be fixed later
                log.warning('Scenario %s: %s', scenario_file.parent.name, error)
                scenario = Scenario.load(scenario_file.parent, folder, build_network=False)
            project.scenarios[scenario.name] = scenario
        return project

    def save(self, names=None):
        """Write the project file and the scenarios (all if ``names`` is None)."""
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / cfg.PROJECT_FILE).write_text(json.dumps(
            {cfg.k_name: self.name, cfg.k_client: self.client, cfg.k_description: self.description}, indent=2),
            encoding='utf-8')
        for name in list(self.scenarios) if names is None else names:
            self.scenarios[name].save(self.scenario_folder(name), self.folder)

    @classmethod
    def from_sense_folder(cls, folder, target=None):
        """Project from a SENSE project folder (scenario folders one level below, e.g. ``sense_scenarios/sc_01``).

        :param target: folder where the project is saved (not saved if ``None``).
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
            project.save()
        return project

    # # Scenarios ------------------------------------------------------------------------------------
    def scenario_folder(self, name):
        return self.folder / cfg.SCENARIOS_DIR / name

    def result_path(self, name):
        return self.folder / cfg.RESULTS_DIR / f'{name}.gpkg'

    def summary(self, name):
        """Network indicators of the last run of the scenario (``None`` if not run)."""
        path = self.result_path(name).with_suffix('.json')
        return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None

    def add(self, scenario):
        if scenario.name in self.scenarios:
            raise InputDataError(f'A scenario named {scenario.name} already exists.')
        self.scenarios[scenario.name] = scenario
        return scenario

    def copy(self, name, new_name):
        """New scenario copied from ``name``."""
        scenario = copy.deepcopy(self.scenarios[name])
        scenario.name = new_name
        return self.add(scenario)

    def rename(self, name, new_name):
        if new_name in self.scenarios:
            raise InputDataError(f'A scenario named {new_name} already exists.')
        scenario = self.scenarios.pop(name)
        scenario.name = new_name
        self.scenarios[new_name] = scenario
        for old, new in ((self.scenario_folder(name), self.scenario_folder(new_name)),
                         (self.result_path(name), self.result_path(new_name)),
                         (self.result_path(name).with_suffix('.json'), self.result_path(new_name).with_suffix('.json'))):
            if old.exists():
                old.rename(new)
        return scenario

    def remove(self, name):
        self.scenarios.pop(name)
        shutil.rmtree(self.scenario_folder(name), ignore_errors=True)
        self.result_path(name).unlink(missing_ok=True)
        self.result_path(name).with_suffix('.json').unlink(missing_ok=True)

    # # Runs -----------------------------------------------------------------------------------------
    def run(self, names=None, write=True, dynamic_layer=True, dynamic=True):
        """Run scenarios (all by default); returns ``{name: Results or the error raised}``."""
        return {name: self.run_scenario(name, write, dynamic_layer, dynamic) for name in names or list(self.scenarios)}

    def run_scenario(self, name, write=True, dynamic_layer=True, dynamic=True):
        """Run a scenario (static assignment only if not ``dynamic``) and write its results; returns its Results
        or the error raised."""
        try:
            results = self.scenarios[name].run(dynamic)
        except QDynaFlowError as error:
            log.error('Scenario %s: %s', name, error)
            return error
        if write:
            path = self.result_path(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            results.to_geopackage(path, dynamic_layer)
            summary = {k: float(v) for k, v in results.summary.items()}
            path.with_suffix('.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        return results
