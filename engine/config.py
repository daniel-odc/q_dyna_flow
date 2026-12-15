"""
Configuration: column names, input field names, constants and run settings.

Column names used by the engine are declared once here as ``f_*`` variables; always refer to them
through these variables rather than with literal strings.
"""
from dataclasses import dataclass, replace

from .translation import QT_TR_NOOP

# #     json keys
k_name, k_type = 'name', 'type'
k_cars, k_ped, k_abstract = 'cars', 'pedestrians', 'abstracts'
k_network, k_od_nodes, k_fields, k_od_id_field = 'network', 'od_nodes', 'fields', 'od_id_field'
k_settings = 'settings'
k_link_defaults = 'link_defaults'
k_short, k_full = 'short_label', 'full_label'
k_veh_length = 'vehicle_length'

# # Projects and scenarios -----------------------------------------------------------------------
SCENARIO_TYPES = (k_ped, k_cars, k_abstract)  # defines the standard flow rates, curves...
UI_SCENARIO_TYPES = (k_ped, k_cars)  # types offered by the interface for a new scenario (abstracts: engine only)
INVALID_NAME_CHARACTERS = '<>:"/\\|?*'
# #     official projected CRS by country (ISO code of the regional settings), default CRS of new projects
OFFICIAL_CRS = {'AT': 'EPSG:31287', 'BE': 'EPSG:31370', 'CH': 'EPSG:2056', 'DE': 'EPSG:25832', 'DK': 'EPSG:25832',
                'ES': 'EPSG:25830', 'FI': 'EPSG:3067', 'FR': 'EPSG:2154', 'GB': 'EPSG:27700', 'IE': 'EPSG:2157',
                'LU': 'EPSG:2169', 'NL': 'EPSG:28992', 'NO': 'EPSG:25833', 'PL': 'EPSG:2180', 'PT': 'EPSG:3763',
                'SE': 'EPSG:3006'}
DEFAULT_CRS = 'EPSG:3857'  # countries not listed above (projected, but distorted far from the equator)

# # Project files (see :mod:`~q_dyna_flow.engine.project` for the layout) ----------------------------
PROJECT_FILE = 'project.json'
LAYERS_DIR = 'layers'  # GIS layers of the project (one GeoPackage per layer)
SCENARIOS_DIR = 'scenarios'  # one folder per scenario
RESULTS_DIR = 'results'  # in the scenario folder
RESULT_FILE = '{}_{}.parquet'  # scenario, result kind
RESULT_FILE_FALLBACK = '{}_{}.gpkg'  # the result layers when GDAL cannot write them as GeoParquet (project.write_results)
SUMMARY_FILE = '{}_summary.json'  # scenario
WARNING_STATIC, WARNING_DYNAMIC, WARNING_BOTH = 'static', 'dynamic', 'both'  # what a warning of a run is about
# # Keys of the summary of a run (SUMMARY_FILE): network indicators, then the warnings and the inputs of the run
s_paths, s_people, s_static_max = 'paths', 'people', 'static_max'
s_no_route_pairs, s_same_od_pairs, s_people_not_assigned = 'no_route_pairs', 'same_od_pairs', 'people_not_assigned'
s_n_steps, s_clearance_time, s_stuck, s_peak_time = 'n_steps', 'clearance_time', 'stuck', 'peak_time'
s_peak_population, s_max_queue, s_time_with_queue = 'peak_population', 'max_queue', 'time_with_queue'
s_warnings, s_inputs = 'warnings', 'inputs'
SCENARIO_FILE = 'scenario.json'
MATRIX_STEM, PROFILE_IDS_STEM = 'od_matrix', 'od_profiles'       # files: <stem>.csv or <stem>.parquet (see od_files)
MATRIX_FILE = f'{MATRIX_STEM}.csv'
PROFILE_IDS_FILE = f'{PROFILE_IDS_STEM}.csv'
MATRIX_FILES = (MATRIX_FILE, f'{MATRIX_STEM}.parquet')
PROFILE_IDS_FILES = (PROFILE_IDS_FILE, f'{PROFILE_IDS_STEM}.parquet')
MATRIX_CSV_BELOW = 1000         # the OD matrix and OD profiles are CSV files below this number of OD pairs (records of the
                                # matrix), Parquet files from it on (Settings > Matrix settings, set by the plugin)
