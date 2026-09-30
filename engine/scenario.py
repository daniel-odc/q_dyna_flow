"""
A scenario: inputs, settings, and the chain route choice -> dynamic assignment -> outputs.

Typical use::

    from q_dyna_flow.engine import Scenario

    scenario = Scenario.from_legacy_folder("my_project/sense_scenarios/sc_01")
    route_choice, dynamic = scenario.run()          # also writes the outputs

:meth:`Scenario.from_legacy_folder` reads the ``ARG_SP.arg`` / ``ARG_MESO.arg`` files of a
SENSE scenario. Absolute paths stored in these files often point to old locations: every file
is also searched by name in the scenario folder and in the given search folders. When a legacy
csv export of a layer sits next to its shapefile, the shapefile is read (it is the source of
truth, the csv was regenerated from it before each run).
"""
import logging
from dataclasses import dataclass, field
from pathlib import Path as FilePath

import numpy as np

from ._numeric import fmt, legacy_float, seconds_to_hhmmss
from .analysis import PeakAnalysis
from .cells import CellNetwork
from .curves import SpeedDensityCurves
from .demand import offset_profiles_with_walk_time
from .exceptions import InputDataError, UTurnError
from .io import legacy_inputs as li
from .io import legacy_outputs as lo
from .route_choice import RouteChoice
from .settings import AssignmentMethod, DynamicSettings, FieldMap, RouteChoiceSettings, DEFAULT_LOS_STEPS
from .simulation import DynamicAssignment
from .stop_and_go import StopAndGo

log = logging.getLogger(__name__)

GIS_EXTENSIONS = (".shp", ".gpkg", ".geojson")
DEFAULT_OUTPUTS = {
    "network": "networkAfterSP.csv", "paths": "pathsListFile.csv", "routes": "routes_visualisation.csv",
    "peak": "network_final_peakHour.csv", "dynamic": "network_final_dynamic.csv",
    "summary": "output_Summary_MESO.txt",
}


@dataclass
class ScenarioFiles:
    """Input files of a scenario (``None`` when not used)."""
    network: FilePath = None
    od_nodes: FilePath = None
    od_matrix: FilePath = None
    od_profiles: FilePath = None
    demand_profiles: FilePath = None
    speed_density_curves: FilePath = None
    flow_density_curves: FilePath = None
    manual_paths: FilePath = None
    stop_and_go: FilePath = None


@dataclass
class DynamicOutcome:
    """Everything produced by the dynamic assignment of a scenario."""
    result: object
    analysis: object
    cells: object
    network: object
    paths: list
    dx: float
    max_speed: float
    undersized_sections: int
    warnings: list = field(default_factory=list)


def _find_file(text, base_dirs, search_dirs, prefer_gis=False):
    """Resolve a file referenced in an ARG file (see module docstring)."""
    if not text:
        return None
    name = text.replace("\\", "/").split("/")[-1]
    candidates = [FilePath(text)] + [FilePath(d) / name for d in base_dirs]
    found = next((c for c in candidates if c.is_file()), None)
    if found is None:
        lowered, stem = name.lower(), FilePath(name).stem.lower()
        for directory in search_dirs:
            hits = [c for c in FilePath(directory).rglob("*") if c.is_file() and
                    (c.name.lower() == lowered or (prefer_gis and c.stem.lower() == stem
                                                   and c.suffix.lower() in GIS_EXTENSIONS))]
            hits.sort(key=lambda c: c.suffix.lower() not in GIS_EXTENSIONS)
            if hits:
                found = hits[0]
                break
    if found is not None and prefer_gis and found.suffix.lower() == ".csv":
        for extension in GIS_EXTENSIONS:
            gis = found.with_suffix(extension)
            if gis.is_file():
                return gis
    return found


