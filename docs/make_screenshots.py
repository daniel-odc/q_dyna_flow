"""
Screenshots of the QDynaFlow user interface, for the documentation, in one language.

    "C:\Program Files\QGIS 3.40.4\bin\python-qgis-ltr.bat" docs\make_screenshots.py <language> <project folder> [<output folder>]

<language>: en, fr... (a translation in i18n/). <project folder>: a QDynaFlow project with the scenario SCENARIO
(the test project centaure2). Run it once per language.

The images follow the user guide: the Project tab of a project without scenario (as just created), then the tabs of
its only scenario, SCENARIO (the other scenarios of the project are left out). The tabs of the advanced modules are
hidden, except the one of the module shown in their own images.

The project is copied to a temporary folder first (nothing of the original is changed) and the QGIS settings are
those of a temporary profile (the user's settings are neither read nor written). The plugin runs in a window that is
not shown on screen: QGIS map canvas on the left, the plugin panel on the right, as in QGIS.
Images: <output folder>/<language>/<name>.png of the plugin panel (or dialog) and, where the map shows what the panel
does, <name>_map.png of the map (default output folder: docs/images next to this script).
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np

LANGUAGE = sys.argv[1]
SOURCE = Path(sys.argv[2])
OUTPUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parent / 'images'
SCENARIO = 'sc02_ped Le Delta'          # scenario shown (pedestrians, with results and stop and go rules)
WINDOW = (2200, 1080)                   # size of the window: map (1200 x 1080) + panel
PANEL_WIDTH = 1000
SHOWN_PATH = r'C:\Projects\centaure2'     # folder shown for the project (not the temporary copy)
SHOWN_PROFILE = r'C:\Users\<user>\AppData\Roaming\QGIS\QGIS3'   # QGIS settings folder shown

TEMPORARY = Path(tempfile.mkdtemp(prefix='qdynaflow_screenshots_'))
os.environ['QGIS_CUSTOM_CONFIG_PATH'] = str(TEMPORARY / 'profile')     # settings of a temporary profile

from qgis.core import QgsApplication, QgsProject                         # noqa: E402
from qgis.gui import QgsCollapsibleGroupBox, QgsLayerTreeMapCanvasBridge, QgsMapCanvas    # noqa: E402
from qgis.PyQt.QtGui import QImage                                       # noqa: E402
from qgis.PyQt.QtCore import Qt                                          # noqa: E402
from qgis.PyQt.QtTest import QTest                                       # noqa: E402
from qgis.PyQt.QtWidgets import QLabel, QLineEdit, QMainWindow, QWidget  # noqa: E402

app = QgsApplication([], True)
app.initQgis()

PLUGINS = Path(__file__).resolve().parents[2]                           # folder of the plugins
sys.path.insert(0, str(PLUGINS))
from q_dyna_flow import translation                                      # noqa: E402

translation.language = lambda: LANGUAGE                                  # the language of the screenshots
translation.install()
from q_dyna_flow import q_dyna_flow_code as code                         # noqa: E402  (after the translation)
from q_dyna_flow.engine import Project                                   # noqa: E402

OUT = OUTPUT / LANGUAGE
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob('*.png'):                                             # (images of an older set)
    old.unlink()


def settle(rounds=10):
    """Events processed and the map drawn"""
    for _ in range(rounds):
        app.processEvents()
    canvas.refresh()                                    # (the canvas draws on a timer)
    for _ in range(rounds):
        app.processEvents()
    canvas.waitWhileRendering()
    QTest.qWait(500)                                    # (animations of the widget style: radio buttons...)


def hide_temporary_paths(widget):
    """The paths of the temporary copy and profile replaced by usual ones in the texts shown"""
    replaced = [(str(TEMPORARY / 'project'), SHOWN_PATH), (str(TEMPORARY / 'profile'), SHOWN_PROFILE)]
    for child in [widget] + widget.findChildren(QWidget):
        if isinstance(child, (QLabel, QLineEdit)):
            text = child.text()
            for old, new in replaced:
                text = text.replace(old, new).replace(old.lower(), new)
            if text != child.text():
                child.setText(text)


def map_image(margin=30):
    """Image of the map cut to what is drawn (with a margin)"""
    image = canvas.viewport().grab().toImage().convertToFormat(QImage.Format_RGB32)
    pixels = np.frombuffer(image.constBits().asstring(image.sizeInBytes()), np.uint8)
    pixels = pixels.reshape(image.height(), image.bytesPerLine())[:, :image.width() * 4]
    rows, columns = np.nonzero(pixels.reshape(image.height(), image.width(), 4)[:, :, :3].min(axis=2) < 250)
    if not len(rows):
        return image
    left, top = max(columns.min() - margin, 0), max(rows.min() - margin, 0)
    right = min(columns.max() + margin, image.width() - 1)
    bottom = min(rows.max() + margin, image.height() - 1)
    return image.copy(int(left), int(top), int(right - left + 1), int(bottom - top + 1))


def shot(name, widget=None, with_map=False):
    """Image of the plugin panel (or of `widget`), and of the map if `with_map` (<name>_map.png)"""
    widget = widget or panel
    settle()
    hide_temporary_paths(widget)
    widget.grab().save(str(OUT / f'{name}.png'))
    if with_map:
        map_image().save(str(OUT / f'{name}_map.png'))
    print(name, flush=True)


def dialog_shot(name, dialog):
    dialog.setAttribute(Qt.WA_DontShowOnScreen)
    dialog.show()
    settle()
    shot(name, dialog)
    dialog.close()


# # Window: map canvas and plugin panel -------------------------------------------------------------
window = QMainWindow()
window.setAttribute(Qt.WA_DontShowOnScreen)
canvas = QgsMapCanvas()
canvas.setCanvasColor(Qt.white)
window.setCentralWidget(canvas)
bridge = QgsLayerTreeMapCanvasBridge(QgsProject.instance().layerTreeRoot(), canvas)
iface = MagicMock()
iface.mapCanvas.return_value = canvas
iface.mainWindow.return_value = window
logic = code.UiLogic(iface)
panel = logic.build_ui()
window.addDockWidget(Qt.RightDockWidgetArea, panel)
window.resize(*WINDOW)
window.resizeDocks([panel], [PANEL_WIDTH], Qt.Horizontal)
window.show()


def show_advanced(key=None):
    """Only the tab of the advanced module `key` shown (none: the tabs of the advanced modules hidden; not saved)"""
    for module, (_, tab) in code.ADVANCED_MODULES.items():
        logic._set_tab_visible(tab, module == key)


show_advanced()

# # Project: a copy with the scenario SCENARIO only -------------------------------------------------------
folder = TEMPORARY / 'project'
shutil.copytree(SOURCE, folder, ignore=lambda path, names: [name for name in names if Path(path).name == 'scenarios'
                                                             and name != SCENARIO])
Project.load(folder).run_scenario(SCENARIO)                              # results up to date
held = TEMPORARY / 'held'                                                # (the scenario, out of the project at first)
held.mkdir()
shutil.move(str(folder / 'scenarios' / SCENARIO), str(held / SCENARIO))
refresh_ui = logic.refresh_ui


def refresh_shown_path():
    refresh_ui()
    logic.dlg.labelProjectPath.setText(SHOWN_PATH)


logic.refresh_ui = refresh_shown_path
tabs, d = logic.tabs, logic.dlg


def show_tab(widget):
    """A tab shown, its foldable boxes open"""
    d.tabAll.setCurrentWidget(widget)
    for box in widget.findChildren(QgsCollapsibleGroupBox):
        box.setCollapsed(False)
    settle()


# # The project as just created: no scenario
logic._set_project(lambda: Project.load(folder))
QgsProject.instance().setCrs(canvas.mapSettings().destinationCrs())
settle()
logic.dlg.textLog.clear()                                                # (paths of the temporary copy)
show_tab(d.tabProject)
shot('01_project')

# # Its scenario
shutil.move(str(held / SCENARIO), str(folder / 'scenarios' / SCENARIO))
logic._set_project(lambda: Project.load(folder))
logic.select_scenario(SCENARIO)
logic.scenario_list.refresh_ui()
settle()
logic.dlg.textLog.clear()
show_tab(d.tabScenario)
shot('02_scenario')
show_tab(d.tabNetwork)
tabs['network'].zoom_to_network()
shot('03_network', with_map=True)
show_tab(d.tabDemand)
demand_names = ['04_demand_od_matrix', '05_demand_od_profiles', '06_demand_profiles']
for index in range(tabs['demand'].tabsDemand.count()):
    tabs['demand'].tabsDemand.setCurrentIndex(index)
    shot(demand_names[index] if index < len(demand_names) else f'06_demand_{index}')
show_advanced('static_behaviour')
show_tab(d.tabStaticBehaviour)
shot('07_static_behaviour')
show_advanced('dynamic_behaviour')
show_tab(d.tabDynamicBehaviour)
shot('08_dynamic_behaviour')
show_advanced('routes')
show_tab(d.tabRoutes)
tabs['routes']._compute()
settle()
if tabs['routes'].pairs.pairs:
    tabs['routes'].pairs.select(tabs['routes'].pairs.pairs[0])
shot('09_routes', with_map=True)
show_advanced('stop_and_go')
show_tab(d.tabStopGo)
shot('10_stop_and_go')
show_advanced()
show_tab(d.tabRun)
shot('11_run')

# # Results --------------------------------------------------------------------------------------------
show_tab(d.tabResults)
results = tabs['results']
results.radioStatic.click()
results._zoom()
shot('12_results_static', with_map=True)
results.radioRoutes.click()
shot('13_results_routes', with_map=True)
results.tabsDynamic.setCurrentWidget(results.tabAggregated)
results.radioDensityMax.click()
results._zoom()
shot('14_results_dynamic', with_map=True)
results.tabsDynamic.setCurrentWidget(results.tabAnimated)
settle()
results.sliderVideo.setValue(results.sliderVideo.maximum() // 3)
shot('15_results_animated', with_map=True)

# # Settings dialogs -------------------------------------------------------------------------------------
dialog_shot('20_plugin_settings', code.PluginSettings(logic))
dialog_shot('21_simulation_settings', code.SimulationSettings(logic))
dialog_shot('22_network_settings', code.NetworkSettings(logic))
dialog_shot('23_matrix_settings', code.MatrixSettings(logic))
dialog_shot('24_symbology_settings', code.SymbologySettings(logic))

QgsProject.instance().clear()
shutil.rmtree(TEMPORARY, ignore_errors=True)