PROFILES_FILE = 'profiles.csv'
SPEED_CURVES_FILE = 'speed_curves.csv'
FLOW_DENSITY_FILE = 'flow_density_type_{}.csv'
FLOW_DENSITY_CARS_FILE = 'flow_density.csv'     # cars: one file, one column per road type (no opposite flow)
MANUAL_PATHS_FILE = 'manual_paths.csv'
STOP_AND_GO_FILE = 'stop_and_go.csv'
# #     input files of a scenario folder (read again at run time if they changed outside the plugin; the flow / density
# #     curves: FLOW_DENSITY_FILE, one per section type, or FLOW_DENSITY_CARS_FILE for the cars)
INPUT_FILES = (SCENARIO_FILE, *MATRIX_FILES, *PROFILE_IDS_FILES, PROFILES_FILE, SPEED_CURVES_FILE, FLOW_DENSITY_CARS_FILE,
               MANUAL_PATHS_FILE, STOP_AND_GO_FILE)

# # Sections (network) ---------------------------------------------------------------------------
f_id = 'id'
f_fid = 'fid'  # feature id of the section in the network layer (identifies it in QGIS; not editable)
f_name = 'name'
f_stop_and_go_id = 'stop_and_go_id'  # [stop and go] optional text field: the links of an id are closed and opened together
f_status = 'status'  # non-empty: section ignored
f_type = 'type'  # CONNECTOR_TYPE: connector between an OD node and the network
f_width = 'width'  # pedestrians: section width
f_nb_lanes = 'nb_lanes'  # cars: number of lanes (the width of pedestrians)
f_max_density = 'max_density'  # pedestrians: max density (cars: from the vehicle length)
f_fr_1w = 'fr_1w'  # pedestrians: max flow rate, uni-directional flows
f_fr_2w = 'fr_2w'  # pedestrians: max flow rate, bi-directional flows
f_throughput = 'throughput'  # cars: max flow rate per lane (the fr_1w of pedestrians; one way only)
f_speed = 'speed'  # free speed
f_area = 'area'  # pedestrians: area (default: length x width)
f_pop_init = 'pop_init'  # people / vehicles at time 0
f_size = 'size'  # engine: cross-section size, width (m) or lanes (see engine.units)
f_one_way = 'one_way'  # non-empty: drawing direction only
f_z_start = 'z_start'  # m
f_z_end = 'z_end'  # m
f_length = 'length'  # m (3D)
f_node_from = 'node_from'
f_node_to = 'node_to'
f_static = 'static'  # static assignment (people), both directions
f_static_d1 = 'static_d1'  # ... in the drawing direction
f_static_d2 = 'static_d2'  # ... in the opposite direction
f_static_clearance_time = 'static_clearance_time'  # time to clear the static assignment at the flow rate capacity

# # OD nodes fields
f_od_id = 'od_id'  # OD id (field of the OD-node layers)

