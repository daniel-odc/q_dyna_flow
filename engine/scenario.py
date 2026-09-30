"""
A scenario (inputs + settings) and its results.

    scenario = Scenario(sections, od_nodes, matrix, profiles)      # or read_sense_scenario(folder)
    results = scenario.run()
    results.summary                                                 # network indicators
    results.to_geopackage("results.gpkg")
"""
import logging
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

from . import analysis
from .cells import Entries, build_cells
from .curves import FlowDensity
from .demand import offset_by_walk_time, split_profiles
from .network import add_nodes
from .routing import route_choice
from .settings import InputDataError, Settings
from .simulation import simulate, stop_and_go_factors

log = logging.getLogger(__name__)


@dataclass
class Scenario:
    """Inputs of a run.

    :param sections: standardised sections (:func:`~q_dyna_flow.engine.network.read_sections`).
    :param od_nodes: OD nodes (:func:`~q_dyna_flow.engine.network.read_od_nodes`).
    :param matrix: demand, index = origin ids, columns = destination ids.
    :param profiles: demand profiles, one row per profile, columns = interval start times (minutes).
    :param profile_ids: profile number of each OD pair (same layout as ``matrix``, default 0).
    :param speed_curves: speed/density curves of the route choice (index density, columns types).
    :param flow_density: ``{type: DataFrame}`` flow/density curves (index density, columns direction share).
    :param manual_paths: DataFrame ``origin, destination, share, profile, via`` (list of (x, y)).
    :param stop_and_go: DataFrame ``name, start, end, stop, go`` (seconds).
    """
    sections: gpd.GeoDataFrame
    od_nodes: gpd.GeoDataFrame
    matrix: pd.DataFrame
    profiles: pd.DataFrame
    profile_ids: pd.DataFrame = None
    speed_curves: pd.DataFrame = None
    flow_density: dict = None
    manual_paths: pd.DataFrame = None
    stop_and_go: pd.DataFrame = None
    settings: Settings = field(default_factory=Settings)

    def run_route_choice(self):
        """Sections (with nodes and static assignment) and paths."""
        s = self.settings
        sections = self.sections.copy()
        node_xy = add_nodes(sections, self.od_nodes, s.node_tolerance)
        paths = route_choice(sections, len(node_xy), self.od_nodes["id"].tolist(), self.matrix, self.profile_ids,
                             self.speed_curves, s.split_coefficients, self.manual_paths, node_xy, s.boundary_type)
        return Results(self, sections, paths)

    def run(self, dynamic=True):
        """Route choice then (optionally) dynamic assignment."""
        results = self.run_route_choice()
        if dynamic:
            results.run_dynamic()
        return results


@dataclass
class Results:
    """Results of a :class:`Scenario`: route choice, then dynamic assignment once run."""
    scenario: Scenario
    sections: gpd.GeoDataFrame
    paths: pd.DataFrame
    cells: gpd.GeoDataFrame = None
    dynamic: object = None

    def run_dynamic(self):
        s, scenario, paths = self.scenario.settings, self.scenario, self.paths
        if paths["profile"].max() >= len(scenario.profiles):
            raise InputDataError(f"Profile {paths['profile'].max()} is not in the profile list.")
        profiles = split_profiles(scenario.profiles, s.time_step, s.n_steps, s.smooth_profiles)[paths["profile"]]
        if s.offset_walk_time:
            profiles = offset_by_walk_time(profiles, paths["travel_time"].to_numpy(), s.time_step)
        self.cells = build_cells(self.sections, paths, s.time_step, s.boundary_type)
        entries = Entries.build(self.cells, paths)
        flow_density = FlowDensity(scenario.flow_density) if s.density_dependent and scenario.flow_density else None
        stop_and_go = stop_and_go_factors(self.cells, scenario.stop_and_go, s.time_step, s.n_steps)
        self.dynamic = simulate(self.cells, entries, (paths["demand"] * paths["share"]).to_numpy(), profiles, s,
                                flow_density, stop_and_go)
        self.cells = self.cells.join(analysis.cell_indicators(self.dynamic, s.los_steps))
        log.info("Clearance time: %.0f s", self.dynamic.clearance_time)
        return self.dynamic

    @property
    def summary(self):
        """Network indicators (see :func:`~q_dyna_flow.engine.analysis.network_indicators`)."""
        return analysis.network_indicators(self.dynamic, self.scenario.settings.los_steps)

    def routes(self):
        """GeoDataFrame with one line per path."""
        geometry = self.sections.geometry.to_numpy()
        lines = [shapely.line_merge(shapely.MultiLineString(
            [geometry[s] if d == 1 else geometry[s].reverse() for s, d in zip(p.sections, p.directions)]))
            for p in self.paths.itertuples()]
        return gpd.GeoDataFrame(self.paths.drop(columns=["nodes", "sections", "directions"]),
                                geometry=lines, crs=self.sections.crs)

    def dynamic_layer(self, start="2000-01-01"):
        """Cells at every time step with people or flows, with a ``time`` field (QGIS temporal controller)."""
        result = self.dynamic
        population, flow = result.population, result.flow
        steps, cells = np.nonzero((population.sum(axis=2) > 1e-3) | (flow.sum(axis=2) > 1e-3))
        return gpd.GeoDataFrame({
            "cell": cells, "time": pd.Timestamp(start) + pd.to_timedelta(steps * result.time_step, unit="s"),
            "population": population[steps, cells].sum(axis=1), "population_d1": population[steps, cells, 0],
            "population_d2": population[steps, cells, 1], "density": result.density[steps, cells],
            "flow_rate_d1": result.flow_rate[steps, cells, 0], "flow_rate_d2": result.flow_rate[steps, cells, 1],
            "speed_d1": result.speed[steps, cells, 0], "speed_d2": result.speed[steps, cells, 1],
            "queue": result.queue[steps, cells]}, geometry=self.cells.geometry.to_numpy()[cells], crs=self.cells.crs)

    def to_geopackage(self, path, dynamic_layer=True):
        """Write ``sections``, ``routes`` and, after the dynamic assignment, ``cells`` and ``dynamic``."""
        layers = {"sections": self.sections, "routes": self.routes()}
        if self.dynamic is not None:
            layers["cells"] = self.cells
            if dynamic_layer:
                layers["dynamic"] = self.dynamic_layer()
        for name, layer in layers.items():
            layer.to_file(path, layer=name, driver="GPKG", mode="w")
        return path
