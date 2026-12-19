import ast
import csv
import os
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from string import Formatter
from time import monotonic
from types import SimpleNamespace
from unittest.mock import patch

from qgis.core import Qgis, QgsApplication, QgsCoordinateReferenceSystem, QgsSettings
from qgis.PyQt.QtCore import QDir, QEvent, QMimeData, QPoint, QPointF, QSettings, Qt, QTimer, QUrl
from qgis.PyQt.QtGui import QDragEnterEvent, QDropEvent, QMouseEvent
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QFileDialog, QMainWindow

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent))
package = import_module(ROOT.name)
logic = import_module(f"{ROOT.name}.importer")
gui = import_module(f"{ROOT.name}.dialog")
i18n = import_module(f"{ROOT.name}.localization")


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
        # Initialize the user database as the QGIS desktop application does.
        result = cls.app.createDatabase()
        if isinstance(result, tuple):
            created, message = result
            assert created, message
        else:
            assert result, "Could not initialize the user database"
        cls.registry = cls.app.coordinateReferenceSystemRegistry()

    def setUp(self):
        settings = QgsSettings()
        settings.setValue("locale/overrideFlag", True)
        settings.setValue("locale/userLocale", "ru_RU")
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
        crs = QgsCoordinateReferenceSystem.fromProj(
            f"+proj=tmerc +lat_0=0 +lon_0=27.123 +k=1 +x_0={offset} "
            "+y_0=0 +ellps=GRS80 +units=m +no_defs"
        )
        return logic.to_wkt(crs, multiline=True)

    def write_csv(self, rows, delimiter=";", extra_headers=()):
        with self.source.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=delimiter)
            writer.writerow(("FullName", "ShortName", "Epsg", "OgcWkt", *extra_headers))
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

    def test_optional_fields_and_information_column(self):
        self.write_csv([
            ("With & info", "", "200", self.custom_wkt, "1", " <b>literal</b> ", "first\nsecond", ""),
            ("Without info", "", "100", self.custom_wkt, "2", " ", "", ""),
        ], extra_headers=("iD", " Custom & label ", "Notes", "Empty"))
        first, second = logic.read_entries(self.source)
        self.assertEqual(first.optional_fields, (
            ("Custom & label", "<b>literal</b>"), ("Notes", "first\nsecond"),
        ))
        self.assertEqual(second.optional_fields, ())

        dialog = gui.ImportDialog()
        self.addCleanup(dialog.close)
        dialog.show()
        dialog.load_file(self.source)
        self.wait_for_dialog(dialog)
        table = dialog.table
        table.sortItems(1, Qt.SortOrder.AscendingOrder)

        empty, described = (table.topLevelItem(row) for row in range(2))
        self.assertEqual(empty.text(gui.INFO_COLUMN), "")
        self.assertTrue(empty.icon(gui.INFO_COLUMN).isNull())
        self.assertEqual(empty.toolTip(gui.INFO_COLUMN), "")
        self.assertEqual(described.text(gui.INFO_COLUMN), "")
        icon = described.icon(gui.INFO_COLUMN)
        self.assertFalse(icon.isNull())
        self.assertFalse(icon.pixmap(table.iconSize()).isNull())

        def click_info(row):
            header = table.header()
            x = header.sectionViewportPosition(gui.INFO_COLUMN) + 10
            y = table.visualItemRect(table.topLevelItem(row)).center().y()
            QTest.mouseClick(table.viewport(), Qt.MouseButton.LeftButton, pos=QPoint(x, y))

        with patch.object(gui, "CrsInfoDialog") as info_dialog:
            click_info(0)
        info_dialog.assert_not_called()

        captured = []

        def capture(window):
            document = window.browser.document()
            columns = document.rootFrame().childFrames()[0]
            captured.extend((columns.columns(), document.toPlainText()))

        with patch.object(gui.CrsInfoDialog, "exec", new=capture):
            click_info(1)
        self.assertEqual(captured[0], 2)
        for text in ("With & info", "Custom & label: <b>literal</b>", "Notes: first\nsecond"):
            self.assertIn(text, captured[1])
        self.assertNotIn("Empty", captured[1])
        self.assertFalse(dialog.import_button.isEnabled())

    def test_packaged_example_has_no_information(self):
        dialog = gui.ImportDialog()
        self.addCleanup(dialog.close)
        dialog.load_file(ROOT / "data" / "Example.csv")
        self.wait_for_dialog(dialog)
        table = dialog.table
        self.assertGreater(table.topLevelItemCount(), 0)
        for row in range(table.topLevelItemCount()):
            item = table.topLevelItem(row)
            self.assertEqual(item.optional_fields, ())
            self.assertTrue(item.icon(gui.INFO_COLUMN).isNull())
            self.assertEqual(item.toolTip(gui.INFO_COLUMN), "")

    def test_gsk_optional_information_if_available(self):
        source = ROOT / "data" / "GSK-2011_CRS.csv"
        if not source.is_file():
            self.skipTest("Local GSK-2011 CSV is not in the repository")
        details = dict(logic.read_entries(source)[0].optional_fields)
        self.assertEqual(details["Geodetic CRS"], "GSK-2011")
        self.assertEqual(details["Data source"], "EPSG")
        self.assertNotIn("Id", details)
        self.assertNotIn("OgcWkt", details)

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

    def test_non_crs_wkt_is_rejected(self):
        entry = logic.Entry(2, "Operation", "", 'CONVERSION["Identity",METHOD["Affine parametric transformation",ID["EPSG",9624]]]')
        self.assertTrue(entry.validation_error())
        result = logic.import_entries([entry])
        self.assertEqual(result.skipped[0].reason, logic.Reason.INVALID)
        self.assertEqual(self.registry.userCrsList(), [])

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
        self.assertEqual(result.added, 2, [(x.entry.name, x.reason, x.entry.crs().authid()) for x in result.skipped])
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

    def wait_for_dialog(self, dialog, timeout=20):
        deadline = monotonic() + timeout
        while dialog._job is not None and monotonic() < deadline:
            QTest.qWait(5)
        self.assertIsNone(dialog._job)
        self.assertTrue(dialog.progress.isHidden())
        self.assertTrue(dialog.drop_zone.isEnabled())
        self.assertTrue(dialog.table.isEnabled())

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
        self.assertFalse(dialog.progress.isHidden())
        self.assertEqual(dialog.progress.maximum(), 0)
        self.assertFalse(dialog.drop_zone.isEnabled())
        self.assertFalse(dialog.close())
        self.wait_for_dialog(dialog)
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
        self.wait_for_dialog(dialog)
        dialog.table.sortItems(1, Qt.SortOrder.AscendingOrder)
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
            self.assertFalse(dialog.progress.isHidden())
            self.assertFalse(dialog.import_button.isEnabled())
            self.wait_for_dialog(dialog)
        self.assertTrue(message.call_args.kwargs["offer_report"])
        self.assertIn("Повтор", report.read_text(encoding="utf-8"))
        self.source.write_text("Unexpected;Header\n", encoding="utf-8")
        with patch.object(dialog, "show_message") as message:
            dialog.load_file(self.source)
            self.wait_for_dialog(dialog)
        self.assertIn("Некорректная структура CSV", message.call_args.args[1])
        self.assertEqual(dialog.table.topLevelItemCount(), 0)

    def test_table_sort_resize_and_group_marks(self):
        self.write_csv([
            ("Delta", "", "32601", self.custom_wkt),
            ("Beta", "", "4326", self.custom_wkt),
            ("Alpha", "", "32", self.custom_wkt),
            ("Gamma", "", "5000", "bad"),
        ])
        dialog = gui.ImportDialog()
        self.addCleanup(dialog.close)
        dialog.show()
        dialog.load_file(self.source)
        self.wait_for_dialog(dialog)
        table = dialog.table
        header = table.header()
        alpha = table.topLevelItem(0)
        self.assertEqual(alpha.text(0), "Alpha")
        alpha.setCheckState(0, Qt.CheckState.Checked)

        def click_header(column):
            position = QPoint(header.sectionViewportPosition(column) + 25, header.height() // 2)
            QTest.mouseClick(header.viewport(), Qt.MouseButton.LeftButton, pos=position)

        def ordered_epsg():
            return [table.topLevelItem(row).text(1) for row in range(4)]

        click_header(1)
        order = ordered_epsg()
        expected = ["32", "4326", "5000", "32601"]
        self.assertIn(order, [expected, expected[::-1]])
        click_header(1)
        self.assertEqual(ordered_epsg(), order[::-1])
        self.assertEqual(alpha.checkState(0), Qt.CheckState.Checked)
        self.assertTrue(dialog.import_button.isEnabled())
        for column in (0, 1):
            old_width = header.sectionSize(column)
            boundary = header.sectionViewportPosition(column) + old_width - 1
            position = QPoint(boundary, header.height() // 2)
            QTest.mousePress(header.viewport(), Qt.MouseButton.LeftButton, pos=position)
            target = position + QPoint(15, 0)
            self.app.sendEvent(header.viewport(), QMouseEvent(
                QEvent.Type.MouseMove, QPointF(target), QPointF(header.viewport().mapToGlobal(target)),
                Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
            ))
            QTest.mouseRelease(header.viewport(), Qt.MouseButton.LeftButton, pos=target)
            self.assertGreater(header.sectionSize(column), old_width)

        dialog.clear_button.click()
        table.sortItems(1, Qt.SortOrder.AscendingOrder)

        def click_row(row, modifiers=Qt.KeyboardModifier.NoModifier):
            center = table.visualItemRect(table.topLevelItem(row)).center()
            QTest.mouseClick(table.viewport(), Qt.MouseButton.LeftButton, modifiers, center)

        click_row(0)
        click_row(3, Qt.KeyboardModifier.ControlModifier)
        self.assertEqual({item.text(0) for item in table.selectedItems()}, {"Alpha", "Delta"})
        self.assertFalse(dialog.import_button.isEnabled())
        QTest.keyClick(table, Qt.Key.Key_Space)
        self.assertTrue(dialog.import_button.isEnabled())
        QTest.keyClick(table, Qt.Key.Key_Space)
        self.assertFalse(dialog.import_button.isEnabled())
        click_row(0)
        click_row(2, Qt.KeyboardModifier.ShiftModifier)
        self.assertEqual({item.text(0) for item in table.selectedItems()}, {"Alpha", "Beta", "Gamma"})
        QTest.keyClick(table, Qt.Key.Key_Space)
        self.assertEqual([item.text(0) for row in range(4) if
                          (item := table.topLevelItem(row)).checkState(0) == Qt.CheckState.Checked],
                         ["Alpha", "Beta"])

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

    def test_ts_catalogs_are_complete(self):
        sources = {"_t": set(), "help_text": set()}
        for file in ROOT.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in sources:
                    sources[node.func.id].add(node.args[0].value)

        def fields(text):
            return {field for _, field, _, _ in Formatter().parse(text) if field is not None}

        self.assertEqual(len(i18n.LANGUAGES), 16)
        for code in i18n.LANGUAGES:
            with self.subTest(code=code):
                expected = sources["_t"] | (sources["help_text"] if code in {"ru", "en"} else set())
                translations = i18n.catalog(code)
                self.assertEqual(set(translations), expected)
                for source, translated in translations.items():
                    self.assertEqual(fields(source), fields(translated), source)

    def test_help_opens_packaged_example(self):
        for locale, button, help_title in [("ru_RU", "Справка", "Справка"), ("de_DE", "Hilfe", "Help"), ("pt_BR", "Ajuda", "Help"), ("sv_SE", "Help", "Help")]:
            # Simulate a fresh QGIS session for each interface language.
            with self.subTest(locale=locale), patch.object(i18n, "QgsSettings") as settings:
                settings.return_value.value.return_value = locale
                dialog = gui.ImportDialog()
                self.addCleanup(dialog.close)
                self.assertEqual(dialog.help_button.text(), button)
                before = len(self.registry.userCrsList())
                captured = []

                def open_example():
                    help_dialog = dialog.findChild(gui.HelpDialog)
                    captured.extend((help_dialog.windowTitle(), help_dialog.browser.toPlainText()))
                    help_dialog.browser.anchorClicked.emit(help_dialog.example_url)
                    captured.append(dialog._source)
                    help_dialog.load_button.click()

                with patch('{}.help_dialog.QDesktopServices.openUrl'.format(ROOT.name), return_value=True) as open_url:
                    QTimer.singleShot(0, open_example)
                    dialog.help_button.click()
                    open_url.assert_called_once_with(QUrl.fromLocalFile(str(ROOT / 'data' / 'Example.csv')))
                self.assertEqual(captured[0], help_title)
                for header in ("Epsg", "OgcWkt", "FullName", "ShortName"):
                    self.assertIn(header, captured[1])
                self.assertIn('Пробел' if locale == 'ru_RU' else 'Space', captured[1])
                self.assertIn(QDir.toNativeSeparators(str(ROOT / 'data' / 'Example.csv')), captured[1])
                self.assertIsNone(captured[2])
                self.wait_for_dialog(dialog)
                self.assertEqual(dialog._source, ROOT / "data" / "Example.csv")
                self.assertTrue(dialog.mark_button.isEnabled())
                self.assertFalse(dialog.import_button.isEnabled())
                self.assertEqual(len(self.registry.userCrsList()), before)

    def test_metadata_translations(self):
        metadata = QSettings(str(ROOT / 'metadata.txt'), QSettings.Format.IniFormat)
        # Qt 5 needs an explicit codec for UTF-8 INI values; Qt 6 defaults to UTF-8.
        if hasattr(metadata, 'setIniCodec'):
            metadata.setIniCodec('UTF-8')
        for field in ('name', 'description', 'about', 'tags'):
            for code in i18n.LANGUAGES:
                with self.subTest(field=field, code=code):
                    self.assertTrue(metadata.value(f'{field}[{code}]'))
        self.assertEqual(metadata.value('name[ru]'), 'Импорт систем координат')

    def test_workspace_csv_if_available(self):
        source = ROOT / "data" / "BaseCoordSysFromOpenSourceForQGIS.csv"
        if not source.is_file():
            self.skipTest("Local CSV sample is not in the repository")
        dialog = gui.ImportDialog()
        self.addCleanup(dialog.close)
        values = []
        dialog.progress.valueChanged.connect(values.append)
        dialog.load_file(source)
        self.wait_for_dialog(dialog, timeout=300)
        self.assertEqual(dialog.table.topLevelItemCount(), 562)
        valid = [entry for _, entry in dialog._eligible]
        self.assertTrue(any(0 < value < 562 for value in values))
        values.clear()
        dialog.mark_button.click()
        with patch.object(dialog, "finish_import", wraps=dialog.finish_import) as finished, patch.object(dialog, "show_message", return_value=False):
            dialog.import_button.click()
            self.wait_for_dialog(dialog, timeout=300)
            result = finished.call_args.args[0]
        print(f"Sample: {len(valid)} valid, {result.added} added, {len(result.skipped)} skipped", flush=True)
        self.assertTrue(any(0 < value < len(valid) for value in values))
        self.assertGreater(result.added, 0)
        self.assertEqual(len(valid), result.added + len(result.skipped))
        self.assertEqual(logic.import_entries(valid).added, 0)


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    unittest.main(verbosity=2)