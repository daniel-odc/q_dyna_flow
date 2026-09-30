"""
Regression against the original SENSE C++ engine.

``tests/data/validation`` holds the SENSE validation scenarios (documentation, appendix A) with
the outputs of the original engine in ``reference/`` (regenerated with
``tools/legacy_reference.py``). Every output file is compared value by value, to the printed
precision; values depending on ties between time steps are checked with tie-aware tests.
"""
import logging
import tempfile
import unittest

from q_dyna_flow.engine import Scenario, SimulationTimeTooShortError

from .helpers import VALIDATION
from .support.compare import compare_folders, tie_aware_differences

EXPECTED_FAILURES = {"MS_04": SimulationTimeTooShortError}     # the original engine stops as well


class ValidationScenariosTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        logging.getLogger("q_dyna_flow").setLevel(logging.ERROR)

    def check_scenario(self, name):
        folder = VALIDATION / name
        reference = folder / "reference"
        with tempfile.TemporaryDirectory() as output:
            scenario = Scenario.from_legacy_folder(folder, output_dir=output)
            if not (reference / "network_final_dynamic.csv").is_file():
                scenario.output_names["dynamic"] = ""       # large file not kept in the repository
            route = scenario.run_route_choice()
            if name in EXPECTED_FAILURES:
                with self.assertRaises(EXPECTED_FAILURES[name]):
                    scenario.run_dynamic(route)
                report = compare_folders(reference, output, files={"networkAfterSP.csv", "routes_visualisation.csv"})
            else:
                outcome = scenario.run_dynamic(route)
                report = compare_folders(reference, output, tie_sensitive=False)
                report["tie-sensitive values"] = tie_aware_differences(reference, outcome)
            differences = {k: v for k, v in report.items() if v}
            self.assertFalse(differences, f"{name}: {differences}")


def _make_test(name):
    def test(self):
        self.check_scenario(name)
    test.__doc__ = f"Validation scenario {name} reproduces the original engine."
    return test


for _folder in sorted(VALIDATION.iterdir()):
    if (_folder / "inputs" / "ARG_SP.arg").is_file():
        setattr(ValidationScenariosTest, f"test_{_folder.name}", _make_test(_folder.name))


if __name__ == "__main__":
    unittest.main()
