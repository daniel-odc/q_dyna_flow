#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
/***************************************************************************
 Q Dyna Flow
 Global variables declarations (user interface)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/

"""

# # Built-in/Generic Imports:
import os
from os.path import join

# # Libs:
try:
    from qgis.PyQt.QtGui import QPixmap, QColor
    pyqt_import = True
except ImportError:
    print('could not import "qgis.PyQt.QtGui" from zDeclarations')
    pyqt_import = False

from .engine.translation import tr

path_plugin = os.path.dirname(os.path.realpath(__file__))
path_ui = join(path_plugin, 'ui')

version = 0.1
# # To run tests at startup. For debugging only
run_tests = True #False  #
user = path_plugin.split('\\')[2]
if user != 'dmarin':
    run_tests = False

author = "OpenDC"
app_name = 'QDynaFlow'
log_tag = 'QDynaFlow'     # tab of the QGIS log messages panel

# # Default styles of the scenario layers (used when the layer has no .qml of its own) ----:
dir_styles = join(path_plugin, 'styles')
styles = {'network': join(dir_styles, 'network.qml'), 'network_cars': join(dir_styles, 'network_cars.qml'),
          'manual_path': join(dir_styles, 'manual_path.qml'), 'manual_route': join(dir_styles, 'manual_route.qml'),
          'od_nodes': join(dir_styles, 'od_nodes.qml'), 'stop_and_go': join(dir_styles, 'stop_and_go.qml'),
          'static': join(dir_styles, 'static.qml'), 'static_per_direction': join(dir_styles, 'static_per_direction.qml')}
# #     network attributes shown on the map (Network tab): symbology only, classes computed from the layer values
attribute_styles = {field: join(dir_styles, f'network_{field}.qml')
                    for field in ('type', 'speed', 'fr_1w', 'fr_2w', 'throughput', 'nb_lanes', 'max_density', 'width',
                                  'area', 'pop_init', 'z_start', 'z_end')}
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
    'eye': join(dir_icons, 'eye-50.png'),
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
no_unit_labels = ('nb_lanes',)       # the unit is in the label


def field_label(field):
    """Short label of a layer field (table headers and rows)"""
    from .engine import config as cfg
    return tr(cfg.FIELD_ALIASES[field][cfg.k_short]) if field in cfg.FIELD_ALIASES else field


def field_tooltip(field, scenario_type):
    """Full label of a layer field, with its unit for the scenario type (tooltips)"""
    from .engine import config as cfg, units
    label = tr(cfg.FIELD_ALIASES[field][cfg.k_full]) if field in cfg.FIELD_ALIASES else field
    return label if field in no_unit_labels else units.label(label, field, scenario_type)


def link_types(scenario_type):
    """{link type: name} of a scenario type (translated)"""
    from .engine import config as cfg, units
    return {code: tr(name) for code, name in cfg.LINK_TYPES[units.base_type(scenario_type)].items()}


# # Results styling ---------------------------------------------------:
# #     Fruin levels of service A to F then beyond (Q):
los_colors = ['#1a9641', '#a6d96a', '#ffffbf', '#fdae61', '#f46d43', '#d7191c', '#7b0000']
# #     Indicators of the cells layer proposed for the map (field: label):
cell_indicators = {             # followed by the unit of the scenario type
    'density_max': tr('Max density'),
    'density_peak': tr('Density at peak time'),
    'pop_max': tr('Max population'),
    'flow_rate_max': tr('Max flow rate'),
    'queue_max': tr('Max queue'),
    'clearance_time': tr('Clearance time'),
}
# #     Summary labels:
summary_labels = {
    'paths': (tr('Paths'), 'int'),
    'people': (tr('People assigned'), 'int'),
    'no_route_pairs': (tr('OD pairs without route'), 'int'),
    'same_od_pairs': (tr('OD pairs with the same origin and destination'), 'int'),
    'people_not_assigned': (tr('People not assigned'), 'int'),
    'static_max': (tr('Max static assignment on a section (ppl)'), 'int'),
    'clearance_time': (tr('Clearance time'), 'time'),
    'stuck': (tr('Opposite flows blocked'), 'bool'),
    'peak_time': (tr('Peak time'), 'time'),
    'peak_population': (tr('People in the network at peak time'), 'int'),
    'max_queue': (tr('Max people queuing'), 'int'),
    'time_with_queue': (tr('Time with queues'), 'time'),
}