# # Field aliases: short label (table headers and rows), full label (tooltips, followed by the unit of the scenario
# #     type); translated when shown
FIELD_ALIASES = {
    f_id: {
        k_short: QT_TR_NOOP('Id'),
        k_full: QT_TR_NOOP('Identifier of the section')},
    f_name: {
        k_short: QT_TR_NOOP('Name'),
        k_full: QT_TR_NOOP('Name of the section (used by the stop and go rules)')},
    f_status: {
        k_short: QT_TR_NOOP('Status'),
        k_full: QT_TR_NOOP('Status: the section is ignored when it is set')},
    f_type: {
        k_short: QT_TR_NOOP('Type'),
        k_full: QT_TR_NOOP('Type of link (0: connector between an OD node and the network)')},
    f_width: {
        k_short: QT_TR_NOOP('Width'),
        k_full: QT_TR_NOOP('Width of the section')},
    f_nb_lanes: {
        k_short: QT_TR_NOOP('Lanes'),
        k_full: QT_TR_NOOP('Number of lanes')},
    f_max_density: {
        k_short: QT_TR_NOOP('Max density'),
        k_full: QT_TR_NOOP('Maximum density')},
    f_fr_1w: {
        k_short: QT_TR_NOOP('Flow rate 1 way'),
        k_full: QT_TR_NOOP('Maximum flow rate, flows in one direction')},
    f_fr_2w: {
        k_short: QT_TR_NOOP('Flow rate 2 ways'),
        k_full: QT_TR_NOOP('Maximum flow rate, flows in both directions')},
    f_throughput: {
        k_short: QT_TR_NOOP('Throughput'),
        k_full: QT_TR_NOOP('Maximum throughput per lane')},
    f_speed: {
        k_short: QT_TR_NOOP('Free speed'),
        k_full: QT_TR_NOOP('Free speed (without congestion)')},
    f_area: {
        k_short: QT_TR_NOOP('Area'),
        k_full: QT_TR_NOOP('Area of the section (default: length x width)')},
    f_pop_init: {
        k_short: QT_TR_NOOP('Initial population'),
        k_full: QT_TR_NOOP('People or vehicles in the section at time 0')},
    f_one_way: {
        k_short: QT_TR_NOOP('One way'),
        k_full: QT_TR_NOOP('One way: drawing direction only when it is set')},
    f_z_start: {
        k_short: QT_TR_NOOP('Z start'),
        k_full: QT_TR_NOOP('Altitude of the start of the section')},
    f_z_end: {
        k_short: QT_TR_NOOP('Z end'),
        k_full: QT_TR_NOOP('Altitude of the end of the section')},
    f_static: {
        k_short: QT_TR_NOOP('Static'),
        k_full: QT_TR_NOOP('Static assignment, both directions')},
    f_static_d1: {
        k_short: QT_TR_NOOP('Static 1'),
        k_full: QT_TR_NOOP('Static assignment, drawing direction')},
    f_static_d2: {
        k_short: QT_TR_NOOP('Static 2'),
        k_full: QT_TR_NOOP('Static assignment, opposite direction')},
    f_static_clearance_time: {
        k_short: QT_TR_NOOP('Static clearance time'),
        k_full: QT_TR_NOOP('Time to clear the static assignment of the section at its flow rate capacity')},
    f_od_id: {
        k_short: QT_TR_NOOP('OD id'),
        k_full: QT_TR_NOOP('Id of the OD node (ids of the OD matrix)')},
}

# #     data type of the fields of the network and OD-node layers (as in the templates)
FIELD_TYPES = {
    f_id: int,
    f_name: str,
    f_status: str,
    f_type: int,
    f_width: float,
    f_nb_lanes: int,
    f_max_density: float,
    f_fr_1w: int,
    f_fr_2w: int,
    f_throughput: int,
    f_speed: float,
    f_area: float,
    f_pop_init: int,
    f_one_way: str,  # non-empty: drawing direction only
    f_z_start: float,
    f_z_end: float,
    f_od_id: int,
}

# # Section fields of the network layers (named as the columns, case insensitive, see templates/), by scenario type
# #     (abstracts: as pedestrians for now); cars sections are all one way
SECTION_FIELDS = {
    k_ped: (f_id, f_name, f_status, f_type, f_width, f_max_density, f_fr_1w, f_fr_2w, f_speed, f_area, f_pop_init,
            f_one_way, f_z_start, f_z_end),
    k_cars: (f_id, f_name, f_status, f_type, f_nb_lanes, f_throughput, f_speed, f_pop_init, f_z_start, f_z_end),
}
REQUIRED_FIELDS = {k_ped: (f_type, f_width, f_max_density, f_fr_1w, f_speed),
                   k_cars: (f_type, f_nb_lanes, f_throughput, f_speed)}
# NUMERIC_FIELDS = (f_type, f_width, f_nb_lanes, f_max_density, f_fr_1w, f_fr_2w, f_throughput, f_speed, f_area,
#                   f_pop_init, f_z_start, f_z_end)
NUMERIC_FIELDS = tuple([k for k, v in FIELD_TYPES.items() if v in (int, float)])

