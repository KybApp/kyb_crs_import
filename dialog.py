from html import escape
from pathlib import Path

from qgis.core import QgsApplication
from qgis.PyQt.QtCore import QCollator, QElapsedTimer, QSize, Qt, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QCursor, QTextOption
from qgis.PyQt.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTextBrowser,
    QToolTip,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from .help_dialog import HelpDialog
from .importer import CsvStructureError, import_steps, read_steps
from .localization import _t

INFO_COLUMN = 2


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
        if self.isEnabled() and self._csv_path(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        path = self._csv_path(event)
        if self.isEnabled() and path:
            event.acceptProposedAction()
            self.file_dropped.emit(path)
        else:
            event.ignore()


class CrsItem(QTreeWidgetItem):
    def __init__(self, name, entry):
        epsg = entry.epsg
        super().__init__([name, epsg])
        self.optional_fields = entry.optional_fields
        self.setToolTip(
            INFO_COLUMN,
            _t("Показать описание")
            if self.optional_fields
            else _t("Информация отсутствует"),
        )
        try:
            self.epsg_key = (0, int(epsg))
        except ValueError:
            self.epsg_key = (1, epsg.casefold()) if epsg else (2, "")

    def __lt__(self, other):
        table = self.treeWidget()
        if table.sortColumn() == 1:
            return self.epsg_key < other.epsg_key
        if table.sortColumn() == INFO_COLUMN:
            has_info, other_has_info = (
                bool(self.optional_fields),
                bool(other.optional_fields),
            )
            if has_info != other_has_info:
                return has_info < other_has_info
        return table.collator.compare(self.text(0), other.text(0)) < 0


class CrsInfoDelegate(QStyledItemDelegate):
    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        option.decorationAlignment = Qt.AlignmentFlag.AlignCenter
        option.decorationPosition = QStyleOptionViewItem.Position.Top


class CrsTable(QTreeWidget):
    toggle_selected = pyqtSignal()

    def __init__(self, parent):
        super().__init__(parent)
        self.collator = QCollator()
        self.collator.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setColumnCount(3)
        self.info_icon = QgsApplication.getThemeIcon("/mActionIdentify.svg")
        self.setIconSize(QSize(16, 16))
        self.setItemDelegateForColumn(INFO_COLUMN, CrsInfoDelegate(self))
        self.setHeaderLabels([_t("Имя СК"), _t("EPSG"), ""])
        self.headerItem().setToolTip(INFO_COLUMN, _t("Описание системы координат"))
        self.setRootIsDecorated(False)
        self.setAlternatingRowColors(True)
        self.setUniformRowHeights(True)
        header = self.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.resizeSection(0, 500)
        header.resizeSection(1, 110)
        header.setSectionResizeMode(INFO_COLUMN, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(INFO_COLUMN, 36)
        header.setSortIndicator(0, Qt.SortOrder.AscendingOrder)
        self.setSortingEnabled(True)

    def keyPressEvent(self, event):
        if (
            event.key() == Qt.Key.Key_Space
            and event.modifiers() == Qt.KeyboardModifier.NoModifier
        ):
            if not event.isAutoRepeat():
                self.toggle_selected.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class CrsInfoDialog(QDialog):
    def __init__(self, item, parent):
        super().__init__(parent)
        self.setWindowTitle(_t("Описание системы координат"))
        self.resize(700, 420)
        self.browser = QTextBrowser(self)
        self.browser.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        midpoint = (len(item.optional_fields) + 1) // 2

        def render(fields):
            paragraphs = []
            for label, value in fields:
                text = "<br>".join(escape(line) for line in value.splitlines())
                paragraphs.append(f"<p><b>{escape(label)}:</b> {text}</p>")
            return "".join(paragraphs)

        left, right = item.optional_fields[:midpoint], item.optional_fields[midpoint:]
        self.browser.setHtml(
            f"<h3>{escape(item.text(0))}</h3><hr>"
            '<table width="100%" cellspacing="10"><tr>'
            f'<td width="50%" valign="top">{render(left)}</td>'
            f'<td width="50%" valign="top">{render(right)}</td></tr></table>'
        )
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(self.browser)
        layout.addWidget(buttons)


class ImportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_t("Импорт систем координат из CSV"))
        self.resize(720, 520)
        self._source = None
        self._eligible = []
        self._job = None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.advance_job)

        self.drop_zone = CsvDropZone(self)
        self.drop_zone.browse_button.clicked.connect(self.browse)
        self.drop_zone.file_dropped.connect(self.load_file)
        self.help_button = QPushButton(_t("Справка"), self)
        self.help_button.clicked.connect(self.show_help)

        self.progress = QProgressBar(self)
        self.progress.hide()
        self.table = CrsTable(self)
        self.table.toggle_selected.connect(self.toggle_selected_marks)
        self.table.itemChanged.connect(self.update_buttons)
        self.table.itemClicked.connect(self.show_entry_info)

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
        source_row = QHBoxLayout()
        source_row.addWidget(self.drop_zone, 1)
        source_row.addWidget(self.help_button, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(source_row)
        layout.addWidget(self.progress)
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

    def show_help(self):
        dialog = HelpDialog(self)
        try:
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_file(dialog.example_path)
        finally:
            dialog.deleteLater()

    def load_file(self, path):
        if self._job is not None:
            return
        self._source = None
        self._eligible.clear()
        self.table.clear()
        self.status.clear()
        source = Path(path).absolute()
        self.start_job(
            self.load_steps(source), "read", self.finish_load, self.show_load_error
        )

    def load_steps(self, source):
        entries = yield from read_steps(source)
        items = []
        eligible = []
        yield "validate", 0, len(entries)
        for index, entry in enumerate(entries, 1):
            error = entry.validation_error()
            item = CrsItem(entry.name or _t("Без имени"), entry)
            item.setIcon(INFO_COLUMN, self.table.info_icon)
            item.setCheckState(0, Qt.CheckState.Unchecked)
            if error:
                tooltip = _t("Строка {line}: {reason}").format(
                    line=entry.line, reason=error
                )
                for column in (0, 1):
                    item.setToolTip(column, tooltip)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
            else:
                eligible.append((item, entry))
            items.append(item)
            yield "validate", index, len(entries)
        return source, items, eligible

    def show_load_error(self, error):
        if isinstance(error, CsvStructureError):
            message = _t("Некорректная структура CSV: {reason}").format(reason=error)
        elif isinstance(error, UnicodeError):
            message = _t("Не удалось прочитать CSV: ожидается кодировка UTF-8.")
        else:
            message = _t("Не удалось загрузить CSV: {reason}").format(reason=error)
        self.show_message(_t("CSV не загружен"), message)

    def finish_load(self, result):
        source, items, self._eligible = result
        self._source = source
        self.table.addTopLevelItems(items)
        self.status.setText(
            _t("{file} — записей: {total}, недоступно для выбора: {invalid}").format(
                file=source.name,
                total=len(items),
                invalid=len(items) - len(self._eligible),
            )
        )
        self.update_buttons()

    def show_entry_info(self, item, column):
        if column != INFO_COLUMN:
            return
        if not item.optional_fields:
            QToolTip.showText(QCursor.pos(), item.toolTip(column), self.table)
            return
        dialog = CrsInfoDialog(item, self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def toggle_selected_marks(self):
        items = [
            item
            for item in self.table.selectedItems()
            if item.flags() & Qt.ItemFlag.ItemIsUserCheckable
        ]
        if not items:
            return
        state = (
            Qt.CheckState.Unchecked
            if all(item.checkState(0) == Qt.CheckState.Checked for item in items)
            else Qt.CheckState.Checked
        )
        self.set_marks(state, items)

    def set_marks(self, state, items=None):
        if items is None:
            items = (item for item, _ in self._eligible)
        self.table.blockSignals(True)
        try:
            for item in items:
                item.setCheckState(0, state)
        finally:
            self.table.blockSignals(False)
        self.update_buttons()

    def update_buttons(self):
        marked = sum(
            item.checkState(0) == Qt.CheckState.Checked for item, _ in self._eligible
        )
        idle = self._job is None
        self.mark_button.setEnabled(idle and marked < len(self._eligible))
        self.clear_button.setEnabled(idle and marked > 0)
        self.import_button.setEnabled(idle and marked > 0)

    def run_import(self):
        if self._job is not None:
            return
        selected = [
            entry
            for item, entry in self._eligible
            if item.checkState(0) == Qt.CheckState.Checked
        ]
        if not selected:
            return

        self.start_job(
            import_steps(selected),
            "prepare",
            self.finish_import,
            self.show_import_error,
        )

    def show_import_error(self, error):
        self.show_message(
            _t("Импорт прерван"),
            _t(
                "Не удалось завершить импорт: {reason}. Уже добавленные системы сохранены."
            ).format(reason=error),
        )

    def finish_import(self, result):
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

    def start_job(self, steps, phase, on_done, on_error):
        self._job = (steps, on_done, on_error)
        self._idle_status = self.status.text()
        self.drop_zone.setEnabled(False)
        self.help_button.setEnabled(False)
        self.table.setEnabled(False)
        self.update_buttons()
        self.update_progress(phase, 0, 0)
        self.progress.show()
        self._timer.start(1)

    def advance_job(self):
        steps, on_done, on_error = self._job
        clock = QElapsedTimer()
        clock.start()
        current = None
        try:
            while clock.elapsed() < 16:
                current = next(steps)
                _, count, total = current
                if total and count in (0, total):
                    break  # Allow Qt to paint the phase boundary.
        except StopIteration as finished:
            self.end_job()
            on_done(finished.value)
            return
        except Exception as error:
            self.end_job()
            on_error(error)
            return
        if current is not None:
            self.update_progress(*current)
        self._timer.start(1)

    def update_progress(self, phase, count, total):
        if phase == "read":
            label = _t("Чтение CSV…")
        elif phase == "validate":
            label = _t("Проверка систем: {count} из {total}")
        elif phase == "prepare":
            label = (
                _t("Проверка совпадений: {count} из {total}")
                if total
                else _t("Проверка совпадений…")
            )
        else:
            label = _t("Импорт: обработано {count} из {total}")
        if self.progress.maximum() != total:
            self.progress.setRange(0, total)
        self.progress.setFormat(label.format(count=count, total=total))
        # Native styles may hide the format text in indeterminate mode.
        if total:
            self.progress.setValue(count)
            self.status.setText(self._idle_status)
        else:
            self.status.setText(label)

    def end_job(self):
        self._job = None
        self.progress.hide()
        self.drop_zone.setEnabled(True)
        self.help_button.setEnabled(True)
        self.table.setEnabled(True)
        self.status.setText(self._idle_status)
        self.update_buttons()

    def done(self, result):
        if self._job is None:
            super().done(result)

    def closeEvent(self, event):
        if self._job is None:
            super().closeEvent(event)
        else:
            event.ignore()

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
