"""
SENSE validation scenarios (SENSE documentation, appendix A).

Each scenario tests one feature; the expected clearance times are those validated with SENSE against
analytical calculations. They must be reproduced within one time step.
"""
import tempfile
import unittest
from pathlib import Path

from q_dyna_flow.engine import Project, SimulationTimeTooShortError, config as cfg

VALIDATION = Path(__file__).parent / 'data' / 'validation'
CLEARANCE_TIMES = {'MS_01': 1620, 'MS_02': 101, 'MS_03': 80, 'MS_05': 2730, 'MS_06': 240, 'MS_07': 600,
                   'MS_08': 900, 'MS_09': 30, 'MS_10': 260, 'MS_12': 840, 'MS_13': 600, 'NIST_02': 40,
                   'NIST_09': 190, 'NIST_16': 63, 'NIST_17': 1740, 'SFP_01': 1529}


class ValidationTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.project = Project.from_sense_folder(VALIDATION.parent)      # scenarios in tests/data/validation
        cls.outcomes = cls.project.run(write=False)

    def test_clearance_times(self):
        for name, expected in CLEARANCE_TIMES.items():
            with self.subTest(name):
                results = self.outcomes[name]
                self.assertAlmostEqual(results.dynamic.clearance_time, expected,
                                       delta=results.scenario.settings.time_step)

    def test_simulation_time_too_short(self):
        self.assertIsInstance(self.outcomes['MS_04'], SimulationTimeTooShortError)

    def test_import(self):
        """The SENSE layers are imported once each in the layers folder; the scenarios refer to them by file name."""
        with tempfile.TemporaryDirectory() as folder:
            Project.from_sense_folder(VALIDATION.parent, folder)
            project = Project.load(folder)
            self.assertEqual(list(project.scenarios), list(self.project.scenarios))
            sources = {s.sources[key] for s in project.scenarios.values() for key in (cfg.k_network, cfg.k_od_nodes)}
            self.assertEqual(sources, {p.name for p in (Path(folder) / cfg.LAYERS_DIR).glob('*.gpkg')})
            self.assertEqual(len(project.scenarios['MS_06'].network.sections),
                             len(self.project.scenarios['MS_06'].network.sections))


if __name__ == '__main__':
    unittest.main()