# # Default values of the section fields, by scenario type and link type (LINK_TYPES), in the units of the scenario
# #     type; copied in the scenarios (scenario.json), where they can be changed. Same values for every link type
# #     for now: to be refined.
DEFAULT_VALUES = {
    k_ped: {
        0: {f_width: 1, f_max_density: 4, f_fr_1w: 82, f_fr_2w: 66, f_speed: 1},    # connector
        1: {f_width: 1, f_max_density: 4, f_fr_1w: 82, f_fr_2w: 66, f_speed: 1},    # flat ground
        2: {f_width: 1, f_max_density: 4, f_fr_1w: 82, f_fr_2w: 66, f_speed: 1},    # ramp
        3: {f_width: 1, f_max_density: 3, f_fr_1w: 66, f_fr_2w: 49, f_speed: 0.5},  # stairs
        4: {f_width: 1, f_max_density: 4, f_fr_1w: 82, f_fr_2w: 66, f_speed: 2},    # escalator
        5: {f_width: 1, f_max_density: 5, f_fr_1w: 82, f_fr_2w: 66, f_speed: 1},    # lift
    },
    k_cars: {
        0: {f_nb_lanes: 1, f_throughput: 600, f_speed: 50},     # connector
        1: {f_nb_lanes: 1, f_throughput: 800, f_speed: 30},     # local road
        2: {f_nb_lanes: 1, f_throughput: 1200, f_speed: 50},    # urban road
        3: {f_nb_lanes: 1, f_throughput: 1800, f_speed: 70},    # main road
        4: {f_nb_lanes: 1, f_throughput: 2100, f_speed: 130},   # highway
    },
}
DEFAULT_LINK_TYPE = {k_ped: 1, k_cars: 2}  # link type given to the sections of an imported layer by default
VEHICLE_LENGTH = 7.0  # m, average length of a vehicle in a queue (gap included): cars max density
# # OD nodes -------------------------------------------------------------------------------------
OD_FIELDS = (f_od_id, f_name)  # fields of the OD-node layers
OD_REQUIRED_FIELDS = (f_od_id,)
TEMPLATE_FILES = {k_network: 'network_{}.gpkg', k_od_nodes: 'od_nodes.gpkg'}  # in templates/ ({}: scenario type)

# # OD matrix ------------------------------------------------------------------------------------
# #     files imported as a matrix: {extension: description} (readers: engine/matrix_files_import.py), either
# #     "from, to, volume" columns or square (first column: origins, first row: destinations, cells: volumes)
MATRIX_IMPORT_FORMATS = {
    'csv': QT_TR_NOOP('CSV files'),
    'xls': QT_TR_NOOP('Excel 97-2003 files'),
    'xlsx': QT_TR_NOOP('Excel files'),
    'dbf': QT_TR_NOOP('dBase files'),
}
# #     column names of the "from, to, volume" files (case insensitive, first ones: names written)
MATRIX_COLUMNS = {
    'from': ('from', 'origin', 'orig', 'o'),
    'to': ('to', 'destination', 'dest', 'd'),
    'volume': ('volume', 'demand', 'trips', 'flow', 'value'),
}
# #     matrices larger than this shown as a subset (rows x columns): a window chosen with the search boxes
MATRIX_MAX_CELLS = 100 * 100
MATRIX_MAX_ROWS = 1000
MATRIX_SUBSET = (100, 100)         # rows, columns of the window
MATRIX_HISTORY = 10                # previous versions of the matrix kept (Restore previous matrix, per session)
# #     unit of the demand, by scenario type (translated when shown)
DEMAND_UNITS = {k_ped: QT_TR_NOOP('pedestrians'), k_cars: QT_TR_NOOP('cars')}

# # Layer files of the scenarios (any GIS format read by GDAL) ---------------------------------------------------
# #     files other than the layer file which make a layer, watched to know if a layer changed: suffixes added to its
# #     name (write-ahead log / journal of a GeoPackage or SQLite open in QGIS) and extensions replacing its own (the
# #     files of a shapefile, a shapefile read instead of a csv); a directory (file geodatabase): all its files
SOURCE_SUFFIXES = ('-wal', '-journal')
SOURCE_EXTENSIONS = ('.shp', '.shx', '.dbf', '.prj', '.cpg', '.qpj')

# # Route choice ---------------------------------------------------------------------------------
# #     algorithms: {key: label} (implemented in engine/route_algorithms.py, ALGORITHMS, same keys); to add one: a
# #     function there and its key here
ROUTE_ALGORITHMS = {
    'shortest_path': QT_TR_NOOP('Shortest path'),
    'multi_paths': QT_TR_NOOP('Multi-paths'),
    'equilibrium': QT_TR_NOOP('Equilibrium'),
}
ROUTE_ALGORITHMS_UNAVAILABLE = ('equilibrium',)       # not implemented yet: shown greyed in the Run tab
SHORTEST_BY = {'time': QT_TR_NOOP('by travel time'), 'distance': QT_TR_NOOP('by distance')}
MAX_PATHS = 20          # paths per OD pair at most (multi-paths, equilibrium)

