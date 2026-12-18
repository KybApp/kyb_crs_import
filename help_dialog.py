from html import escape
from pathlib import Path

from qgis.PyQt.QtCore import QDir, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
)

from .localization import help_text


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(help_text("Справка"))
        self.resize(760, 600)
        self.example_path = Path(__file__).resolve().parent / "data" / "Example.csv"
        self.example_url = QUrl.fromLocalFile(str(self.example_path))

        self.browser = QTextBrowser(self)
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self.open_example_externally)
        self.browser.setHtml(
            help_text("Руководство: {path} {url}").format(
                path=escape(QDir.toNativeSeparators(str(self.example_path))),
                url=escape(
                    self.example_url.toString(
                        QUrl.ComponentFormattingOption.FullyEncoded
                    )
                ),
            )
        )

        self.load_button = QPushButton(
            help_text("Загрузить Example.csv в плагин"), self
        )
        self.load_button.clicked.connect(self.accept)
        close = QPushButton(help_text("Закрыть"), self)
        close.clicked.connect(self.reject)
        close.setDefault(True)
        buttons = QHBoxLayout()
        buttons.addWidget(self.load_button)
        buttons.addStretch()
        buttons.addWidget(close)
        layout = QVBoxLayout(self)
        layout.addWidget(self.browser)
        layout.addLayout(buttons)

    def open_example_externally(self, url):
        if url != self.example_url:
            return
        if not self.example_path.is_file() or not QDesktopServices.openUrl(url):
            QMessageBox.warning(
                self,
                help_text("Справка"),
                help_text(
                    "Не удалось открыть Example.csv в приложении по умолчанию. Проверьте, что файл на месте и для CSV выбрано приложение."
                ),
            )
