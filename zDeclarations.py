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
app_name = 'Q Dyna Flow'
log_tag = 'Q Dyna Flow'     # tab of the QGIS log messages panel

# # Default styles of the scenario layers (used when the layer has no .qml of its own) ----:
dir_styles = join(path_plugin, 'styles')
styles = {'network': join(dir_styles, 'network.qml'), 'od_nodes': join(dir_styles, 'od_nodes.qml'),
          'static': join(dir_styles, 'static.qml'), 'static_per_direction': join(dir_styles, 'static_per_direction.qml')}

# # Plugin icons ----------------------------------------------------:
dir_icons = join(path_plugin, 'icons')

path_icons = {
    'add': join(dir_icons, 'add-40.png'),
    'apply': join(dir_icons, 'apply-67.png'),
    'cancel': join(dir_icons, 'cancel-50.png'),
    'copy': join(dir_icons, 'file-50.png'),
    'export': join(dir_icons, 'export-50.png'),
    'file': join(dir_icons, 'file-50.png'),
    'fix': join(dir_icons, 'fix-50.png'),
    'folder': join(dir_icons, 'folder-50.png'),
    'help': join(dir_icons, 'help-50.png'),
    'import': join(dir_icons, 'upload-50.png'),
    'map': join(dir_icons, 'map-64.png'),
    'pick': join(dir_icons, 'gps-50.png'),
    'quit': join(dir_icons, 'quit-50.png'),
    'refresh': join(dir_icons, 'refresh-50.png'),
    'remove': join(dir_icons, 'remove-48.png'),
    'rename': join(dir_icons, 'fix-50.png'),
    'run': join(dir_icons, 'next-50.png'),
    'update': join(dir_icons, 'update-50.png'),
    'odc': join(dir_icons, 'odc_green-16.png'),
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
# #     labels of the fields of the network and OD-node layers (followed by the unit of the scenario type)
field_labels = {
    'id': tr('Id'), 'name': tr('Name'), 'status': tr('Status (disabled if set)'), 'type': tr('Type (0 = connector)'),
    'width': tr('Width'), 'nb_lanes': tr('Number of lanes'), 'max_density': tr('Max density'),
    'fr_1w': tr('Flow rate 1 way'), 'fr_2w': tr('Flow rate 2 ways'), 'throughput': tr('Throughput per lane'),
    'speed': tr('Free speed'), 'area': tr('Area'), 'pop_init': tr('Initial population'),
    'one_way': tr('One way (drawing direction)'), 'z_start': tr('Z start'), 'z_end': tr('Z end'),
    'od_id': tr('OD id (ids of the OD matrix)'),
}
no_unit_labels = ('nb_lanes',)       # the unit is in the label


def field_label(field, scenario_type):
    """Label of a layer field, with its unit for the scenario type"""
    from .engine import units
    label = field_labels.get(field, field)
    return label if field in no_unit_labels else units.label(label, field, scenario_type)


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
