# -*- coding: utf-8 -*-
"""
/***************************************************************************
 External UI called by main Q Dyna Flow

                              -------------------
    Project     :   QDynaFlow
    Version     :   0.0
    Date        :   2025-02-28
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/

"""
import os
import sys

from qgis.PyQt import QtWidgets, uic
# from qgis.PyQt.QtWidgets import QTableWidgetItem, QComboBox #QVBoxLayout, QWidget, QMessageBox #, QDialog, QLabel
from PyQt5.QtGui import QIcon #,  #QPixmap #,

# # Import the local libs:
from . import zDeclarations as zd

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), 'ui_external_widget.ui'))

class UiExternalWidget(QtWidgets.QDialog, FORM_CLASS):  # Docked widget
    """
    Documentation to complete
    """

    def __init__(self, parent=None, params={}):
        """Constructor."""
        super(UiExternalWidget, self).__init__(parent)
        self.setupUi(self)
        self.setWindowTitle('External widget title')

        # # Attributes ---------------------------------------------
        self.params = params

        # # Button icons -------------------------------------------
        self.pushValidate.setIcon(QIcon(zd.icons['apply']))
        self.pushCancel.setIcon(QIcon(zd.icons['cancel']))

        # # Connect actions to buttons -----------------------------
        self.pushValidate.clicked.connect(self.validate_clicked)
        self.pushCancel.clicked.connect(self.cancel_clicked)

        # # Logic --------------------------------------------------

    def validate_clicked(self):
        """
        TO IMPLEMENT
        :return:
        """
        print('Validation to implement')

        # # Unload UI:
        self.close()

        return True

    def cancel_clicked(self):
        """
        TO IMPLEMENT
        :return:
        """
        print('Cancellation to implement')

        # # Unload UI:
        self.close()

        return True


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = QtWidgets.QMainWindow()
    ui = UiExternalWidget()
    ui.setupUi(window)
    window.show()
    sys.exit(app.exec_())

