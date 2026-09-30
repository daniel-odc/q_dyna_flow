"""
Q Dyna Flow engine: macroscopic dynamic assignment of pedestrian (or vehicle) flows.

The engine is pure Python (numpy, pandas, geopandas, scipy) and does not depend on QGIS, so it
can be used from scripts, notebooks or the QGIS plugin alike.

Main entry points:

* :class:`Scenario` - load a scenario (e.g. a legacy SENSE folder) and run it end to end,
* :class:`RouteChoice` - static assignment and route choice,
* :class:`DynamicAssignment` - population-based cell transmission model,
* :class:`PeakAnalysis` - indicators computed from the dynamic results.
"""
import logging

from .analysis import PeakAnalysis
from .cells import CellNetwork
from .curves import FlowDensityTable, SpeedDensityCurves
from .demand import DemandProfiles, ODMatrix, ODNodes
from .exceptions import (InputDataError, NoRouteError, QDynaFlowError, SimulationError,
                         SimulationTimeTooShortError, UTurnError)
from .manual_paths import ManualPath, ManualPaths
from .network import Network
from .paths import Path
from .route_choice import RouteChoice, RouteChoiceResult
from .scenario import DynamicOutcome, Scenario, ScenarioFiles
from .settings import AssignmentMethod, DynamicSettings, FieldMap, RouteChoiceSettings
from .simulation import DynamicAssignment, DynamicResult
from .stop_and_go import StopAndGo, StopAndGoRule

logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = [
    "PeakAnalysis", "CellNetwork", "FlowDensityTable", "SpeedDensityCurves", "DemandProfiles", "ODMatrix",
    "ODNodes", "InputDataError", "NoRouteError", "QDynaFlowError", "SimulationError",
    "SimulationTimeTooShortError", "UTurnError", "ManualPath", "ManualPaths", "Network", "Path", "RouteChoice",
    "RouteChoiceResult", "DynamicOutcome", "Scenario", "ScenarioFiles", "AssignmentMethod", "DynamicSettings",
    "FieldMap", "RouteChoiceSettings", "DynamicAssignment", "DynamicResult", "StopAndGo", "StopAndGoRule",
]
