"""
A scenario (network, demand, behaviour and settings) and its results.

A scenario is saved in a folder: ``cfg.SCENARIO_FILE`` (name, layer sources, settings) and one csv
file per table (OD matrix, profiles, curves, manual paths, stop and go).
"""
import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from . import config as cfg
from .cells import CellNetwork
from .curves import FlowDensityCurves, SpeedCurves
from .demand import Demand
from .errors import InputDataError
from .network import Network, read_layer
from .routes import Routes
from .simulation import Simulation

log = logging.getLogger(__name__)


@dataclass
class Scenario:
    """Inputs of a run.

    :param network: :class:`~q_dyna_flow.engine.network.Network` (built from ``sources``).
    :param demand: :class:`~q_dyna_flow.engine.demand.Demand`.
    :param speed_curves: optional :class:`~q_dyna_flow.engine.curves.SpeedCurves` (route choice).
    :param flow_density: optional :class:`~q_dyna_flow.engine.curves.FlowDensityCurves` (dynamic assignment).
    :param manual_paths: optional DataFrame ``cfg.f_origin, f_destination, f_share, f_profile, f_via``.
    :param stop_and_go: optional DataFrame ``cfg.f_name, f_start, f_end, f_stop, f_go`` (seconds).
    :param sources: ``{cfg.k_network: path, cfg.k_od_nodes: path, cfg.k_fields: {cfg.f_*: field},
        cfg.k_od_id_field: field}`` of the GIS layers.
    """
    name: str
    network: Network = None
    demand: Demand = None
    speed_curves: SpeedCurves = None
    flow_density: FlowDensityCurves = None
    manual_paths: pd.DataFrame = None
    stop_and_go: pd.DataFrame = None
    settings: cfg.Settings = field(default_factory=cfg.Settings)
    sources: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.demand is None:
            self.demand = Demand(None, pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))

    def load_sources(self, root='.'):
        """(Re)build the network and the OD nodes from the layers in ``sources`` (paths relative to ``root``)."""
        path = lambda key: str(Path(root) / self.sources[key])
        if not self.sources.get(cfg.k_network) or not self.sources.get(cfg.k_od_nodes):
            raise InputDataError(f'Scenario {self.name}: the network and OD-node layers are not defined.')
        od_nodes = Demand.od_nodes_from_layer(read_layer(path(cfg.k_od_nodes)),
                                              self.sources.get(cfg.k_od_id_field, cfg.OD_ID_FIELD))
        self.network = Network.from_layer(read_layer(path(cfg.k_network)), od_nodes, self.sources.get(cfg.k_fields),
                                          self.settings.node_tolerance)
        self.demand.od_nodes = od_nodes
        return self.network

    def route_choice(self):
        """:class:`~q_dyna_flow.engine.routes.Routes` of the demand."""
        if self.network is None:
            self.load_sources()
        return Routes.compute(self.network, self.demand, self.speed_curves, self.settings.split_coefficients,
                              self.manual_paths)

    def run(self, dynamic=True):
        """Route choice then, if ``dynamic``, dynamic assignment; returns :class:`Results`."""
        results = Results(self, self.route_choice())
        if dynamic:
            results.run_dynamic()
        return results

    # # Storage --------------------------------------------------------------------------------------
    def save(self, folder, root=None):
        """Write the scenario in ``folder``; layer paths are stored relative to ``root`` when possible."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        sources = dict(self.sources)
        for key in (cfg.k_network, cfg.k_od_nodes):
            if sources.get(key) and root is not None:
                path, bar, layer = sources[key].partition('|')
                try:
                    path = Path(path).resolve().relative_to(Path(root).resolve())
                except ValueError:
                    path = Path(path).resolve()
                sources[key] = f'{path.as_posix()}{bar}{layer}'
        settings = {k: list(v) if isinstance(v, tuple) else v for k, v in asdict(self.settings).items()}
        (folder / cfg.SCENARIO_FILE).write_text(json.dumps(
            {cfg.k_name: self.name, cfg.k_settings: settings, **sources}, indent=2), encoding='utf-8')
        tables = {cfg.SPEED_CURVES_FILE: self.speed_curves.table if self.speed_curves is not None else None,
                  cfg.STOP_AND_GO_FILE: self.stop_and_go}
        if self.demand is not None:
            tables.update({cfg.MATRIX_FILE: self.demand.matrix, cfg.PROFILES_FILE: self.demand.profiles,
                           cfg.PROFILE_IDS_FILE: self.demand.profile_ids})
        if self.manual_paths is not None:
            tables[cfg.MANUAL_PATHS_FILE] = self.manual_paths.assign(
                **{cfg.f_via: self.manual_paths[cfg.f_via].map(lambda via: json.dumps([list(p) for p in via]))})
        if self.flow_density is not None:
            tables.update({cfg.FLOW_DENSITY_FILE.format(t): table for t, table in self.flow_density.tables.items()})
        for old in folder.glob(cfg.FLOW_DENSITY_FILE.format('*')):
            old.unlink()
        for name, table in tables.items():
            if table is not None and not table.empty:
                table.to_csv(folder / name, index=name not in (cfg.MANUAL_PATHS_FILE, cfg.STOP_AND_GO_FILE))
            elif (folder / name).exists():
                (folder / name).unlink()

    @classmethod
    def load(cls, folder, root=None, build_network=True):
        """Scenario saved with :meth:`save` (layers read now if ``build_network``)."""
        folder = Path(folder)
        data = json.loads((folder / cfg.SCENARIO_FILE).read_text(encoding='utf-8'))
        read = lambda name, **options: pd.read_csv(folder / name, **options) if (folder / name).is_file() else None
        grid = lambda name, index_type, column_type: _typed(read(name, index_col=0), index_type, column_type)
        manual = read(cfg.MANUAL_PATHS_FILE)
        if manual is not None:
            manual[cfg.f_via] = manual[cfg.f_via].map(lambda text: [tuple(p) for p in json.loads(text)])
        flow_density = {int(p.stem.rsplit('_', 1)[1]): grid(p.name, float, float)
                        for p in folder.glob(cfg.FLOW_DENSITY_FILE.format('*'))}
        speed_curves = grid(cfg.SPEED_CURVES_FILE, float, int)
        settings = {k: tuple(v) if isinstance(v, list) else v for k, v in data.get(cfg.k_settings, {}).items()}
        scenario = cls(name=data[cfg.k_name],
                       demand=Demand(None, grid(cfg.MATRIX_FILE, int, int) if (folder / cfg.MATRIX_FILE).is_file()
                                     else pd.DataFrame(), grid(cfg.PROFILES_FILE, int, float)
                                     if (folder / cfg.PROFILES_FILE).is_file() else pd.DataFrame([[1.0]], columns=[0.0]),
                                     grid(cfg.PROFILE_IDS_FILE, int, int)),
                       speed_curves=SpeedCurves(speed_curves) if speed_curves is not None else None,
                       flow_density=FlowDensityCurves(flow_density) if flow_density else None,
                       manual_paths=manual, stop_and_go=read(cfg.STOP_AND_GO_FILE),
                       settings=cfg.Settings(**settings),
                       sources={k: data[k] for k in (cfg.k_network, cfg.k_od_nodes, cfg.k_fields, cfg.k_od_id_field)
                                if k in data})
        if build_network and scenario.sources.get(cfg.k_network):
            scenario.load_sources(root or folder)
        return scenario


def _typed(table, index_type, column_type):
    if table is None:
        return None
    table.index = table.index.astype(index_type)
    table.columns = table.columns.astype(float).astype(column_type)
    return table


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
        """Network indicators: static assignment, then dynamic ones once run (see
        :meth:`~q_dyna_flow.engine.simulation.DynamicResult.summary`)."""
        paths, sections = self.routes.paths, self.routes.network.sections
        summary = {'paths': len(paths), 'people': (paths[cfg.f_demand] * paths[cfg.f_share]).sum(),
                   'static_max': sections.loc[~self.routes.network.is_boundary(), cfg.f_static].max()}
        return {**summary, **(self.dynamic.summary() if self.dynamic is not None else {})}

    def cells_layer(self):
        """Cells with their indicators."""
        return self.cells.cells.join(self.dynamic.cell_indicators()).rename_axis(cfg.f_cell).reset_index()

    def to_geopackage(self, path, dynamic_layer=True):
        """Layers ``sections``, ``routes`` and, after the dynamic assignment, ``cells`` and ``dynamic``."""
        layers = {cfg.l_sections: self.routes.network.sections, cfg.l_routes: self.routes.to_layer()}
        if self.dynamic is not None:
            layers[cfg.l_cells] = self.cells_layer()
            if dynamic_layer:
                layers[cfg.l_dynamic] = self.dynamic.to_layer()
        Path(path).unlink(missing_ok=True)          # no layer left from a previous run
        for name, layer in layers.items():
            layer.to_file(path, layer=name, driver='GPKG', mode='w')
        return path
