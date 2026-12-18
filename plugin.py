from qgis.PyQt.QtCore import QT_VERSION

from .dialog import ImportDialog
from .localization import _t

if QT_VERSION >= 0x060000:
    from qgis.PyQt.QtGui import QAction
else:
    from qgis.PyQt.QtWidgets import QAction


class CrsImportPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.menu = _t("Импорт систем координат")

    def initGui(self):
        self.action = QAction(
            _t("Импорт систем координат из CSV…"), self.iface.mainWindow()
        )
        self.action.triggered.connect(self.open_dialog)
        self.iface.addPluginToMenu(self.menu, self.action)

    def unload(self):
        if self.action is not None:
            self.iface.removePluginMenu(self.menu, self.action)
            self.action.deleteLater()
            self.action = None

    def open_dialog(self):
        dialog = ImportDialog(self.iface.mainWindow())
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()
