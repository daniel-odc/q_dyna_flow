"""
Q Dyna Flow engine: route choice and dynamic assignment of pedestrian flows on a GIS network.

Pure Python (numpy, pandas, geopandas, shapely, scipy): usable from QGIS, scripts or notebooks.
"""
import logging

import pyogrio     # noqa: F401  GDAL first, as in QGIS: in the QGIS builds, pyarrow (loaded by pandas) and GDAL conflict

from . import config
from .cells import CellNetwork
from .config import Settings
from .curves import FlowDensityCurves, SpeedCurves
from .demand import Demand
from .errors import (InputDataError, NoRouteError, NotImplementedYetError, QDynaFlowError,
                     SimulationTimeTooShortError)
from .network import Network
from .project import Project
from .routes import Routes
from .scenario import Results, Scenario
from .sense import read_sense_scenario
from .simulation import DynamicResult, Simulation

logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = ['config', 'Settings', 'Project', 'Scenario', 'Results', 'Network', 'Demand', 'Routes', 'CellNetwork',
           'Simulation', 'DynamicResult', 'SpeedCurves', 'FlowDensityCurves', 'read_sense_scenario',
           'QDynaFlowError', 'InputDataError', 'NoRouteError', 'NotImplementedYetError',
           'SimulationTimeTooShortError']
