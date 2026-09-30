"""
SENSE validation scenarios (SENSE documentation, appendix A).

Each scenario tests one feature; the expected clearance times are those validated with SENSE
against analytical calculations. They must be reproduced within one time step.
"""
import tempfile
import unittest
from pathlib import Path

from q_dyna_flow.engine import SimulationTimeTooShortError, read_sense_scenario

VALIDATION = Path(__file__).parent / "data" / "validation"
CLEARANCE_TIMES = {"MS_01": 1620, "MS_02": 101, "MS_03": 80, "MS_05": 2730, "MS_06": 240, "MS_07": 600,
                   "MS_08": 900, "MS_09": 30, "MS_10": 260, "MS_12": 840, "MS_13": 600, "NIST_02": 40,
                   "NIST_09": 190, "NIST_16": 63, "NIST_17": 1740, "SFP_01": 1529}


class ValidationTest(unittest.TestCase):

    def test_clearance_times(self):
        for name, expected in CLEARANCE_TIMES.items():
            with self.subTest(name):
                results = read_sense_scenario(VALIDATION / name).run()
                self.assertAlmostEqual(results.dynamic.clearance_time, expected,
                                       delta=results.scenario.settings.time_step)

    def test_simulation_time_too_short(self):
        with self.assertRaises(SimulationTimeTooShortError):
            read_sense_scenario(VALIDATION / "MS_04").run()

    def test_geopackage(self):
        import geopandas as gpd
        results = read_sense_scenario(VALIDATION / "MS_01").run()
        with tempfile.TemporaryDirectory() as folder:
            path = results.to_geopackage(Path(folder) / "results.gpkg")
            for layer in ("sections", "routes", "cells", "dynamic"):
                self.assertGreater(len(gpd.read_file(path, layer=layer)), 0)


if __name__ == "__main__":
    unittest.main()
