#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
/***************************************************************************
 QDynaFlow
 User interface configuration: icons, styles, footer, file filters, colours and labels (the names of the fields and
 of the keys are those of engine/config.py)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/

"""

# # Built-in/Generic Imports:
import configparser
import os
from os.path import join

# # Libs:
try:
    from qgis.PyQt.QtGui import QPixmap, QColor
    pyqt_import = True
except ImportError:
    print('could not import "qgis.PyQt.QtGui" from ui_config')
    pyqt_import = False

from .engine import config as cfg, units
from .engine.translation import tr

path_plugin = os.path.dirname(os.path.realpath(__file__))
path_ui = join(path_plugin, 'ui')

def _metadata_version():
    """Version of the plugin, read from metadata.txt (the one the QGIS plugin repository shows)"""
    parser = configparser.ConfigParser()
    parser.read(join(path_plugin, 'metadata.txt'), encoding='utf-8')
    return parser.get('general', 'version', fallback='')


version = _metadata_version()
# # To run tests at startup. For debugging only
run_tests = False  #True #

author = "OpenDC"
app_name = 'QDynaFlow'
docs_url = 'https://qdynaflow.doc.opendc.app/'   # documentation (docs/ folder on GitHub Pages)
log_tag = 'QDynaFlow'     # tab of the QGIS log messages panel

# # Default styles of the scenario layers (used when the layer has no .qml of its own) ----:
dir_styles = join(path_plugin, 'styles')
styles = {'network_pedestrians': join(dir_styles, 'network_pedestrians.qml'), 'network_cars': join(dir_styles, 'network_cars.qml'),
          'manual_path': join(dir_styles, 'manual_path.qml'), 'manual_route': join(dir_styles, 'manual_route.qml'),
          'od_nodes': join(dir_styles, 'od_nodes.qml'), 'stop_and_go': join(dir_styles, 'stop_and_go.qml'),
          'static': join(dir_styles, 'static.qml'), 'static_per_direction': join(dir_styles, 'static_per_direction.qml')}


def network_style(scenario_type):
    """Raw style of the network of a scenario type: for cars a half arrow on the right-hand side of each link (all the
    links are one way, a two-way road is two links), for pedestrians an arrow head on the one-way links only"""
    return styles['network_cars' if units.base_type(scenario_type) == cfg.k_cars else 'network_pedestrians']
# #     network attributes shown on the map (Network tab): symbology only, classes computed from the layer values
attribute_styles = {field: join(dir_styles, f'network_{field}.qml')
                    for field in (cfg.f_type, cfg.f_speed, cfg.f_fr_1w, cfg.f_fr_2w, cfg.f_throughput, cfg.f_nb_lanes,
                                  cfg.f_max_density, cfg.f_width, cfg.f_area, cfg.f_pop_init, cfg.f_z_start, cfg.f_z_end)}
# #     OD-node attributes shown on the map (Demand tab), from the totals of the matrix joined to the layer
od_node_styles = {kind: join(dir_styles, f'od_nodes_{kind}.qml') for kind in ('totals', 'origins', 'destinations')}

# # Plugin icons ----------------------------------------------------:
dir_icons = join(path_plugin, 'icons')

path_icons = {
    'add': join(dir_icons, 'add-40.png'),
    'apply': join(dir_icons, 'apply-67.png'),
    'cancel': join(dir_icons, 'cancel-50.png'),
    'car': join(dir_icons, 'car.png'),
    'copy': join(dir_icons, 'file-50.png'),
    'edit': join(dir_icons, 'edit-50.png'),
    'eye': join(dir_icons, 'eye-50.png'),
    'save': join(dir_icons, 'save-50.png'),
    'export': join(dir_icons, 'export-50.png'),
    'file': join(dir_icons, 'file-50.png'),
    'fix': join(dir_icons, 'fix-50.png'),
    'folder': join(dir_icons, 'folder-50.png'),
    'help': join(dir_icons, 'help-50.png'),
    'import': join(dir_icons, 'upload-50.png'),
    'map': join(dir_icons, 'map-64.png'),
    'odc': join(dir_icons, 'odc_green-16.png'),
    'pedestrian': join(dir_icons, 'pedestrian.png'),
    'pick': join(dir_icons, 'gps-50.png'),
    'quit': join(dir_icons, 'quit-50.png'),
    'clear': join(dir_icons, 'clear-50.png'),
    'refresh': join(dir_icons, 'refresh-50.png'),
    'settings': join(dir_icons, 'settings-50.png'),
    'remove': join(dir_icons, 'remove-48.png'),
    'rename': join(dir_icons, 'fix-50.png'),
    'run': join(dir_icons, 'run-50.png'),
    'stormy': join(dir_icons, 'odc-stormy-favicon.png'),
    'move_up': join(dir_icons, 'move-up-row-50.png'),
    'network': join(dir_icons, 'path-network-50.png'),
    'opposite': join(dir_icons, 'opposite-arrows-50.png'),
    'query': join(dir_icons, 'query-50.png'),
    'next': join(dir_icons, 'next-50.png'),
    'play': join(dir_icons, 'play-50.png'),
    'restart': join(dir_icons, 'restart-50.png'),
    'stop': join(dir_icons, 'stop-50.png'),
    'stop_signage': join(dir_icons, 'stop-signage-40.png'),
    'previous': join(dir_icons, 'previous-50.png'),
    'update': join(dir_icons, 'update-50.png'),
    'zoom_in': join(dir_icons, 'zoom-in-50.png'),
}
icons = {}
if pyqt_import is True:
    for k, v in path_icons.items():
        icons[k] = QPixmap(v)

# # Plugin footers ---------------------------------------------------:
footer = {'version': tr('Version {version}').format(version=version),
          'disclaimer': tr('<a target="_blank" href="https://icons8.com">All</a> icons by <a target="_blank" href="https://icons8.com">Icons8</a>'),
          'author': tr('Author: <a target="_blank" href="https://www.open-dc.com"> OpenDC </a>(info@open-dc.com)'),
          'icon': icons['odc'].scaledToWidth(50) if pyqt_import else None,
          }

# # File dialogs ------------------------------------------------------:
files_filters = {
    'csv': tr('CSV files (*.csv)'),
    'layer': tr('GIS layers (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;'
                'All files (*)'),
}

# # Layer fields ------------------------------------------------------:
# #     labels of the fields of the network and OD-node layers: engine.config.FIELD_ALIASES (translated here)
no_unit_labels = (cfg.f_nb_lanes,)       # the unit is in the label


def field_label(field):
    """Short label of a layer field (table headers and rows)"""
    return tr(cfg.FIELD_ALIASES[field][cfg.k_short]) if field in cfg.FIELD_ALIASES else field


def field_tooltip(field, scenario_type):
    """Full label of a layer field, with its unit for the scenario type (tooltips)"""
    from .engine import units
    label = tr(cfg.FIELD_ALIASES[field][cfg.k_full]) if field in cfg.FIELD_ALIASES else field
    return label if field in no_unit_labels else units.label(label, field, scenario_type)


def link_types(scenario_type):
    """{link type: name} of a scenario type (translated)"""
    from .engine import link_types
    return {code: tr(name) for code, name in link_types.link_types(scenario_type).items()}


# # Results styling ---------------------------------------------------:
# #     Fruin levels of service A to F then beyond (Q):
los_colors = ['#1a9641', '#a6d96a', '#ffffbf', '#fdae61', '#f46d43', '#d7191c', '#7b0000']
# #     Indicators of the cells layer proposed for the map (field: label):
cell_indicators = {             # followed by the unit of the scenario type
    cfg.f_density_max: tr('Max density'),
    cfg.f_density_peak: tr('Density at peak time'),
    cfg.f_pop_max: tr('Max population'),
    cfg.f_flow_rate_max: tr('Max flow rate'),
    cfg.f_queue_max: tr('Max queue'),
    cfg.f_clearance_time: tr('Clearance time'),
}
# #     Summary labels:
summary_labels = {
    cfg.s_paths: (tr('Paths'), 'int'),
    cfg.s_people: (tr('People assigned'), 'int'),
    cfg.s_no_route_pairs: (tr('OD pairs without route'), 'int'),
    cfg.s_same_od_pairs: (tr('OD pairs with the same origin and destination'), 'int'),
    cfg.s_people_not_assigned: (tr('People not assigned'), 'int'),
    cfg.s_static_max: (tr('Max static assignment on a section (ppl)'), 'int'),
    cfg.s_clearance_time: (tr('Clearance time'), 'time'),
    cfg.s_stuck: (tr('Opposite flows blocked'), 'bool'),
    cfg.s_peak_time: (tr('Peak time'), 'time'),
    cfg.s_peak_population: (tr('People in the network at peak time'), 'int'),
    cfg.s_max_queue: (tr('Max people queuing'), 'int'),
    cfg.s_time_with_queue: (tr('Time with queues'), 'time'),
}
