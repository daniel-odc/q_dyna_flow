"""
A scenario (network, demand, behaviour and settings) and its results.

A scenario is saved in a folder: ``cfg.SCENARIO_FILE`` (name, type, settings, layer file names) and one csv
file per table (OD matrix, profiles, curves, manual paths, stop and go).
"""
import copy
import hashlib
import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from . import config as cfg
from .cells import CellNetwork
from .curves import FlowDensityCurves, SpeedCurves, cars_columns_to_tables, cars_tables_to_columns
from .demand import Demand
from .errors import InputDataError, SimulationTimeTooShortError
from . import link_types, od_files
from .network import Network, check_crs, read_layer
from .routes import Routes
from .simulation import Simulation
from . import time_settings
from .timing import timed
from .translation import tr
from . import units
from ..modules.stop_and_go.model import StopAndGo           # [stop and go]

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
    :param sources: ``{cfg.k_network: file, cfg.k_od_nodes: file, cfg.k_fields: {cfg.f_*: field},
        cfg.k_od_id_field: field}`` of the GIS layers; files named in the project layers folder.
    :param type: one of ``cfg.SCENARIO_TYPES`` (sets the standard flow rates, curves...).
    :param link_defaults: ``{link type: {cfg.f_*: value}}`` default values of the section fields by link type, in the
        units of the scenario type (default: ``link_types.default_values`` of the type).
    :param profile_options: duration and time step of the demand profiles, with their units (``cfg.PROFILE_OPTIONS``;
        None: derived from the profiles, see :func:`~q_dyna_flow.engine.profiles.options_of`).
    :param layers_folder, crs: layers folder and CRS of the project (not saved, set by the project): defaults of
        :meth:`load_sources`.
    """
    name: str
    type: str = cfg.SCENARIO_TYPES[0]
    network: Network = None
    demand: Demand = None
    speed_curves: SpeedCurves = None
    flow_density: FlowDensityCurves = None
    manual_paths: pd.DataFrame = None
    stop_and_go: pd.DataFrame = None
    settings: cfg.Settings = None
    sources: dict = field(default_factory=dict)
    link_defaults: dict = None
    profile_options: dict = None
    stop_and_go_plan: StopAndGo = field(default_factory=StopAndGo)      # [stop and go] cycles and phasing
    layers_folder: Path = field(default=None, repr=False)
    crs: str = field(default='', repr=False)
    _stamp: tuple = field(default=None, repr=False, compare=False)        # of the sources when the network was built
    _inputs_stamp: tuple = field(default=None, repr=False, compare=False)  # of the input files when read or written

    def __post_init__(self):
        if self.type not in cfg.SCENARIO_TYPES:
            raise InputDataError(tr('Unknown scenario type "{type}" (types: {types}).').format(
                type=self.type, types=', '.join(cfg.SCENARIO_TYPES)))
        if self.settings is None:
            self.settings = cfg.Settings.for_type(self.type, auto_simulation_time=True, auto_time_step=True,
                                                  video_dots=True)       # (a new scenario: dots in the video)
        if self.link_defaults is None:
            self.link_defaults = link_types.default_values(self.type)
        if self.demand is None:
            self.demand = Demand(None, pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))
        if self.network is not None and self.has_sources:       # given with its sources (e.g. read from other files,
            self._stamp = self._sources_stamp()                 # converted): not read again until the files change

    @property
    def has_sources(self):
        """The network and the OD-node layers are defined (else the network of the scenario is the one given)"""
        return bool(self.sources.get(cfg.k_network) and self.sources.get(cfg.k_od_nodes))

    @staticmethod
    def _layer_files(path):
        """Files making a layer, whatever its format: the file, its companions (``cfg.SOURCE_SUFFIXES``: write-ahead log
        of a GeoPackage; ``SOURCE_EXTENSIONS``: the .shx, .dbf, .prj... of a shapefile) or, for a directory (file
        geodatabase), every file it holds"""
        files = {path} | {path.with_name(path.name + suffix) for suffix in cfg.SOURCE_SUFFIXES}
        files |= {path.with_suffix(extension) for extension in cfg.SOURCE_EXTENSIONS}
        if path.is_dir():
            files |= {p for p in path.rglob('*') if p.is_file()}
        return sorted(files)

    def _sources_stamp(self, layers_folder=None):
        """What the network was built from: the files of the two layers (modification time and size) and the settings
        shaping it"""
        folder = Path(layers_folder or self.layers_folder or '.')
        files = []
        for key in (cfg.k_network, cfg.k_od_nodes):
            for candidate in self._layer_files(folder / self.sources.get(key, '').partition('|')[0]):
                try:
                    stat = candidate.stat()
                    files.append((str(candidate), stat.st_mtime_ns, stat.st_size))
                except OSError:                     # not there (yet)
                    files.append((str(candidate), None, None))
        s = self.settings
        return (tuple(files), s.node_tolerance, s.vehicle_length, self.type, repr(self.sources.get(cfg.k_fields)),
                self.sources.get(cfg.k_od_id_field))

    def sources_changed(self):
        """The layers (or the settings shaping the network) changed since the network was built (or it was not)"""
        return self.network is None or self._stamp != self._sources_stamp()

    def refresh_sources(self):
        """Builds the network again if the layers changed (outside the plugin too): True if it was. Scenarios
        without sources keep their network. Reads the layers (PROJ): call it from the main thread."""
        if self.has_sources and self.sources_changed():
            self.load_sources()
            return True
        return False

    @staticmethod
    def _inputs_stamp_of(folder):
        """The input files of a scenario folder (scenario.json and the csv tables) as (name, modification time, size)"""
        folder = Path(folder)
        names = [*cfg.INPUT_FILES, *StopAndGo.FILES, *sorted(p.name for p in folder.glob(cfg.FLOW_DENSITY_FILE.format('*')))]
        stamp = []
        for name in names:
            try:
                stat = (folder / name).stat()
                stamp.append((name, stat.st_mtime_ns, stat.st_size))
            except OSError:                         # not there
                stamp.append((name, None, None))
        return tuple(stamp)

    # Settings that are not inputs of a run (changing them does not make the results out of date)
    NOT_RUN_SETTINGS = ('save_routes', 'video_speed', 'video_start_time', 'video_label_position', 'video_dots')

    def inputs_fingerprint(self, folder):
        """What the results depend on, to see later if they are out of date: the hash of the content of each input file of
        the scenario folder (scenario.json without the settings that are not inputs of a run) and the state of the
        network and OD-node layers (modification time and size of the file, size of its pending changes (`-wal`))"""
        folder = Path(folder)
        names = [*cfg.INPUT_FILES, *StopAndGo.FILES, *sorted(p.name for p in folder.glob(cfg.FLOW_DENSITY_FILE.format('*')))]
        files = {'od': od_files.content_hash(folder)}          # the records, not the bytes: CSV or Parquet
        for name in names:
            path = folder / name
            if name in (*cfg.MATRIX_FILES, *cfg.PROFILE_IDS_FILES) or not path.is_file():
                continue
            content = path.read_bytes()
            if name == cfg.SCENARIO_FILE:
                try:
                    data = json.loads(content.decode('utf-8'))
                    settings = data.get(cfg.k_settings, {})
                    for key in self.NOT_RUN_SETTINGS:
                        settings.pop(key, None)
                    for auto, key in (('auto_simulation_time', 'simulation_time'), ('auto_time_step', 'time_step')):
                        if settings.get(auto):                  # computed from the inputs, which are hashed too
                            settings.pop(key, None)
                    for key in (cfg.k_name, cfg.k_network, cfg.k_od_nodes):     # (the layers: their own state)
                        data.pop(key, None)
                    content = json.dumps(data, sort_keys=True).encode('utf-8')
                except ValueError:
                    pass
            files[name] = hashlib.sha1(content, usedforsecurity=False).hexdigest()   # change detection only
        layers = []
        if self.has_sources:
            for path, time, size in self._sources_stamp()[0]:
                if path.endswith('-shm'):                           # (opened by QGIS: no change)
                    continue
                layers.append([0, int(size or 0) if (size or 0) > 32 else 0] if path.endswith('-wal')
                              else [time, size])                  # (not the names: the files follow a renamed scenario)
        return {'files': files, 'layers': layers}

    def last_input_change(self, folder):
        """Modification time (ns) of the latest changed input: the files of the scenario folder and those of its network
        and OD-node layers (0 if none)"""
        times = [time for _, time, _ in self._inputs_stamp_of(folder) if time]
        if self.has_sources:
            times += [time for path, time, _ in self._sources_stamp()[0] if time and not path.endswith('-shm')]
        return max(times, default=0)

    def inputs_changed(self, folder):
        """The input files of the scenario folder changed since they were read or written (outside the plugin)"""
        folder = Path(folder)
        return (self._inputs_stamp is not None and (folder / cfg.SCENARIO_FILE).is_file()
                and self._inputs_stamp != self._inputs_stamp_of(folder))

    def refresh_inputs(self, folder):
        """Reads the input files of the scenario folder again if they changed outside the plugin (the OD matrix, OD
        profiles, profiles, curves, manual paths, stop and go and scenario.json: settings, defaults, layers): True if
        they did. The network and the OD nodes are kept (the layers are watched by :meth:`refresh_sources`). A scenario
        never read or written keeps what it holds.
        :raise InputDataError: files that cannot be read"""
        folder = Path(folder)
        if not self.inputs_changed(folder):
            return False
        try:
            fresh = Scenario.load(folder, build_network=False)
        except (OSError, ValueError, KeyError) as error:             # incl. unreadable json and csv
            raise InputDataError(tr('Scenario {name}: input files not read: {error}').format(
                name=self.name, error=error)) from error
        for attribute in ('speed_curves', 'flow_density', 'manual_paths', 'stop_and_go', 'stop_and_go_plan', 'settings',
                          'link_defaults', 'profile_options', 'sources'):
            setattr(self, attribute, getattr(fresh, attribute))
        self.demand.matrix = fresh.demand.matrix
        self.demand.profiles = fresh.demand.profiles
        self.demand.profile_ids = fresh.demand.profile_ids
        self.demand.fit_to_nodes()                                  # every OD node is an origin and a destination
        self._inputs_stamp = fresh._inputs_stamp
        return True

    def load_sources(self, layers_folder=None, crs=None):
        """(Re)build the network and the OD nodes from the layers in ``sources`` (files in ``layers_folder``),
        checking that they share the project CRS ``crs`` (see :func:`~q_dyna_flow.engine.network.check_crs`).
        Defaults: the layers folder and CRS of the project of the scenario."""
        layers_folder = layers_folder or self.layers_folder or '.'
        crs = self.crs if crs is None else crs
        if not self.has_sources:
            raise InputDataError(tr('Scenario {name}: the network and OD-node layers are not defined.').format(
                name=self.name))
        stamp = self._sources_stamp(layers_folder)
        layers = {self.sources[key]: read_layer(Path(layers_folder) / self.sources[key], fid=key == cfg.k_network)
                  for key in (cfg.k_network, cfg.k_od_nodes)}
        check_crs(layers, crs)
        od_nodes = Demand.od_nodes_from_layer(layers[self.sources[cfg.k_od_nodes]],
                                              self.sources.get(cfg.k_od_id_field) or cfg.f_od_id)
        self.network = Network.from_layer(layers[self.sources[cfg.k_network]], od_nodes,
                                          self.sources.get(cfg.k_fields), self.settings.node_tolerance,
                                          self.type, self.settings.vehicle_length)
        self.demand.od_nodes = od_nodes
        self._stamp = stamp
        return self.network

    def route_choice(self):
        """:class:`~q_dyna_flow.engine.routes.Routes` of the demand, on the current layers: the network is built again
        if they changed since (outside the plugin too). A run in a background thread must call
        :meth:`refresh_sources` from the main thread first (reading the layers calls PROJ)."""
        with timed(tr('route choice')):
            if not self.refresh_sources() and self.network is None:
                self.load_sources()                 # no sources: error
            s = self.settings
            return Routes.compute(self.network, self.demand, self.speed_curves, s.split_coefficients,
                                  self.manual_paths if s.use_forced_routes else None, algorithm=s.route_algorithm,
                                  by_distance=s.shortest_by == 'distance', max_paths=s.max_paths)

    def stop_and_go_rules(self):
        """[stop and go] The rules of the simulation: those of the plan (cycles and phasing, by ``stop_and_go_id``) and the
        older ones (by section name, e.g. from older files); None if there is none or if the setting ``use_stop_and_go`` is off"""
        if not self.settings.use_stop_and_go:
            return None
        rules = [table for table in (self.stop_and_go, self.stop_and_go_plan.rules()) if table is not None and len(table)]
        return pd.concat(rules, ignore_index=True) if rules else None

    def manual_routes(self):
        """Routes of the manual paths (``Routes.manual_routes``: ``(nodes, sections)`` per row, ``None`` without route),
        and the network they are on (built if needed); ([], None) without manual paths"""
        if self.manual_paths is None or self.manual_paths.empty:
            return [], None
        if not self.refresh_sources() and self.network is None:
            self.load_sources()
        node_of = {od: i for i, od in enumerate(self.demand.ids)}
        return Routes.manual_routes(self.network, node_of, self.network.sections[cfg.f_speed].to_numpy(float),
                                    self.manual_paths), self.network

    def run(self, dynamic=True):
        """Route choice then, if ``dynamic``, dynamic assignment; returns :class:`Results`."""
        results = Results(self, self.route_choice())
        if dynamic:
            results.run_dynamic()
        return results

    # # Storage --------------------------------------------------------------------------------------
    def save_file(self, folder):
        """Write ``cfg.SCENARIO_FILE`` only (settings, sources, defaults)"""
        folder = Path(folder)
        settings = {k: list(v) if isinstance(v, tuple) else v for k, v in asdict(self.settings).items()}
        (folder / cfg.SCENARIO_FILE).write_text(json.dumps(
            {cfg.k_name: self.name, cfg.k_type: self.type, cfg.k_settings: settings, **self.sources,
             cfg.k_link_defaults: self.link_defaults,
             **({cfg.k_profile_options: self.profile_options} if self.profile_options else {})}, indent=2),
        encoding='utf-8')
        self._inputs_stamp = self._inputs_stamp_of(folder)          # our own writing is not an outside change

    def save(self, folder, curves_only=False):
        """Write the scenario in ``folder`` (``curves_only``: its file and its curves only: quicker, for the changes of the
        link types)."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.save_file(folder)
        tables = {cfg.SPEED_CURVES_FILE: self.speed_curves.table if self.speed_curves is not None else None,
                  cfg.STOP_AND_GO_FILE: self.stop_and_go}
        if self.demand is not None:
            tables[cfg.PROFILES_FILE] = self.demand.profiles
            if not curves_only:
                od_files.save(folder, self.demand.matrix, self.demand.profile_ids)       # CSV or Parquet
        if self.manual_paths is not None:
            tables[cfg.MANUAL_PATHS_FILE] = self.manual_paths.assign(
                **{cfg.f_via: self.manual_paths[cfg.f_via].map(lambda via: json.dumps([list(p) for p in via]))})
        if self.flow_density is not None:
            if units.base_type(self.type) == cfg.k_cars:            # no opposite flow: one column per road type
                tables[cfg.FLOW_DENSITY_CARS_FILE] = cars_tables_to_columns(self.flow_density.tables)
            else:
                tables.update({cfg.FLOW_DENSITY_FILE.format(t): table
                               for t, table in self.flow_density.tables.items()})
        else:
            tables[cfg.FLOW_DENSITY_CARS_FILE] = None
        if curves_only:
            tables = {k: v for k, v in tables.items() if k.startswith(('flow_density', 'speed_curves'))}
        for old in folder.glob(cfg.FLOW_DENSITY_FILE.format('*')):
            old.unlink()
        for name, table in tables.items():
            if table is not None and not table.empty:
                table.to_csv(folder / name, index=name not in (cfg.MANUAL_PATHS_FILE, cfg.STOP_AND_GO_FILE))
            elif (folder / name).exists():
                (folder / name).unlink()
        if not curves_only:
            self.stop_and_go_plan.save(folder)                      # [stop and go]
        self._inputs_stamp = self._inputs_stamp_of(folder)          # our own writing is not an outside change

    @classmethod
    def load(cls, folder, layers_folder='.', build_network=True, crs=''):
        """Scenario saved with :meth:`save` (layers read from ``layers_folder`` now if ``build_network``, in the
        project CRS ``crs``)."""
        folder = Path(folder)
        stamp = cls._inputs_stamp_of(folder)                    # before reading: a change during it is seen later
        data = json.loads((folder / cfg.SCENARIO_FILE).read_text(encoding='utf-8'))
        read = lambda name, **options: pd.read_csv(folder / name, **options) if (folder / name).is_file() else None
        grid = lambda name, index_type, column_type: _typed(read(name, index_col=0), index_type, column_type)
        matrix, profile_ids = od_files.load(folder)         # converts the files that are not in the format wanted
        if cls._inputs_stamp_of(folder) != stamp:
            stamp = cls._inputs_stamp_of(folder)                # a conversion of ours is not an outside change
        manual = read(cfg.MANUAL_PATHS_FILE)
        if manual is not None:
            manual[cfg.f_via] = manual[cfg.f_via].map(lambda text: [tuple(p) for p in json.loads(text)])
            manual[cfg.f_complete] = manual[cfg.f_complete].fillna(False).astype(bool) \
                if cfg.f_complete in manual.columns else False
        flow_density = {int(p.stem.rsplit('_', 1)[1]): grid(p.name, float, float)
                        for p in folder.glob(cfg.FLOW_DENSITY_FILE.format('*'))}
        cars_columns = grid(cfg.FLOW_DENSITY_CARS_FILE, float, int)
        if cars_columns is not None and units.base_type(data.get(cfg.k_type, cfg.SCENARIO_TYPES[0])) == cfg.k_cars:
            # cars: one column per road type
            flow_density = cars_columns_to_tables(cars_columns)
        speed_curves = grid(cfg.SPEED_CURVES_FILE, float, int)
        settings = {k: tuple(v) if isinstance(v, list) else v for k, v in data.get(cfg.k_settings, {}).items()}
        for key in ('auto_simulation_time', 'auto_time_step'):      # saved before them: automatic
            settings.setdefault(key, True)
        scenario_type = data.get(cfg.k_type, cfg.SCENARIO_TYPES[0])
        scenario = cls(name=data[cfg.k_name], type=scenario_type,
                       demand=Demand(None, matrix, grid(cfg.PROFILES_FILE, int, float)
                                     if (folder / cfg.PROFILES_FILE).is_file() else pd.DataFrame([[1.0]], columns=[0.0]),
                                     profile_ids),
                       speed_curves=SpeedCurves(speed_curves) if speed_curves is not None else None,
                       flow_density=FlowDensityCurves(flow_density) if flow_density else None,
                       manual_paths=manual, stop_and_go=read(cfg.STOP_AND_GO_FILE),
                       stop_and_go_plan=StopAndGo.load(folder),                     # [stop and go]
                       settings=cfg.Settings.for_type(scenario_type, **settings),
                       sources={k: data[k] for k in (cfg.k_network, cfg.k_od_nodes, cfg.k_fields, cfg.k_od_id_field)
                                if k in data},
                       link_defaults={int(t): values for t, values in data[cfg.k_link_defaults].items()}
                       if cfg.k_link_defaults in data else None,          # json keys: strings
                       profile_options=data.get(cfg.k_profile_options))
        scenario._inputs_stamp = stamp
        if build_network and scenario.sources.get(cfg.k_network):
            scenario.load_sources(layers_folder, crs)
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
    timings: dict = field(default_factory=dict, repr=False)     # {routine: seconds} of the run (see engine.timing)

    def run_dynamic(self):
        s, paths = self.scenario.settings, self.routes.paths
        if paths[cfg.f_profile].max() >= len(self.scenario.demand.profiles):
            raise InputDataError(tr('Profile {profile} is not in the profile list.').format(
                profile=paths[cfg.f_profile].max()))
        if s.auto_simulation_time or s.auto_time_step:          # computed from the routes and the profiles
            with timed(tr('time settings')):
                s, info = time_settings.automatic_settings(self.routes, self.scenario.demand, s)
            self.scenario.settings = s                          # kept: the results are read with them
            log.info('%s: %s', self.scenario.name, time_settings.describe(info, s))
        with timed(tr('dynamic assignment')):
            with timed(tr('cells')):
                self.cells = CellNetwork(self.routes, s.time_step)
            flow_density = self.scenario.flow_density if s.density_dependent else None
            for extension in range(time_settings.MAX_EXTENSIONS + 1):
                with timed(tr('demand profiles')):
                    profiles = self.scenario.demand.per_step(s.time_step, s.n_steps, s.smooth_profiles)[
                        paths[cfg.f_profile]]
                    if s.offset_walk_time:
                        profiles = self.scenario.demand.offset_by_walk_time(profiles, paths[cfg.f_travel_time], s.time_step)
                try:
                    with timed(tr('simulation')):
                        self.dynamic = Simulation(self.cells, profiles, s, flow_density,
                                                  self.scenario.stop_and_go_rules()).run()
                    break
                except SimulationTimeTooShortError:
                    longer = time_settings.extended_time(s)
                    if not s.auto_simulation_time or extension == time_settings.MAX_EXTENSIONS:
                        raise                       # (a max simulation time set by hand is kept: the error says so)
                    log.warning(tr('{name}: the network is not empty after {time:.0f} s (the congestion lasts longer than '
                                   'estimated): max simulation time raised to {longer:.0f} s.').format(
                        name=self.scenario.name, time=s.simulation_time, longer=longer))
                    s = s.replace(simulation_time=longer)
                    self.scenario.settings = s
        log.info(tr('{name}: clearance time {time:.0f} s').format(name=self.scenario.name,
                                                                 time=self.dynamic.clearance_time))
        return self.dynamic

    def warnings(self):
        """What went wrong without stopping the run, as [(cfg.WARNING_*, message)]: demand not assigned (OD pairs
        without route or from a node to itself), network blocked by opposite flows"""
        found = []
        if self.routes.no_route:
            found.append((cfg.WARNING_STATIC, tr('{count} OD pairs without route, {people:,.0f} people not assigned: '
                          '{pairs}').format(count=len(self.routes.no_route), people=sum(self.routes.no_route.values()),
                                            pairs=self.routes._listed(self.routes.no_route))))
        if self.routes.same_od:
            found.append((cfg.WARNING_STATIC, tr('{count} OD pairs with the same origin and destination, {people:,.0f} '
                          'people not assigned: {pairs}').format(count=len(self.routes.same_od),
                          people=sum(self.routes.same_od.values()), pairs=self.routes._listed(self.routes.same_od))))
        if self.dynamic is not None and self.dynamic.stuck:
            found.append((cfg.WARNING_DYNAMIC, self._blocked_message()))
        return found

    def _blocked_message(self):
        """The network is blocked: the sections where the flows block each other (pedestrians: opposite flows; cars: a
        gridlock, the links being one way) and the OD pairs of the people or vehicles stuck there"""
        cars = self.dynamic.cars
        if cars:
            message = tr('The network is gridlocked at {time:.0f} s (the vehicles block each other and cannot move any '
                         'more): the dynamic assignment stopped.').format(time=self.dynamic.stop_time)
        else:
            message = tr('The network is blocked by opposite flows at {time:.0f} s: the dynamic assignment '
                         'stopped.').format(time=self.dynamic.stop_time)
        blockage = self.dynamic.blockage()
        if blockage is None:
            return message
        sections, ods = blockage
        if sections.empty:                  # (all the people are on the connectors)
            return message
        most = Routes.MAX_PAIRS
        names = sections[cfg.f_name] if cfg.f_name in sections.columns else None
        listed = [f'{section}' + (f' ({names[section]})' if names is not None and str(names[section]).strip() else '')
                  for section in sections.index[:most]]
        more = lambda count: f' (+{count - most})' if count > most else ''
        message += '\n' + tr('Blocked sections (fid): {sections}.').format(
            sections=', '.join(listed) + more(len(sections)))
        count = tr('{count:,.0f} veh') if cars else tr('{count:,.0f} people')
        pairs = ', '.join(f'{o} -> {d} ({count.format(count=people)})' for (o, d), people in ods.iloc[:most].items())
        message += '\n' + (tr('OD pairs of the vehicles stuck there: {pairs}.') if cars
                           else tr('OD pairs of the people stuck there: {pairs}.')).format(pairs=pairs + more(len(ods)))
        return message

    @property
    def summary(self):
        """Network indicators: static assignment, then dynamic ones once run (see
        :meth:`~q_dyna_flow.engine.simulation.DynamicResult.summary`)."""
        paths, sections = self.routes.paths, self.routes.network.sections
        summary = {cfg.s_paths: len(paths), cfg.s_people: (paths[cfg.f_demand] * paths[cfg.f_share]).sum(),
                   cfg.s_static_max: sections.loc[~self.routes.network.is_connector(), cfg.f_static].max()}
        if self.routes.no_route:                    # demand not assigned
            summary[cfg.s_no_route_pairs] = len(self.routes.no_route)
        if self.routes.same_od:
            summary[cfg.s_same_od_pairs] = len(self.routes.same_od)
        if self.routes.not_assigned:
            summary[cfg.s_people_not_assigned] = self.routes.not_assigned
        return {**summary, **(self.dynamic.summary() if self.dynamic is not None else {})}

    def cells_layer(self):
        """Cells with their indicators: only the cell id, its section id and name (to bring the information of the
        section back) and the indicators, no other attribute of the section."""
        cells = self.cells.cells
        keep = [column for column in (cfg.f_section, cfg.f_name) if column in cells.columns]
        return cells[[*keep, cells.geometry.name]].join(self.dynamic.cell_indicators()).rename_axis(
            cfg.f_cell).reset_index()

    def tables(self, dynamic_table=True, static_tables=True):
        """``{kind: table}`` written as result files, with the fields and units of the scenario type:
        ``cfg.l_sections``, ``l_routes`` (static assignment, left out if not ``static_tables``) and, after the
        dynamic assignment, ``l_cells`` (GeoDataFrames) and ``l_dynamic`` (cells at each step, without geometry)."""
        tables = {cfg.l_sections: self.routes.network.sections} if static_tables else {}
        if static_tables and self.scenario.settings.save_routes:
            tables[cfg.l_routes] = self.routes.to_layer(geometry=len(self.routes.paths) <= cfg.ROUTES_GEOMETRY_MAX)
        if self.dynamic is not None:
            tables[cfg.l_cells] = self.cells_layer()
            if dynamic_table:
                tables[cfg.l_dynamic] = self.dynamic.to_table()
        return {kind: units.to_type(table, self.routes.network.type) for kind, table in tables.items()}