# # Demand profiles ------------------------------------------------------------------------------
# #     types of the profiles added (generators: engine/profiles.py); 'asap' is profile 0, always
PROFILE_TYPES = {
    'asap': QT_TR_NOOP('ASAP'),                 # the whole demand at the start
    'uniform': QT_TR_NOOP('Uniform'),           # the same share in each interval
    'exponential': QT_TR_NOOP('Exponential'),   # decreasing: most of the demand first
    'gaussian': QT_TR_NOOP('Gaussian'),         # bell centred on the middle of the duration
}
EXPONENTIAL_RATE = 3.0      # exponential profiles: exp(-rate x t / duration) (95 % of the demand over the duration)
GAUSSIAN_SIGMAS = 3.0       # gaussian profiles: duration = 2 x GAUSSIAN_SIGMAS standard deviations
# #     time units of the profiles: {unit: (label, seconds)}, largest first
TIME_UNITS = {'h': (QT_TR_NOOP('Hours'), 3600.0), 'min': (QT_TR_NOOP('Minutes'), 60.0),
              's': (QT_TR_NOOP('Seconds'), 1.0)}
# #     profile options of a scenario (scenario.json): duration and interval (time step) of the profiles, in units
k_profile_options = 'profile_options'
PROFILE_OPTIONS = {'duration': 60.0, 'duration_unit': 'min', 'step': 5.0, 'step_unit': 'min'}
MAX_PROFILE_STEPS = 1000    # intervals of the profiles at most

# # Paths ----------------------------------------------------------------------------------------
f_origin = 'origin'  # OD id
f_destination = 'destination'  # OD id
f_demand = 'demand'  # people of the OD pair
f_share = 'share'  # share of the OD demand using the path
f_profile = 'profile'  # demand profile number
f_nodes = 'nodes'  # list of node ids
f_sections = 'sections'  # list of section indexes
f_directions = 'directions'  # list: 1 = drawing direction of the section, 2 = opposite
f_travel_time = 'travel_time'  # s, free flow, connector sections excluded
f_via = 'via'  # manual paths: list of (x, y) points to go through
f_complete = 'complete'  # manual paths: the share missing to 100 % of the OD pair takes the path of the algorithm

# # Stop and go ----------------------------------------------------------------------------------
f_start, f_end, f_stop, f_go = 'start', 'end', 'stop', 'go'  # s

# # Cells ----------------------------------------------------------------------------------------
f_section = 'section'
f_sub = 'sub'  # rank of the cell in its section
f_connector = 'connector'
f_surface = 'surface'  # m2
f_max_pop = 'max_population'
f_capacity_1w = 'capacity_1w'  # people per time step
f_capacity_2w = 'capacity_2w'

# # Indicators (cells and dynamic layer) ---------------------------------------------------------
f_cell = 'cell'
f_time = 'time'
f_clearance_time = 'clearance_time'
f_pop = 'population'
f_pop_d1, f_pop_d2 = 'population_d1', 'population_d2'
f_density = 'density'
f_flow_rate = 'flow_rate'  # (quantity of UNITS)
f_flow_rate_d1, f_flow_rate_d2 = 'flow_rate_d1', 'flow_rate_d2'
f_speed_d1, f_speed_d2 = 'speed_d1', 'speed_d2'
f_queue = 'queue'
f_pop_max, f_pop_max_time = 'pop_max', 'pop_max_time'
f_density_max, f_density_max_time = 'density_max', 'density_max_time'
f_flow_rate_max = 'flow_rate_max'
f_flow_rate_max_d1, f_flow_rate_max_d2 = 'flow_rate_max_d1', 'flow_rate_max_d2'
f_pop_peak, f_density_peak = 'pop_peak', 'density_peak'
f_queue_max, f_queue_time = 'queue_max', 'queue_time'
f_time_los = 'time_los_{}'  # formatted with the level of service letter

# # Working columns ------------------------------------------------------------------------------
f_geometry = 'geometry'
f_path = 'path'  # path index
f_leg = 'leg'  # rank of a section in its path
f_order = 'order'  # rank of a cell along the path within its section
f_u, f_v = 'u', 'v'  # link start and end nodes
f_cost = 'cost'  # link travel time
f_volume = 'volume'  # people of a path
f_flow = 'flow'  # people leaving a cell during a step