class Scenario:
    """Inputs, settings and outputs of a Q Dyna Flow run."""

    def __init__(self, files, fields=None, route_settings=None, dynamic_settings=None, output_dir=None,
                 output_names=None, check_initial_population=True, stop_and_go_referenced=False,
                 method_label=None, update_manual_paths_file=False):
        self.files = files
        self.fields = fields or FieldMap()
        self.route_settings = route_settings or RouteChoiceSettings()
        self.dynamic_settings = dynamic_settings or DynamicSettings()
        self.output_dir = FilePath(output_dir) if output_dir else None
        self.output_names = dict(DEFAULT_OUTPUTS, **(output_names or {}))
        self.check_initial_population = check_initial_population
        self.stop_and_go_referenced = stop_and_go_referenced
        self.method_label = method_label or self.dynamic_settings.method.value
        self.update_manual_paths_file = update_manual_paths_file
        self._arg = {}

    # ------------------------------------------------------------------ construction
    @classmethod
    def from_legacy_folder(cls, scenario_dir, search_dirs=(), output_dir=None, legacy=True):
        """Scenario defined by ``<scenario_dir>/inputs/ARG_SP.arg`` and ``ARG_MESO.arg``."""
        scenario_dir = FilePath(scenario_dir)
        inputs = scenario_dir / "inputs"
        arg_sp, arg_meso = li.ArgFile(inputs / "ARG_SP.arg"), li.ArgFile(inputs / "ARG_MESO.arg")
        bases = [inputs, scenario_dir]
        searches = [scenario_dir] + [FilePath(d) for d in search_dirs]

        def find(arg, key, gis=False):
            value = arg.text(key)
            return _find_file(value, bases, searches, gis) if value not in (None, "#N/A") else None

        files = ScenarioFiles(
            network=find(arg_sp, "network_file", True), od_nodes=find(arg_sp, "ODnodes_file", True),
            od_matrix=find(arg_sp, "OD_matrix_file"), od_profiles=find(arg_sp, "OD_profileID_file"),
            demand_profiles=find(arg_meso, "demand_profile"),
            speed_density_curves=find(arg_sp, "speedDensityCurves_file"),
            flow_density_curves=find(arg_meso, "flowDensityCurves_file"),
            manual_paths=find(arg_sp, "manual_paths_file"), stop_and_go=find(arg_meso, "stopAndGo_file"))
        for name in ("network", "od_nodes", "od_matrix"):
            if getattr(files, name) is None:
                raise InputDataError(f"Input '{name}' of scenario {scenario_dir} not found.")

        fields = FieldMap.from_arg({**arg_meso, **arg_sp})
        coefficients = tuple(legacy_float(v) for v in (arg_sp.text("pathsSplit_coeff") or "1").split(",") if v)
        route_settings = RouteChoiceSettings(split_coefficients=coefficients or (1.0,), legacy=legacy)

        time_step = arg_meso.text("timeStep")
        mesh = arg_meso.text("sizeOfMesh")
        if time_step not in (None, "#N/A"):
            time_step = legacy_float(time_step)
            if time_step < 1:
                raise InputDataError(f"{time_step} is too small a time resolution (1 s minimum).")
        elif mesh not in (None, "#N/A"):
            time_step = None
        else:
            raise InputDataError("Neither the time resolution (timeStep) nor the mesh size is defined.")
        method_label = arg_meso.text("assignmentMethod", "Constant speed")
        los_text = arg_meso.text("LoS_densitySteps")
        los = tuple(legacy_float(v) for v in los_text.split(",")) if los_text else DEFAULT_LOS_STEPS
        clear = arg_meso.text("clearTimeStep", "")
        date = arg_meso.text("date_simulation")
        dynamic_settings = DynamicSettings(
            simulation_time=legacy_float(arg_meso.text("simulation_time", "3600")),
            time_step=time_step if time_step else 1.0,
            method=AssignmentMethod.parse(method_label),
            los_density_steps=los,
            export_time_step=float(int(legacy_float(arg_meso.text("exportTimeStep", "0")))),
            clear_time_category=int(legacy_float(clear)) if clear and clear.replace(".", "").isdigit() else 1,
            date="" if date in (None, "#N/A") else date + " ",
            smooth_profiles=arg_meso.text("smoothProfile") == "yes",
            offset_walk_time=arg_meso.text("offsetWalkTime") == "yes",
            legacy=legacy)
        output_names = {}
        for key, arg, arg_key in (("network", arg_sp, "network_ShortestPathOutput"),
                                  ("paths", arg_sp, "PathsFileOutput"),
                                  ("routes", arg_sp, "file_routeVisualisation"),
                                  ("peak", arg_meso, "nameNetworkMesoOutput_peakHour"),
                                  ("dynamic", arg_meso, "nameNetworkMesoOutput_dynamic_complete"),
                                  ("summary", arg_meso, "file_outputSummary_MESO")):
            value = arg.text(arg_key)
            if value is not None and value != "#N/A":
                output_names[key] = value.replace("\\", "/").split("/")[-1] if value else ""
        scenario = cls(files, fields, route_settings, dynamic_settings,
                       output_dir or scenario_dir / "outputs", output_names,
                       check_initial_population="initialPop" in arg_meso,
                       stop_and_go_referenced="stopAndGo_file" in arg_meso,
                       method_label=method_label)
        scenario._arg = {"sp": arg_sp, "meso": arg_meso, "mesh": mesh}
        return scenario

    # ------------------------------------------------------------------ route choice
    def load_network(self):
        return li.read_network(self.files.network, self.fields, self.route_settings.legacy)

    def run_route_choice(self, write=True):
        """Load the inputs, run the route choice and (optionally) write its outputs."""
        network = self.load_network()
        od_nodes = li.read_od_nodes(self.files.od_nodes, self.fields.od_id)
        matrix = li.read_od_matrix(self.files.od_matrix, self.files.od_profiles, od_nodes)
        curves = (li.read_speed_density_curves(self.files.speed_density_curves)
                  if self.files.speed_density_curves else SpeedDensityCurves.constant())
        manual = None
        if self.files.manual_paths:
            manual = li.read_manual_paths(self.files.manual_paths, od_nodes)
        route_choice = RouteChoice(network, od_nodes, matrix, curves, self.route_settings, manual)
        result = route_choice.run()
        if manual and self.update_manual_paths_file and manual.is_valid():
            li.write_manual_paths(self.files.manual_paths, manual, od_nodes)
        if write and self.output_dir:
            self.write_route_choice_outputs(result)
        if result.has_u_turn:
            raise UTurnError("A path has a U-turn (created by a manual path): fix the manual paths.")
        return result

    def write_route_choice_outputs(self, result, folder=None):
        folder = FilePath(folder or self.output_dir)
        folder.mkdir(parents=True, exist_ok=True)
        lo.write_paths_list(folder / self.output_names["paths"], result.paths)
        lo.write_network_after_route_choice(folder / self.output_names["network"], result.network, self.fields)
        lo.write_routes(folder / self.output_names["routes"], result.paths, result.network)

    # ------------------------------------------------------------------ dynamic assignment
    def run_dynamic(self, route_result=None, network=None, paths=None, write=True):
        """Run the dynamic assignment.

        Inputs are either a :class:`~q_dyna_flow.engine.route_choice.RouteChoiceResult`, or a
        network after route choice with its paths (e.g. read from legacy output files).
        """
        settings = self.dynamic_settings
        if route_result is not None:
            network, paths = route_result.for_dynamic(settings.legacy)
        warnings = []
        network.static_population = np.zeros(network.n)
        for path in paths:
            for section in path.sections:
                network.static_population[section] += path.demand * path.share

        max_speed = float(network.free_speed.max())
        mesh = self._arg.get("mesh")
        if self._arg and self._arg["meso"].text("timeStep") in (None, "#N/A") and mesh:
            settings = settings.with_changes(time_step=legacy_float(mesh) / max_speed)
            self.dynamic_settings = settings
        dt, n_steps = settings.time_step, settings.n_time_steps
        dx = max_speed * dt

        profiles = li.read_demand_profiles(self.files.demand_profiles)
        used = sorted({p.profile_id for p in paths})
        profiles.check_used(used)
        last_entry = profiles.last_entry_time(used)
        if last_entry > settings.simulation_time:
            raise InputDataError("The last entry time of the demand profiles is after the end of the simulation: "
                                 "increase the simulation time.")
        split = profiles.split(dt, n_steps, settings.smooth_profiles)
        profile_index = None
        if settings.offset_walk_time:
            split, last_entry = offset_profiles_with_walk_time(split, paths, dt)
            profile_index = np.arange(len(paths))
        if self.check_initial_population:
            used_sections = {s for p in paths for s in p.sections}
            for s in np.flatnonzero(network.initial_population > 0.01):
                if s not in used_sections:
                    warnings.append(f"CAUTION! Section {s} (in networkAfterSP) has "
                                    f"{fmt(network.initial_population[s])} initial population but no path through. "
                                    "Population won't move!")
        flow_density = None
        if settings.method == AssignmentMethod.SPEED_FUNCTION_OF_DENSITY and self.files.flow_density_curves:
            flow_density = li.read_flow_density_table(self.files.flow_density_curves, settings.flow_density_accuracy)

        cells = CellNetwork(network, paths, dt, settings.boundary_type)
        stop_go = None
        if self.files.stop_and_go:
            rules = li.read_stop_and_go(self.files.stop_and_go, dt, settings.legacy)
            stop_go = rules.factors(cells.name, dt, n_steps)
        stop_go_active = (self.stop_and_go_referenced if settings.legacy else stop_go is not None)
        solver = DynamicAssignment(cells, split, settings, last_entry, flow_density,
                                   stop_go if stop_go is not None else StopAndGo().factors(cells.name, dt, n_steps),
                                   stop_and_go_active=stop_go_active, path_profile_index=profile_index)
        result = solver.run()
        analysis = PeakAnalysis.compute(result, network.static_population, settings.los_density_steps,
                                        settings.boundary_type, settings.legacy)
        warnings += self._rounded_lengths(paths, cells, dx)
        outcome = DynamicOutcome(result, analysis, cells, network, paths, dx, max_speed,
                                 len(cells.undersized_sections(dx)), warnings + result.warnings)
        if write and self.output_dir:
            self.write_dynamic_outputs(outcome)
        return outcome

    def run_dynamic_from_legacy_outputs(self, folder=None, write=True):
        """Dynamic assignment from ``networkAfterSP.csv`` / ``pathsListFile.csv`` of a previous run."""
        folder = FilePath(folder or self.output_dir)
        network = li.read_network(folder / self.output_names["network"], self.fields, self.dynamic_settings.legacy,
                                  after_route_choice=True)
        paths = li.read_paths_list(folder / self.output_names["paths"])
        return self.run_dynamic(network=network, paths=paths, write=write)

    def _rounded_lengths(self, paths, cells, dx):
        """Length of each path once split into cells, and the relative error on the GIS length."""
        warnings, legacy = [], self.dynamic_settings.legacy
        for index, (path, path_cells) in enumerate(zip(paths, cells.path_cells)):
            rounded = 0.0
            for k, c in enumerate(path_cells):
                step = dx if legacy else cells.length[c]
                if not cells.is_boundary[c]:
                    rounded += step
                elif 0 < k < len(path_cells) - 1:
                    rounded += step
                elif k == len(path_cells) - 1:
                    break
            path.rounded_length = rounded
            path.rounding_error = (rounded - path.length) / path.length if path.length else float("nan")
            if path.length and path.rounding_error > 0.05:
                warnings.append(f"Path {index} (OD {path.origin_id} to {path.destination_id}) has a rounded length "
                                f"that differs from the real length by {int(100 * path.rounding_error)}%. Consider "
                                "drawing longer sections to reduce rounding errors.")
        return warnings

    def summary_lines(self, outcome):
        """(label, value) lines of the legacy summary file."""
        settings, analysis, result = self.dynamic_settings, outcome.analysis, outcome.result
        arg = self._arg.get("meso", {})
        separator = ("***************************", "")
        lines = [("Assignment Method:", self.method_label),
                 ("max speed:", fmt(outcome.max_speed, 2) + "m/s"),
                 ("dt:", f"{fmt(settings.time_step, 2)} seconds ({seconds_to_hhmmss(settings.time_step)})"),
                 ("dx: ", fmt(outcome.dx, 1) + " metres"),
                 ("Profiles smoothed: ", arg.get("smoothProfile", "#N/A") if arg else
                  ("yes" if settings.smooth_profiles else "no")),
                 ("Walk time taken into account to offset departure profiles: ",
                  "YES" if settings.offset_walk_time else "NO"),
                 ("Stop and go file: ", arg.get("stopAndGo_file", "#N/A") if arg else str(self.files.stop_and_go or "")),
                 ("Flow density relationship file: ", arg.get("flowDensityCurves_file", "#N/A") if arg else
                  str(self.files.flow_density_curves or ""))]
        if outcome.undersized_sections:
            lines.append(("WARNING: ", f"{outcome.undersized_sections} sections are undersized regarding dx length. "
                                       "Might lead to approximation errors"))
        lines += [("Last entry time:", seconds_to_hhmmss(result.last_entry_time)), separator,
                  ("PEAK TIME:", seconds_to_hhmmss(analysis.peak_time)), separator, separator,
                  ("CLERANCE TIME:", seconds_to_hhmmss(result.clearance_time)), separator]
        lines += [(f"TIME SPENT AT LoS {label}:", seconds_to_hhmmss(value))
                  for label, value in analysis.network_weighted_time_at_los.items()]
        lines += [separator, ("TIME IN QUEUE: ", seconds_to_hhmmss(analysis.network_time_in_queue)),
                  ("MAX NUMBER OF PEOPLE QUEUING AT THE SAME TIME:", fmt(analysis.network_max_queue, 0))]
        return lines

    def write_dynamic_outputs(self, outcome, folder=None):
        folder = FilePath(folder or self.output_dir)
        folder.mkdir(parents=True, exist_ok=True)
        settings, names = self.dynamic_settings, self.output_names
        lo.write_paths_list(folder / names["paths"], outcome.paths)
        lo.write_routes(folder / names["routes"], outcome.paths, outcome.network)
        if names.get("peak"):
            lo.write_peak(folder / names["peak"], outcome.cells, outcome.analysis, settings.time_step, self.fields,
                          settings.clear_time_category)
        if names.get("dynamic"):
            lo.write_dynamic(folder / names["dynamic"], outcome.result, settings.export_time_step, settings.date)
        if names.get("summary"):
            lo.write_summary(folder / names["summary"], self.summary_lines(outcome))
            if outcome.warnings:
                summary = names["summary"]
                stem = summary.rsplit(".", 1)
                warning_name = f"{stem[0]}_WARNINGS.{stem[1]}" if len(stem) == 2 else summary + "_WARNINGS"
                lo.write_warnings(folder / warning_name, outcome.warnings)

    def write_geopackage(self, route_result, outcome=None, path=None, crs=None):
        """Write the results as a GeoPackage (sections, routes, cells and dynamic table)."""
        from .io import gis
        path = FilePath(path or self.output_dir / "results.gpkg")
        crs = crs or route_result.network.crs
        if path.exists():
            path.unlink()
        layers = {"sections": gis.network_frame(route_result.network, crs),
                  "routes": gis.routes_frame(route_result.paths, route_result.network, crs)}
        if outcome is not None:
            layers["cells"] = gis.cells_frame(outcome.cells, outcome.analysis, crs)
            layers["dynamic"] = gis.dynamic_frame(outcome.result)
        gis.write_geopackage(path, layers)
        return path

    # ------------------------------------------------------------------ everything
    def run(self, write=True):
        """Route choice then dynamic assignment; returns both results."""
        route_result = self.run_route_choice(write=write)
        return route_result, self.run_dynamic(route_result, write=write)


__all__ = ["Scenario", "ScenarioFiles", "DynamicOutcome"]
