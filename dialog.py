from pathlib import Path

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from .importer import CsvStructureError, _t, import_entries, read_entries


class CsvDropZone(QFrame):
    file_dropped = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("csvDropZone")
        self.setStyleSheet(
            "#csvDropZone { border: 1px solid palette(mid); border-radius: 8px; }"
        )
        self.setAcceptDrops(True)
        self.setMinimumHeight(3 * self.fontMetrics().lineSpacing())

        caption = QLabel(_t("Перетащите CSV-файл сюда"), self)
        caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        caption.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.browse_button = QPushButton(_t("Выбрать файл через Проводник…"), self)
        layout = QVBoxLayout(self)
        layout.addWidget(caption)
        layout.addWidget(self.browse_button, alignment=Qt.AlignmentFlag.AlignHCenter)

    @staticmethod
    def _csv_path(event):
        urls = event.mimeData().urls()
        if len(urls) == 1 and urls[0].isLocalFile():
            path = urls[0].toLocalFile()
            if Path(path).suffix.casefold() == ".csv":
                return path
        return None

    def dragEnterEvent(self, event):
        if self._csv_path(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        path = self._csv_path(event)
        if path:
            event.acceptProposedAction()
            self.file_dropped.emit(path)
        else:
            event.ignore()


class ImportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_t("Импорт систем координат из CSV"))
        self.resize(720, 520)
        self._source = None
        self._eligible = []

        self.drop_zone = CsvDropZone(self)
        self.drop_zone.browse_button.clicked.connect(self.browse)
        self.drop_zone.file_dropped.connect(self.load_file)

        self.table = QTreeWidget(self)
        self.table.setColumnCount(2)
        self.table.setHeaderLabels([_t("Имя СК"), _t("EPSG")])
        self.table.setRootIsDecorated(False)
        self.table.setAlternatingRowColors(True)
        self.table.setUniformRowHeights(True)
        header = self.table.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.itemChanged.connect(self.update_buttons)

        self.status = QLabel(self)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.mark_button = QPushButton(_t("Отметить все"), self)
        self.clear_button = QPushButton(_t("Снять отметки"), self)
        self.import_button = QPushButton(_t("Импорт"), self)
        self.mark_button.clicked.connect(lambda: self.set_marks(Qt.CheckState.Checked))
        self.clear_button.clicked.connect(
            lambda: self.set_marks(Qt.CheckState.Unchecked)
        )
        self.import_button.clicked.connect(self.run_import)

        buttons = QHBoxLayout()
        buttons.addWidget(self.mark_button)
        buttons.addWidget(self.clear_button)
        buttons.addStretch()
        buttons.addWidget(self.import_button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.drop_zone)
        layout.addWidget(self.table, 1)
        layout.addWidget(self.status)
        layout.addLayout(buttons)
        self.update_buttons()

    def browse(self):
        directory = str(self._source.parent) if self._source else ""
        path, _ = QFileDialog.getOpenFileName(
            self, _t("Выберите CSV-файл"), directory, _t("Файлы CSV (*.csv)")
        )
        if path:
            self.load_file(path)

    def load_file(self, path):
        self._source = None
        self._eligible.clear()
        self.table.clear()
        self.status.clear()
        self.update_buttons()

        source = Path(path).absolute()
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            entries = read_entries(source)
            errors = [entry.validation_error() for entry in entries]
        except CsvStructureError as error:
            message = _t("Некорректная структура CSV: {reason}").format(reason=error)
        except UnicodeError:
            message = _t("Не удалось прочитать CSV: ожидается кодировка UTF-8.")
        except OSError as error:
            message = _t("Не удалось открыть CSV: {reason}").format(reason=error)
        else:
            message = ""
        finally:
            QApplication.restoreOverrideCursor()
        if message:
            self.show_message(_t("CSV не загружен"), message)
            return

        self._source = source
        self.table.blockSignals(True)
        try:
            for entry, error in zip(entries, errors, strict=True):
                item = QTreeWidgetItem([entry.name or _t("Без имени"), entry.epsg])
                item.setCheckState(0, Qt.CheckState.Unchecked)
                if error:
                    tooltip = _t("Строка {line}: {reason}").format(
                        line=entry.line, reason=error
                    )
                    for column in (0, 1):
                        item.setToolTip(column, tooltip)
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
                else:
                    self._eligible.append((item, entry))
                self.table.addTopLevelItem(item)
        finally:
            self.table.blockSignals(False)

        self.status.setText(
            _t("{file} — записей: {total}, недоступно для выбора: {invalid}").format(
                file=source.name,
                total=len(entries),
                invalid=len(entries) - len(self._eligible),
            )
        )
        self.update_buttons()

    def set_marks(self, state):
        self.table.blockSignals(True)
        try:
            for item, _ in self._eligible:
                item.setCheckState(0, state)
        finally:
            self.table.blockSignals(False)
        self.update_buttons()

    def update_buttons(self):
        marked = sum(
            item.checkState(0) == Qt.CheckState.Checked for item, _ in self._eligible
        )
        self.mark_button.setEnabled(marked < len(self._eligible))
        self.clear_button.setEnabled(marked > 0)
        self.import_button.setEnabled(marked > 0)

    def run_import(self):
        selected = [
            entry
            for item, entry in self._eligible
            if item.checkState(0) == Qt.CheckState.Checked
        ]
        if not selected:
            return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            result = import_entries(selected)
        finally:
            QApplication.restoreOverrideCursor()
        self.set_marks(Qt.CheckState.Unchecked)

        message = result.summary()
        if result.skipped:
            message += "\n\n" + _t(
                "Сохранить список неимпортированных систем в report.txt?"
            )
        if self.show_message(
            _t("Импорт завершён"), message, offer_report=bool(result.skipped)
        ):
            self.save_report(result)

    def show_message(self, title, text, offer_report=False):
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(title)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(text)
        if offer_report:
            save = box.addButton(
                _t("Сохранить отчёт…"), QMessageBox.ButtonRole.AcceptRole
            )
            close = box.addButton(QMessageBox.StandardButton.Close)
            box.setDefaultButton(close)
            box.exec()
            return box.clickedButton() is save
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        box.exec()
        return False

    def save_report(self, result):
        path, _ = QFileDialog.getSaveFileName(
            self,
            _t("Сохранить отчёт"),
            str(self._source.with_name("report.txt")),
            _t("Текстовые файлы (*.txt)"),
        )
        if not path:
            return
        target = Path(path).absolute()
        try:
            if target.exists() and target.samefile(self._source):
                self.show_message(
                    _t("Отчёт не сохранён"),
                    _t("Нельзя записать отчёт поверх исходного CSV."),
                )
                return
            result.write_report(target, self._source)
        except OSError as error:
            self.show_message(
                _t("Отчёт не сохранён"),
                _t("Не удалось записать файл: {reason}").format(reason=error),
            )
        else:
            self.status.setText(_t("Отчёт сохранён: {path}").format(path=target))
