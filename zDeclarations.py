#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
/***************************************************************************
 Q Dyna Flow
 Global variables declarations
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.0
    Date        :   2024-11-14
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/

"""

# # Built-in/Generic Imports:
import os
from os.path import join

# # Libs:
# import pandas as pd
try:
    from PyQt5.QtGui import QPixmap  # , QIcon,
    pyqt_import = True
except:
    print('could not import "PyQt5.QtGui" from zDeclarations')
    pyqt_import = False

path_plugin = os.path.dirname(os.path.realpath(__file__))

version = 0.0
author = "OpenDC"

# # Plugin icons ----------------------------------------------------:
path_icons = join(path_plugin, 'icons')
width_icon = 2000

path_icons = {
    'apply': join(path_icons, 'apply-67.png'),
    'cancel': join(path_icons, 'cancel-50.png'),
    'file': join(path_icons, 'file-50.png'),
    'help': join(path_icons, 'help-50.png'),
    'quit': join(path_icons, 'quit-50.png'),
    'refresh': join(path_icons, 'refresh-50.png'),
    'odc': join(path_icons, 'odc_green-16.png'),
}
icons = {}
if pyqt_import is True:
    for k, v in path_icons.items():
        icons[k] = QPixmap(v)

# # Plugin footers ---------------------------------------------------:
footer = {'version': f'Version {version}',
          'disclaimer': '<a target="_blank" href="https://icons8.com">All</a> icons by <a target="_blank" href="https://icons8.com">Icons8</a>',
          'author': 'Author: <a target="_blank" href="https://www.open-dc.com"> OpenDC </a>(info@open-dc.com)',
          'icon': icons['odc'].scaledToWidth(50),
          }

files_filters = ("All files (*)")  # Excel (*.xls *.xlsx *.xlsm);;