# # Result files (``<scenario>_<kind>.parquet``) ------------------------------------------------
l_sections, l_routes, l_cells, l_dynamic = 'sections', 'routes', 'cells', 'dynamic'
RESULT_KINDS = (l_sections, l_routes, l_cells, l_dynamic)

# # Units ------------------------------------------------------------------------------------------
# #     of the inputs and results, by field (a dictionary when they depend on the scenario type; abstracts: as
# #     pedestrians). The engine computes in internal units (see engine.units): m, s, m/s, and the cross-section
# #     size of a section (width in m, or lanes): densities per m per size unit, flow rates per s per size unit.
UNITS = {
    f_width: 'm',
    f_nb_lanes: 'lane',
    f_length: 'm',
    f_area: 'sqm',
    f_z_start: 'm',
    f_z_end: 'm',
    k_veh_length: 'm',
    f_fr_1w: 'ppl/m/min',
    f_fr_2w: 'ppl/m/min',
    f_throughput: 'veh/h/lane',
    f_time: 's',
    f_speed: {
        k_ped: 'm/s',
        k_cars: 'km/h',
    },
    f_max_density: {
        k_ped: 'ppl/sqm',
        k_cars: 'veh/km/lane',
    },
    f_pop_init: {
        k_ped: 'ppl',
        k_cars: 'veh',
    },
    f_density: {  # also: density indicators, curves, levels of service
        k_ped: 'ppl/sqm',
        k_cars: 'veh/km/lane',
    },
    f_flow_rate: {  # also: flow rate indicators
        k_ped: 'ppl/m/min',
        k_cars: 'veh/h/lane',
    },
    f_pop: {  # also: static assignment, populations, queues
        k_ped: 'ppl',
        k_cars: 'veh',
    },
}
# #     factor converting a value in each unit into internal units; units translated when shown (engine.units)
UNIT_FACTORS = {'m': 1.0, 'lane': 1.0, 'sqm': 1.0, 's': 1.0, 'ppl': 1.0, 'veh': 1.0, 'm/s': 1.0, 'km/h': 1 / 3.6,
                'ppl/sqm': 1.0, 'veh/km/lane': 1e-3, 'ppl/m/min': 1 / 60, 'veh/h/lane': 1 / 3600}
TRANSLATED_UNITS = (QT_TR_NOOP('ppl'), QT_TR_NOOP('veh'), QT_TR_NOOP('lane'), QT_TR_NOOP('ppl/sqm'),
                    QT_TR_NOOP('ppl/m/min'), QT_TR_NOOP('veh/km/lane'), QT_TR_NOOP('veh/h/lane'))

# # Link types (section field "type"), by scenario type: names translated when shown
LINK_TYPES = {
    k_ped: {
        0: QT_TR_NOOP('Connector'),
        1: QT_TR_NOOP('Flat ground'),
        2: QT_TR_NOOP('Ramp'),
        3: QT_TR_NOOP('Stairs'),
        4: QT_TR_NOOP('Escalator'),
        5: QT_TR_NOOP('Lift'),
    },
    k_cars: {
        0: QT_TR_NOOP('Connector'),
        1: QT_TR_NOOP('Local road'),
        2: QT_TR_NOOP('Urban road'),
        3: QT_TR_NOOP('Main road'),
        4: QT_TR_NOOP('Highway'),
    }
}

# # Constants ------------------------------------------------------------------------------------
CONNECTOR_TYPE = 0  # section type of the connectors (OD node - network)
FRUIN_LOS = (0.31, 0.43, 0.72, 1.08, 2.17, 4.0)  # upper densities (ppl/m2) of levels of service A to F
CARS_LOS = (7.0, 11.0, 16.0, 22.0, 28.0, 143.0)  # veh/km/lane, A to E as in the HCM (motorways), F up to jam
LOS_LABELS = 'ABCDEFQ'  # Q = beyond F
MIN_DEMAND = 1e-5  # OD demand below this is ignored
DYNAMIC_MAX_OD = 1000  # the dynamic assignment is not available above this number of OD pairs (with a demand)
FULL_SHARE = 0.9  # share of its max population above which a cell is full (blocked network: gridlock of cars)
EMPTY = 1e-3  # people under which a cell or the network is empty
OCCUPIED = 0.1  # people above which a cell counts as occupied / queuing in indicators
ROUTES_TABLE_MAX = 10000  # paths listed in the table of the Routes tab (filling the table takes minutes for millions)
ROUTES_GEOMETRY_MAX = 10000  # routes above which the routes file has no geometry (a table of the paths: much lighter)
TWO_WAY_SHARE = 0.02  # share of the minor direction above which the bi-directional capacity applies
MIN_AREA = 0.1  # areas below this value are computed as length x width
GPKG_START = '2000-01-01'  # date of time 0 in the QGIS temporal controller


