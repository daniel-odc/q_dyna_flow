"""
Configuration: column names, input field names, constants and run settings.

Column names used by the engine are declared once here as ``f_*`` variables; always refer to them
through these variables rather than with literal strings.
"""
from dataclasses import dataclass, replace

# #     json keys
k_name, k_type = 'name', 'type'
k_cars, k_ped, k_abstract = 'cars', 'pedestrians', 'abstracts'
k_network, k_od_nodes, k_fields, k_od_id_field = 'network', 'od_nodes', 'fields', 'od_id_field'
k_settings = 'settings'

# # Projects and scenarios -----------------------------------------------------------------------
SCENARIO_TYPES = (k_ped, k_cars, k_abstract)    # defines the standard flow rates, curves...
INVALID_NAME_CHARACTERS = '<>:"/\\|?*'
# #     official projected CRS by country (ISO code of the regional settings), default CRS of new projects
OFFICIAL_CRS = {'AT': 'EPSG:31287', 'BE': 'EPSG:31370', 'CH': 'EPSG:2056', 'DE': 'EPSG:25832', 'DK': 'EPSG:25832',
                'ES': 'EPSG:25830', 'FI': 'EPSG:3067', 'FR': 'EPSG:2154', 'GB': 'EPSG:27700', 'IE': 'EPSG:2157',
                'LU': 'EPSG:2169', 'NL': 'EPSG:28992', 'NO': 'EPSG:25833', 'PL': 'EPSG:2180', 'PT': 'EPSG:3763',
                'SE': 'EPSG:3006'}
DEFAULT_CRS = 'EPSG:3857'           # countries not listed above (projected, but distorted far from the equator)

# # Project files (see :mod:`~q_dyna_flow.engine.project` for the layout) ----------------------------
PROJECT_FILE = 'project.json'
LAYERS_DIR = 'layers'               # GIS layers of the project (one GeoPackage per layer)
SCENARIOS_DIR = 'scenarios'         # one folder per scenario
RESULTS_DIR = 'results'             # in the scenario folder
RESULT_FILE = '{}_{}.parquet'       # scenario, result kind
SUMMARY_FILE = '{}_summary.json'    # scenario
SCENARIO_FILE = 'scenario.json'
MATRIX_FILE = 'od_matrix.csv'
PROFILE_IDS_FILE = 'od_profiles.csv'
PROFILES_FILE = 'profiles.csv'
SPEED_CURVES_FILE = 'speed_curves.csv'
FLOW_DENSITY_FILE = 'flow_density_type_{}.csv'
MANUAL_PATHS_FILE = 'manual_paths.csv'
STOP_AND_GO_FILE = 'stop_and_go.csv'

# # Sections (network) ---------------------------------------------------------------------------
f_id = 'id'
f_name = 'name'
f_status = 'status'                 # non-empty: section ignored
f_type = 'type'                     # BOUNDARY_TYPE: connector between an OD node and the network
f_width = 'width'                   # link width in metres (for pedestrians)
f_capa = 'capacity'                 # link capacity in vehicle per hour (for cars)
f_max_density = 'max_density'       # ppl/m2
f_fr_1w = 'fr_1w'                   # max flow rate, uni-directional flows (ppl/m/min)
f_fr_2w = 'fr_2w'                   # max flow rate, bi-directional flows (ppl/m/min)
f_speed = 'speed'                   # free walking speed (m/s)
f_area = 'area'                     # m2
f_pop_init = 'pop_init'             # people at time 0
f_one_way = 'one_way'               # non-empty: drawing direction only
f_z_start = 'z_start'               # m
f_z_end = 'z_end'                   # m
f_length = 'length'                 # m (3D)
f_node_from = 'node_from'
f_node_to = 'node_to'
f_static = 'static'                 # static assignment (people), both directions
f_static_d1 = 'static_d1'           # ... in the drawing direction
f_static_d2 = 'static_d2'           # ... in the opposite direction

# # Section fields in input layers (SENSE names, case insensitive) and older SENSE names
FIELDS = {f_id: 'ID', f_name: 'NAME', f_status: 'STATUS', f_type: 'TYPE', f_width: 'WIDTH',
          f_max_density: 'DENS_LIMIT', f_fr_1w: 'FR_LIM_1W', f_fr_2w: 'FR_LIM_2W', f_speed: 'FREE_SPEED',
          f_area: 'AREA', f_pop_init: 'POP_INIT', f_one_way: 'ONE_WAY', f_z_start: 'ZBEG', f_z_end: 'ZEND'}
FIELD_ALIASES = {f_max_density: ('MAX_DENS',), f_fr_1w: ('FR_LIMIT', 'FLOW_RATE'), f_area: ('SURFACE',)}
REQUIRED_FIELDS = (f_type, f_width, f_max_density, f_fr_1w, f_speed)
NUMERIC_FIELDS = (f_type, f_width, f_max_density, f_fr_1w, f_fr_2w, f_speed, f_area, f_pop_init, f_z_start, f_z_end)

