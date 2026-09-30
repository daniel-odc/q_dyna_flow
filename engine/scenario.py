"""
A scenario (network, demand, behaviour and settings) and its results.
"""
import logging
from dataclasses import dataclass, field

from . import config as cfg
from .cells import CellNetwork
from .errors import InputDataError
from .routes import Routes
from .simulation import Simulation

log = logging.getLogger(__name__)


@dataclass
class Scenario:
    """Inputs of a run.

    :param network: :class:`~q_dyna_flow.engine.network.Network`.
    :param demand: :class:`~q_dyna_flow.engine.demand.Demand`.
    :param speed_curves: optional :class:`~q_dyna_flow.engine.curves.SpeedCurves` (route choice).
    :param flow_density: optional :class:`~q_dyna_flow.engine.curves.FlowDensityCurves` (dynamic assignment).
    :param manual_paths: optional DataFrame ``cfg.f_origin, f_destination, f_share, f_profile, f_via``.
    :param stop_and_go: optional DataFrame ``cfg.f_name, f_start, f_end, f_stop, f_go`` (seconds).
    """
    name: str
    network: object
    demand: object
    speed_curves: object = None
    flow_density: object = None
    manual_paths: object = None
    stop_and_go: object = None
    settings: cfg.Settings = field(default_factory=cfg.Settings)

    def route_choice(self):
        """:class:`~q_dyna_flow.engine.routes.Routes` of the demand."""
        return Routes.compute(self.network, self.demand, self.speed_curves, self.settings.split_coefficients,
                              self.manual_paths)

    def run(self, dynamic=True):
        """Route choice then, if ``dynamic``, dynamic assignment; returns :class:`Results`."""
        results = Results(self, self.route_choice())
        if dynamic:
            results.run_dynamic()
        return results


@dataclass
class Results:
    """Results of a scenario: routes, then cells and dynamic result once the dynamic assignment has run."""
    scenario: Scenario
    routes: Routes
    cells: CellNetwork = None
    dynamic: object = None

    def run_dynamic(self):
        s, paths = self.scenario.settings, self.routes.paths
        if paths[cfg.f_profile].max() >= len(self.scenario.demand.profiles):
            raise InputDataError(f'Profile {paths[cfg.f_profile].max()} is not in the profile list.')
        profiles = self.scenario.demand.per_step(s.time_step, s.n_steps, s.smooth_profiles)[paths[cfg.f_profile]]
        if s.offset_walk_time:
            profiles = self.scenario.demand.offset_by_walk_time(profiles, paths[cfg.f_travel_time], s.time_step)
        self.cells = CellNetwork(self.routes, s.time_step)
        flow_density = self.scenario.flow_density if s.density_dependent else None
        self.dynamic = Simulation(self.cells, profiles, s, flow_density, self.scenario.stop_and_go).run()
        log.info('%s: clearance time %.0f s', self.scenario.name, self.dynamic.clearance_time)
        return self.dynamic

    @property
    def summary(self):
        """Network indicators (see :meth:`~q_dyna_flow.engine.simulation.DynamicResult.summary`)."""
        return self.dynamic.summary()

    def cells_layer(self):
        """Cells with their indicators."""
        return self.cells.cells.join(self.dynamic.cell_indicators())

    def to_geopackage(self, path, dynamic_layer=True):
        """Layers ``sections``, ``routes`` and, after the dynamic assignment, ``cells`` and ``dynamic``."""
        layers = {cfg.l_sections: self.routes.network.sections, cfg.l_routes: self.routes.to_layer()}
        if self.dynamic is not None:
            layers[cfg.l_cells] = self.cells_layer()
            if dynamic_layer:
                layers[cfg.l_dynamic] = self.dynamic.to_layer()
        for name, layer in layers.items():
            layer.to_file(path, layer=name, driver='GPKG', mode='w')
        return path
