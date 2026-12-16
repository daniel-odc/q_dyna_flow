# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 Main logic: project and current scenario shared by the scenario list and the tabs
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/
"""
import html
import os
import logging
from pathlib import Path

from qgis.core import Qgis, QgsApplication, QgsMessageLog
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices, QIcon, QPixmap
from qgis.PyQt.QtWidgets import QAction, QFrame, QMenuBar, QScrollArea

from .engine import config as cfg, Project, QDynaFlowError, link_types, units
from . import plugin_settings
from .plugin_settings import PluginSettings
from .matrix_settings import MatrixSettings, apply_settings as apply_matrix_settings
from .network_settings import NetworkSettings
from .simulation_settings import SimulationSettings
from .symbology_settings import SymbologySettings
from .q_dyna_flow_dialog import QDynaFlowDialog
from .scenario_list import ScenarioList
from .modules.project.tab import TabProject
from .modules.scenario.tab import TabScenario
from .modules.network.tab import TabNetwork
from .modules.demand.tab import TabDemand
from .modules.behaviour.tab import TabDynamicBehaviour, TabStaticBehaviour
from .modules.routes.tab import TabRoutes
from .modules.stop_and_go.tab import TabStopAndGo            # [stop and go]: the feature is in its own folder
from .modules.run.tab import TabRun
from .modules.results.tab import TabResults
from .engine.translation import QT_TR_NOOP
from .translation import tr
from . import help_dialog
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import ui_config as uicfg

# # Tab classes and the layouts of the main dialog receiving them:
TABS = {'project': (TabProject, 'layoutProject'), 'scenario': (TabScenario, 'layoutScenario'),
        'network': (TabNetwork, 'layoutNetwork'),
        'demand': (TabDemand, 'layoutDemand'),
        'static_behaviour': (TabStaticBehaviour, 'layoutStaticBehaviour'),
        'dynamic_behaviour': (TabDynamicBehaviour, 'layoutDynamicBehaviour'),
        'routes': (TabRoutes, 'layoutRoutes'), 'stop_and_go': (TabStopAndGo, 'layoutStopGo'),
        'run': (TabRun, 'layoutRun'), 'results': (TabResults, 'layoutResults')}
# # Advanced modules (menu and tabs hidden by default, for specific users): {key: (menu entry, tab of the dialog)}
ADVANCED_MODULES = {'static_behaviour': (QT_TR_NOOP('Static behaviour'), 'tabStaticBehaviour'),
                    'dynamic_behaviour': (QT_TR_NOOP('Dynamic behaviour'), 'tabDynamicBehaviour'),
                    'routes': (QT_TR_NOOP('Routes'), 'tabRoutes'),
                    'stop_and_go': (QT_TR_NOOP('Stop and go'), 'tabStopGo')}
LEVELS = {logging.ERROR: Qgis.Critical, logging.WARNING: Qgis.Warning}


class MessageLogHandler(logging.Handler):
    """Sends the engine logs to the QGIS message log (thread safe: runs log from the task threads)"""

    def emit(self, record):
        QgsMessageLog.logMessage(self.format(record), uicfg.log_tag, LEVELS.get(record.levelno, Qgis.Info))


class UiLogic:
    """
    Main logic: holds the project and the current scenario, and refreshes the scenario list and the tabs
    :param iface: QGIS interface
    """

    def __init__(self, iface=None):
        self.iface = iface
        link_types.set_user_dir(plugin_settings.settings_path().parent)    # link types and curves of the user
        apply_matrix_settings()                                             # format of the OD matrix files
        self.dlg = QDynaFlowDialog()
        self.dlg.logic = self           # keeps this object alive with the dock widget
        self.project = None
        self.current_name = None
        self.routes = {}                # {scenario: Routes} computed in this session
        self.results = {}               # {scenario: Results} run in this session
        self.scenario_list = None
        self.tabs = {}

        # # Engine logs -> QGIS message log -> log panel:
        logger = logging.getLogger(__package__)
        logger.handlers = [h for h in logger.handlers if type(h).__name__ != MessageLogHandler.__name__]
        logger.addHandler(MessageLogHandler())
        logger.setLevel(logging.INFO)
        logger.propagate = False        # QGIS log only, not the root handlers added by other plugins


    @property
    def current_scenario(self):
        return self.project.scenarios.get(self.current_name) if self.project is not None else None

    def _startup_tests(self):
        """Debugging (ui_config.run_tests): opens, when the panel opens, the project of the folder given by the
        QDYNAFLOW_STARTUP_PROJECT environment variable, to avoid choosing it each time"""
        folder = os.environ.get('QDYNAFLOW_STARTUP_PROJECT')
        if folder:
            self.open_project(folder=folder)


    def build_ui(self):
        """Adds the menu, the scenario list and the tabs to the dock widget"""
        menu_bar = QMenuBar(self.dlg)
        menus = {
            tr('Project'): [(tr('New project...'), self.new_project, 'folder'),
                            (tr('Open project...'), self.open_project, 'file'),
                            (tr('Close'), self.dlg.close, 'quit')],
            tr('View'): [],
            tr('Settings'): [(tr('Plugin settings...'), self.menu_settings,
                              QgsApplication.getThemeIcon('/mActionOptions.svg')),
                             (tr('Simulation settings...'), self.menu_simulation_settings,
                              QgsApplication.getThemeIcon('/propertyicons/settings.svg')),
                             (tr('Network settings...'), self.menu_network_settings, 'network'),
                             (tr('Matrix settings...'), self.menu_matrix_settings,
                              QgsApplication.getThemeIcon('/mActionOpenTable.svg')),
                             (tr('Symbology settings...'), self.menu_symbology_settings,
                              QgsApplication.getThemeIcon('/propertyicons/symbology.svg'))],
            tr('Advanced modules'): [],
            tr('Help'): [(tr('User guide'), self.menu_help, 'help')],
        }
        for title, actions in menus.items():
            menu = menu_bar.addMenu(title)
            for label, function, icon in actions:
                action = QAction(QIcon(uicfg.icons[icon]) if isinstance(icon, str) else icon, label, self.dlg)
                action.triggered.connect(function)
                menu.addAction(action)
            if title == tr('View'):
                self.action_scenarios = menu.addAction(tr('Scenario list'))
            if title == tr('Advanced modules'):
                self._add_advanced_actions(menu)
        self.action_scenarios.setCheckable(True)
        self.action_scenarios.setChecked(True)
        self.action_scenarios.toggled.connect(self.show_scenarios)
        self.dlg.mainLayout.setMenuBar(menu_bar)

        self.dlg.pushClearLog.setIcon(QIcon(uicfg.icons['clear']))
        self.dlg.pushClearLog.clicked.connect(self.dlg.textLog.clear)

        # # Footer:
        self.dlg.footerVersion.setText(uicfg.footer['version'])
        self.dlg.footerAuthor.setText(uicfg.footer['author'])
        self.dlg.footerDisclaimer.setText(uicfg.footer['disclaimer'])
        self.dlg.footerDisclaimer.setWordWrap(True)             # (on one line it set the width of a narrow panel)
        self.dlg.footerIcon.setPixmap(uicfg.footer['icon'])

        # # Scenario list and tabs:
        self.scenario_list = ScenarioList(self)
        self.dlg.layoutScenarios.addWidget(self.scenario_list)
        self.dlg.splitterSide.setStretchFactor(1, 1)            # extra width to the tabs
        self.dlg.splitterSide.setCollapsible(1, False)          # the list can be collapsed, the tabs never
        self.dlg.splitterSide.splitterMoved.connect(self._scenarios_moved)
        for key, (tab_class, layout) in TABS.items():
            self.tabs[key] = tab_class(self)
            # # In a scroll area: a tab widget is at least as large as its largest tab (shown or not), which made the
            # # panel, and the QGIS window with it, larger than a laptop screen; the tabs now scroll when too small
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)                     # the tab fills the area when there is room
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setWidget(self.tabs[key])
            getattr(self.dlg, layout).addWidget(scroll)
        QgsApplication.messageLog().messageReceived.connect(self._log)

        self.refresh_ui()

        # # Run tests:
        if uicfg.run_tests:
            self._startup_tests()

        self.dlg.closingPlugin.connect(self.shutdown)
        return self.dlg

    def shutdown(self):
        """The plugin panel is closed: what the tabs put on the map canvas (the time label of the video) is removed"""
        for tab in self.tabs.values():
            if hasattr(tab, 'shutdown'):
                tab.shutdown()

    def show_scenarios(self, visible):
        """Shows the scenario list with its maximum width (longest name), or collapses it"""
        total = sum(self.dlg.splitterSide.sizes())
        width = self.scenario_list.maximumWidth() if visible else 0
        self.dlg.splitterSide.setSizes([width, max(total - width, 1)])

    def _scenarios_moved(self):
        """Keeps the View menu in line with the list collapsed / opened with the splitter"""
        self.action_scenarios.blockSignals(True)
        self.action_scenarios.setChecked(self.dlg.splitterSide.sizes()[0] > 0)
        self.action_scenarios.blockSignals(False)

    def _log(self, message, tag, level):
        """Messages of the plugin in the log console: warnings in orange, errors in red"""
        if tag != uicfg.log_tag:
            return
        color = {Qgis.Warning: uiu.status_color('warning'), Qgis.Critical: uiu.status_color('error')}.get(level)
        if color is None:
            self.dlg.textLog.appendPlainText(message)
        else:
            self.dlg.textLog.appendHtml(f'<span style="color:{color.name()}">'
                                        f'{html.escape(message).replace(chr(10), "<br>")}</span>')

    # # Project ---------------------------------------------------------------
    def _set_project(self, load, message=None):
        """Sets the project returned by `load()` (wait box with `message`, errors shown); returns True if set"""
        with uiu.busy(self.dlg, message or tr('Loading the project...')):
            try:
                project = load()
            except (QDynaFlowError, OSError, ValueError, KeyError) as error:
                uiu.show_message(self.dlg, tr('Project not loaded: {error}').format(error=error), error=True)
                return False
            self.project, self.routes, self.results = project, {}, {}
            logging.getLogger(__package__).info(tr('Project {folder}: {count} scenario(s)').format(
                folder=project.folder, count=len(project.scenarios)))
            self.select_scenario(self._first_scenario())
        return True

    def _first_scenario(self):
        return next(iter(self.project.ordered_names()), None)

    def new_project(self):
        """Closes the current project (cleared from the tabs) and opens the "New project" frame of the Project tab"""
        self.project, self.current_name, self.routes, self.results = None, None, {}, {}
        self.refresh_ui()
        self.dlg.tabAll.setCurrentWidget(self.dlg.tabProject)
        self.tabs['project'].show_new_project()

    def create_project(self, folder, name, crs):
        """Creates and opens a project; returns True if created"""
        replace = tr('This folder already holds a project: replace its project file?')
        if (Path(folder) / cfg.PROJECT_FILE).is_file() and not uiu.ask_yes_no(self.dlg, replace):
            return False
        return self._set_project(lambda: Project.create(folder, name, crs), tr('Creating the project...'))

    def open_project(self, folder=None):
        if not folder:                      # menu: `triggered` passes checked=False
            folder = uiu.select_folder(self.dlg, tr('Folder of the project'))
        if folder:
            self._set_project(lambda: Project.load(folder))

    def update_project(self, names=None, current=..., refresh=True):
        """
        Saves the project after a change
        :param names: scenarios to save (None: all, []: project file only)
        :param current: new current scenario (unchanged by default)
        :param refresh: refresh the scenario list and all tabs
        """
        try:
            self.project.save(names)
        except OSError as error:
            uiu.show_message(self.dlg, tr('Project not saved: {error}').format(error=error), error=True)
        for cache in (self.routes, self.results):
            for name in set(cache) - set(self.project.scenarios):
                del cache[name]
        if current is not ...:
            self.current_name = current if current is not None else self._first_scenario()
        if refresh:
            self.refresh_ui()

    def new_scenario(self, source=None):
        """Opens the "New scenario" frame of the Scenario tab (copy of the scenario `source` if given)"""
        self.dlg.tabAll.setCurrentWidget(self.dlg.tabScenario)
        self.tabs['scenario'].show_new(source)

    @uiu.waiting(tr('Renaming the scenario...'))
    def rename_scenario(self, name, new_name):
        """Renames a scenario, its folder and its result files (their layers removed from the map first)"""
        self.project.check_name(new_name)
        for path in self.project.result_files(name):
            ql.remove_file_layers(path)
        self.project.rename(name, new_name)
        self.update_project(names=[new_name], current=new_name)

    @uiu.waiting(tr('Loading the scenario...'))
    def select_scenario(self, name):
        """Makes the scenario current and adds its network and OD-node layers to the map"""
        self.current_name = name
        with ql.showing():                                  # the network and the OD nodes stay shown together
            self.tabs['network'].load_layers()
            self.refresh_ui()
            self.tabs['network'].zoom_to_network()

    def show_results(self, name):
        self.tabs['results'].select(name)
        self.dlg.tabAll.setCurrentWidget(self.dlg.tabResults)

    # # Refresh -----------------------------------------------------------------
    def refresh_ui(self):
        p = self.project
        self.dlg.labelProject.setText(p.name if p is not None else tr('No project: create or open one.'))
        self.dlg.labelProjectPath.setText(str(p.folder) if p is not None else '')
        self._show_scenario_header()
        self.scenario_list.refresh_ui()
        self.update_all_tabs()

    def _show_scenario_header(self):
        """The current scenario at the top of every tab: the icon of its type (cars, pedestrians) and its name"""
        scenario = self.current_scenario
        icon = QPixmap()
        if scenario is not None:
            cars = units.base_type(scenario.type) == cfg.k_cars
            icon = QPixmap(uicfg.path_icons['car' if cars else 'pedestrian']).scaledToHeight(
                20, Qt.SmoothTransformation)
        self.dlg.labelScenarioIcon.setPixmap(icon)
        self.dlg.labelScenarioIcon.setToolTip(tr('Scenario type: {type}').format(type=scenario.type)
                                              if scenario is not None else '')
        self.dlg.labelScenario.setText(scenario.name if scenario is not None else '')

    def update_all_tabs(self, exclude=None):
        for tab in self.tabs.values():
            if tab is not exclude:
                tab.refresh_ui()

    def apply_theme(self):
        """Applies the theme of the plugin settings (dock widget style, status colours, plots)"""
        self.dlg.apply_theme()
        self.refresh_ui()

    # # Menu ----------------------------------------------------------------------
    def _add_advanced_actions(self, menu):
        """One checkable entry per advanced module: its tab is shown when ticked (saved in the plugin settings)"""
        self.advanced_actions = {}
        shown = set(plugin_settings.get('advanced_modules') or [])
        for key, (label, tab) in ADVANCED_MODULES.items():
            action = menu.addAction(tr(label))
            action.setCheckable(True)
            action.setChecked(key in shown)
            action.toggled.connect(lambda checked, key=key: self.show_advanced_module(key, checked))
            self.advanced_actions[key] = action
            self._set_tab_visible(tab, key in shown)

    def _set_tab_visible(self, tab, visible):
        tabs = self.dlg.tabAll
        tabs.setTabVisible(tabs.indexOf(getattr(self.dlg, tab)), visible)

    def show_advanced_module(self, key, shown):
        """Shows (and selects) or hides the tab of an advanced module; the choice is saved"""
        tab = ADVANCED_MODULES[key][1]
        self._set_tab_visible(tab, shown)
        if shown:
            self.dlg.tabAll.setCurrentWidget(getattr(self.dlg, tab))
        kept = [k for k, action in self.advanced_actions.items() if action.isChecked()]
        plugin_settings.set('advanced_modules', kept)

    def menu_settings(self):
        PluginSettings(self).exec_()

    def menu_simulation_settings(self):
        if self.current_scenario is None:
            uiu.show_message(self.dlg, tr('Select a scenario first.'), error=True)
            return
        SimulationSettings(self).exec_()

    def menu_network_settings(self):
        NetworkSettings(self).exec_()

    def menu_matrix_settings(self):
        MatrixSettings(self).exec_()

    def menu_symbology_settings(self):
        SymbologySettings(self).exec_()

    def menu_help(self):
        QDesktopServices.openUrl(QUrl(help_dialog.user_guide_url()))                  # in the plugin language