DEFAULT_VALUES = {
    k_ped: {
        f_type: 2,
        f_width: 1,
        f_max_density: 4,
        f_fr_1w: 82,
        f_fr_2w: 66,
        f_speed: 1,
    },
    k_cars: {
        f_type: 2,
        f_capa: 1800,
        f_speed: 50,
        f_one_way: True,
    }
}
# # OD nodes -------------------------------------------------------------------------------------
f_od_id = 'id'
OD_ID_FIELD = 'OD_ID'

# # Paths ----------------------------------------------------------------------------------------
f_origin = 'origin'                 # OD id
f_destination = 'destination'       # OD id
f_demand = 'demand'                 # people of the OD pair
f_share = 'share'                   # share of the OD demand using the path
f_profile = 'profile'               # demand profile number
f_nodes = 'nodes'                   # list of node ids
f_sections = 'sections'             # list of section indexes
f_directions = 'directions'         # list: 1 = drawing direction of the section, 2 = opposite
f_travel_time = 'travel_time'       # s, free flow, boundary sections excluded
f_via = 'via'                       # manual paths: list of (x, y) points to go through

# # Stop and go ----------------------------------------------------------------------------------
f_start, f_end, f_stop, f_go = 'start', 'end', 'stop', 'go'     # s

# # Cells ----------------------------------------------------------------------------------------
f_section = 'section'
f_sub = 'sub'                       # rank of the cell in its section
f_boundary = 'boundary'
f_surface = 'surface'               # m2
f_max_pop = 'max_population'
f_capacity_1w = 'capacity_1w'       # people per time step
f_capacity_2w = 'capacity_2w'

# # Indicators (cells and dynamic layer) ---------------------------------------------------------
f_cell = 'cell'
f_time = 'time'
f_clearance_time = 'clearance_time'
f_pop = 'population'
f_pop_d1, f_pop_d2 = 'population_d1', 'population_d2'
f_density = 'density'
f_flow_rate_d1, f_flow_rate_d2 = 'flow_rate_d1', 'flow_rate_d2'
f_speed_d1, f_speed_d2 = 'speed_d1', 'speed_d2'
f_queue = 'queue'
f_pop_max, f_pop_max_time = 'pop_max', 'pop_max_time'
f_density_max, f_density_max_time = 'density_max', 'density_max_time'
f_flow_rate_max = 'flow_rate_max'
f_flow_rate_max_d1, f_flow_rate_max_d2 = 'flow_rate_max_d1', 'flow_rate_max_d2'
f_pop_peak, f_density_peak = 'pop_peak', 'density_peak'
f_queue_max, f_queue_time = 'queue_max', 'queue_time'
f_time_los = 'time_los_{}'          # formatted with the level of service letter

# # Working columns ------------------------------------------------------------------------------
f_geometry = 'geometry'
f_path = 'path'                     # path index
f_leg = 'leg'                       # rank of a section in its path
f_order = 'order'                   # rank of a cell along the path within its section
f_u, f_v = 'u', 'v'                 # link start and end nodes
f_cost = 'cost'                     # link travel time
f_volume = 'volume'                 # people of a path
f_flow = 'flow'                     # people leaving a cell during a step

# # Result files (``<scenario>_<kind>.parquet``) ------------------------------------------------
l_sections, l_routes, l_cells, l_dynamic = 'sections', 'routes', 'cells', 'dynamic'
RESULT_KINDS = (l_sections, l_routes, l_cells, l_dynamic)

# # Constants ------------------------------------------------------------------------------------
BOUNDARY_TYPE = 1
FRUIN_LOS = (0.31, 0.43, 0.72, 1.08, 2.17, 4.0)     # upper densities (ppl/m2) of levels of service A to F
LOS_LABELS = 'ABCDEFQ'                              # Q = beyond F
MIN_DEMAND = 1e-5           # OD demand below this is ignored
EMPTY = 1e-3                # people under which a cell or the network is empty
OCCUPIED = 0.1              # people above which a cell counts as occupied / queuing in indicators
TWO_WAY_SHARE = 0.02        # share of the minor direction above which the bi-directional capacity applies
MIN_AREA = 0.1              # areas below this value are computed as length x width
GPKG_START = '2000-01-01'   # date of time 0 in the QGIS temporal controller


@dataclass(frozen=True)
class Settings:
    """Run parameters of a scenario.

    :param split_coefficients: demand shares assigned at each multi-path iteration (``(1,)`` = shortest path).
    :param node_tolerance: distance (m) under which section ends are the same node.
    :param simulation_time: maximum simulated time (s).
    :param time_step: time resolution (s); cells are ``free speed x time step`` long.
    :param density_dependent: apply the flow/density curves (otherwise constant speed).
    :param smooth_profiles: interpolate the demand profiles linearly within their intervals.
    :param offset_walk_time: delay each path by its walk time (profiles given as arrivals).
    :param los_steps: upper densities of the levels of service A to F.
    :param stuck_steps: steps without any movement after which the network is considered stuck.
    """
    split_coefficients: tuple = (1.0,)
    node_tolerance: float = 0.005
    simulation_time: float = 3600.0
    time_step: float = 1.0
    density_dependent: bool = False
    smooth_profiles: bool = False
    offset_walk_time: bool = False
    los_steps: tuple = FRUIN_LOS
    stuck_steps: int = 10

    @property
    def n_steps(self):
        return int(round(self.simulation_time / self.time_step))

    def replace(self, **changes):
        return replace(self, **changes)
