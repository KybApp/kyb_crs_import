import csv
import os
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from qgis.core import Qgis, QgsApplication, QgsCoordinateReferenceSystem
from qgis.PyQt.QtCore import QMimeData, QPoint, QPointF, Qt, QUrl
from qgis.PyQt.QtGui import QDragEnterEvent, QDropEvent
from qgis.PyQt.QtWidgets import QFileDialog, QMainWindow

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent))
package = import_module(ROOT.name)
logic = import_module(f"{ROOT.name}.importer")
gui = import_module(f"{ROOT.name}.dialog")


class ImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.profile.cleanup)
        env = patch.dict(os.environ, {"QGIS_CUSTOM_CONFIG_PATH": cls.profile.name})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.app = QgsApplication([], True, cls.profile.name)
        cls.app.initQgis()
        cls.addClassCleanup(cls.app.exitQgis)
        print(f"QGIS {Qgis.QGIS_VERSION}", flush=True)
        assert Path(cls.app.qgisUserDatabaseFilePath()).resolve().is_relative_to(
            Path(cls.profile.name).resolve()
        ), f"Not an isolated QGIS profile: {cls.app.qgisUserDatabaseFilePath()}"
        cls.registry = cls.app.coordinateReferenceSystemRegistry()

    def setUp(self):
        self.files = tempfile.TemporaryDirectory()
        self.addCleanup(self.files.cleanup)
        self.folder = Path(self.files.name)
        self.source = self.folder / "systems.csv"
        self.addCleanup(self.clear_user_crs)
        self.custom_wkt = self.custom_definition(112345)

    def clear_user_crs(self):
        for crs in self.registry.userCrsList():
            self.registry.removeUserCrs(crs.id)

    @staticmethod
    def custom_definition(offset):
        return QgsCoordinateReferenceSystem.fromProj(
            f"+proj=tmerc +lat_0=0 +lon_0=27.123 +k=1 +x_0={offset} "
            "+y_0=0 +ellps=GRS80 +units=m +no_defs"
        ).toWkt(Qgis.CrsWktVariant.Wkt2_2019, True)

    def write_csv(self, rows, delimiter=";"):
        with self.source.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=delimiter)
            writer.writerow(("FullName", "ShortName", "Epsg", "OgcWkt"))
            writer.writerows(rows)

    def test_multiline_and_fallback_name(self):
        self.write_csv([("", "Местная СК", "", self.custom_wkt), ("Другая", "", "32603", "bad")], ",")
        first, second = logic.read_entries(self.source)
        self.assertEqual(first.name, "Местная СК")
        self.assertEqual(first.wkt, self.custom_wkt)
        self.assertEqual(first.line, 2)
        self.assertGreater(second.line, 3)
        self.assertFalse(first.validation_error())
        self.assertTrue(second.validation_error())

    def test_bad_structure(self):
        for data in (
            "", "Epsg;OgcWkt\n32603;WKT", "FullName;Epsg;OgcWkt\nName;123",
            'FullName;Epsg;OgcWkt\nName;123;"unclosed',
            "FullName;Epsg;OgcWkt;EPSG\n", "FullName;Epsg;OgcWkt\n",
        ):
            with self.subTest(data=data):
                self.source.write_text(data, encoding="utf-8")
                with self.assertRaises(logic.CsvStructureError):
                    logic.read_entries(self.source)

    def test_import_and_report(self):
        builtin = QgsCoordinateReferenceSystem("EPSG:4326").toWkt()
        variants = self.custom_definition(112346), self.custom_definition(112347)
        alias_wkt = self.custom_wkt.replace('PROJCRS["unknown"', 'PROJCRS["Alias"', 1)
        self.assertNotEqual(alias_wkt, self.custom_wkt)
        self.write_csv([
            ("Местная СК", "", "4326", self.custom_wkt),
            ("Другое имя", "", "", alias_wkt),
            ("местная ск", "", "", variants[0]),
            ("Встроенная", "", "", builtin),
            ("Другая СК", "", "4326", variants[1]),
        ])
        entries = logic.read_entries(self.source)
        self.assertEqual(self.registry.userCrsList(), [])
        result = logic.import_entries(entries)
        self.assertEqual(result.added, 2)
        self.assertEqual([x.reason for x in result.skipped], [
            logic.Reason.DUPLICATE, logic.Reason.NAME_CONFLICT, logic.Reason.DUPLICATE,
        ])
        self.assertEqual(logic.import_entries(entries).added, 0)
        self.assertEqual(len(self.registry.userCrsList()), 2)
        target = self.folder / "report.txt"
        result.write_report(target, self.source)
        self.assertIn(f"{entries[1].line}\tДругое имя\t", target.read_text(encoding="utf-8"))

    def test_save_failure(self):
        entry = logic.Entry(2, "Местная СК", "", self.custom_wkt)
        registry = SimpleNamespace(userCrsList=list, addUserCrs=lambda *args: -1)
        result = logic.import_entries([entry], registry)
        self.assertEqual(result.skipped[0].reason, logic.Reason.SAVE_FAILED)

    def test_dialog(self):
        self.write_csv([
            ("Местная СК", "", "123", self.custom_wkt),
            ("Ошибка", "", "456", "bad"),
            ("Повтор", "", "789", self.custom_wkt),
        ])
        dialog = gui.ImportDialog()
        self.addCleanup(dialog.close)
        self.assertGreaterEqual(dialog.drop_zone.minimumHeight(), 3 * dialog.drop_zone.fontMetrics().lineSpacing())
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(self.source), "")):
            dialog.drop_zone.browse_button.click()
        self.assertEqual(dialog.table.topLevelItemCount(), 3)
        self.assertFalse(dialog.import_button.isEnabled())
        mime = QMimeData()
        mime.setUrls([QUrl.fromLocalFile(str(self.source))])
        args = (Qt.DropAction.CopyAction, mime, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
        drag = QDragEnterEvent(QPoint(1, 1), *args)
        dialog.drop_zone.dragEnterEvent(drag)
        self.assertTrue(drag.isAccepted())
        drop = QDropEvent(QPointF(1, 1), *args)
        dialog.drop_zone.dropEvent(drop)
        self.assertTrue(drop.isAccepted())
        self.assertEqual(dialog.table.topLevelItem(0).text(1), "123")
        dialog.mark_button.click()
        self.assertTrue(dialog.import_button.isEnabled())
        self.assertEqual(dialog.table.topLevelItem(1).checkState(0), Qt.CheckState.Unchecked)
        dialog.clear_button.click()
        self.assertFalse(dialog.import_button.isEnabled())
        dialog.mark_button.click()
        report = self.folder / "report.txt"
        with (patch.object(dialog, "show_message", return_value=True) as message,
              patch.object(QFileDialog, "getSaveFileName", return_value=(str(report), ""))):
            dialog.import_button.click()
        self.assertTrue(message.call_args.kwargs["offer_report"])
        self.assertIn("Повтор", report.read_text(encoding="utf-8"))
        self.source.write_text("Unexpected;Header\n", encoding="utf-8")
        with patch.object(dialog, "show_message") as message:
            dialog.load_file(self.source)
        self.assertIn("Некорректная структура CSV", message.call_args.args[1])
        self.assertEqual(dialog.table.topLevelItemCount(), 0)

    def test_plugin_lifecycle(self):
        window = QMainWindow()
        menu = window.menuBar().addMenu("Plugins")
        iface = SimpleNamespace(
            mainWindow=lambda: window,
            addPluginToMenu=lambda _, action: menu.addAction(action),
            removePluginMenu=lambda _, action: menu.removeAction(action),
        )
        plugin = package.classFactory(iface)
        plugin.initGui()
        with patch.object(gui.ImportDialog, "exec") as execute:
            plugin.action.trigger()
        execute.assert_called_once()
        plugin.unload()
        self.assertEqual(menu.actions(), [])

    def test_workspace_csv_if_available(self):
        source = ROOT / "data" / "BaseCoordSysFromOpenSourceForQGIS.csv"
        if not source.is_file():
            self.skipTest("Local CSV sample is not in the repository")
        entries = logic.read_entries(source)
        self.assertEqual(len(entries), 562)
        valid = [entry for entry in entries if not entry.validation_error()]
        print(f"Sample validation: {len(valid)} valid", flush=True)
        result = logic.import_entries(valid)
        print(f"Sample: {len(valid)} valid, {result.added} added, {len(result.skipped)} skipped", flush=True)
        self.assertGreater(result.added, 0)
        self.assertEqual(len(valid), result.added + len(result.skipped))
        self.assertEqual(logic.import_entries(valid).added, 0)


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    unittest.main(verbosity=2)