@dataclass(frozen=True)
class Settings:
    """Run parameters of a scenario.

    :param route_algorithm: key of ``ROUTE_ALGORITHMS``: shortest path, multi-paths or equilibrium.
    :param shortest_by: shortest path: ``'time'`` or ``'distance'`` (key of ``SHORTEST_BY``).
    :param split_coefficients: multi-paths: demand shares assigned at each iteration (the first to the shortest
        path, the second to the next one...); their number is the max number of paths per OD pair.
    :param max_paths: equilibrium: max number of paths per OD pair.
    :param save_routes: the routes (one line per path) are written in the results of the run (a file without geometry
        above ``ROUTES_GEOMETRY_MAX`` routes); needed to show them in the Results tab.
    :param use_forced_routes: the paths forced through points (manual paths of the scenario) are used by the assignment.
    :param use_stop_and_go: the stop and go rules of the scenario (cycles, see stop_and_go/) are applied by the dynamic
        assignment.
    :param node_tolerance: distance (m) under which section ends are the same node.
    :param simulation_time: maximum simulated time (s); computed at each dynamic run if ``auto_simulation_time``.
    :param time_step: time resolution (s); cells are ``free speed x time step`` long; computed at each dynamic run if
        ``auto_time_step``.
    :param auto_simulation_time, auto_time_step: the max simulation time / the time step are computed from the static
        assignment and the profiles (see ``engine/time_settings.py``): the values above are those of the last run.
    :param simulation_time_ratio: automatic max simulation time: (static clearance time + longest travel time + last
        entry of the profiles) x this ratio.
    :param density_dependent: apply the flow/density curves (otherwise constant speed).
    :param smooth_profiles: interpolate the demand profiles linearly within their intervals.
    :param offset_walk_time: delay each path by its walk time (profiles given as arrivals).
    :param los_steps: upper densities of the levels of service A to F (density unit of the scenario type).
    :param stuck_steps: steps without any movement after which the network is considered stuck.
    :param vehicle_length: cars: average length (m) of a vehicle in a queue, giving the max density.
    :param video_speed: video of the dynamic results: time steps shown per second (not an input of the run).
    :param video_start_time: simulation time 0 of the time label of the video (s since 00:00:00).
    :param video_label_position: position of the time label on the map (``results_widgets.LABEL_POSITIONS``).
    :param video_dots: video of the dynamic results: dots moving along the sections (not an input of the run).
    """
    route_algorithm: str = 'shortest_path'
    shortest_by: str = 'time'
    split_coefficients: tuple = (1.0,)
    max_paths: int = 3
    save_routes: bool = True
    use_forced_routes: bool = True
    use_stop_and_go: bool = True                     # [stop and go]
    node_tolerance: float = 0.005
    simulation_time: float = 3600.0
    time_step: float = 1.0
    auto_simulation_time: bool = False    # (True in the scenarios made by the plugin)
    auto_time_step: bool = False
    simulation_time_ratio: float = 1.5
    density_dependent: bool = False
    smooth_profiles: bool = False
    offset_walk_time: bool = False
    los_steps: tuple = FRUIN_LOS
    stuck_steps: int = 10
    vehicle_length: float = VEHICLE_LENGTH
    video_speed: float = 10.0
    video_start_time: int = 0
    video_label_position: str = 'top-right'
    video_dots: bool = False

    @classmethod
    def for_type(cls, scenario_type, **values):
        """Settings with the defaults of a scenario type (levels of service), then ``values``"""
        if 'route_algorithm' not in values and len(values.get('split_coefficients', (1.0,))) > 1:
            values['route_algorithm'] = 'multi_paths'          # saved before the algorithms: several coefficients
        return cls(**{**({'los_steps': CARS_LOS} if scenario_type == k_cars else {}), **values})

    @property
    def n_steps(self):
        return int(round(self.simulation_time / self.time_step))

    def replace(self, **changes):
        return replace(self, **changes)
