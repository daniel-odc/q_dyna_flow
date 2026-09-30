"""
A project: a folder with its scenarios, run one by one or in batch.
"""
import logging
from pathlib import Path

from .errors import QDynaFlowError

log = logging.getLogger(__name__)


class Project:
    """Scenarios of a study, stored in ``folder``; results go to ``folder/results/<scenario>.gpkg``.

    :param scenarios: ``{name: Scenario}``.
    """

    def __init__(self, folder, scenarios=None):
        self.folder = Path(folder)
        self.scenarios = dict(scenarios or {})

    @classmethod
    def from_sense_folder(cls, folder):
        """Project from a SENSE project folder (scenario folders one level below, e.g. ``sense_scenarios/sc_01``)."""
        from .sense import read_sense_scenario
        folder = Path(folder)
        scenarios = {}
        for arg in sorted(folder.glob('*/*/inputs/ARG_SP.arg')):
            scenario_folder = arg.parent.parent
            try:
                scenarios[scenario_folder.name] = read_sense_scenario(scenario_folder, [folder])
            except QDynaFlowError as error:
                log.warning('Scenario %s not loaded: %s', scenario_folder.name, error)
        return cls(folder, scenarios)

    def add(self, scenario):
        self.scenarios[scenario.name] = scenario
        return scenario

    def result_path(self, name):
        return self.folder / 'results' / f'{name}.gpkg'

    def run(self, names=None, write=True, dynamic_layer=True):
        """Run scenarios (all by default); returns ``{name: Results or the error raised}``."""
        outcomes = {}
        for name in names or list(self.scenarios):
            try:
                outcomes[name] = self.scenarios[name].run()
                if write:
                    self.result_path(name).parent.mkdir(parents=True, exist_ok=True)
                    outcomes[name].to_geopackage(self.result_path(name), dynamic_layer)
            except QDynaFlowError as error:
                log.error('Scenario %s: %s', name, error)
                outcomes[name] = error
        return outcomes
