from functools import lru_cache
from pathlib import Path

from qgis.core import QgsSettings
from qgis.PyQt.QtCore import QLocale, QXmlStreamReader

CATALOGS = Path(__file__).resolve().parent / "i18n"
LANGUAGES = frozenset("en ru de fr es it zh kk pt_BR ja ko pl tr nl ro hu".split())


def language():
    settings = QgsSettings()
    locale = (
        settings.value("locale/userLocale", "", type=str) or QLocale.system().name()
    )
    code = locale.replace("-", "_").split("_")[0].lower()
    if code == "pt":
        return "pt_BR"
    return code if code in LANGUAGES else "en"


@lru_cache(maxsize=len(LANGUAGES))
def catalog(code):
    if code not in LANGUAGES:
        return {}
    try:
        reader = QXmlStreamReader(
            (CATALOGS / f"kyb_crs_import_{code}.ts").read_text(encoding="utf-8")
        )
    except (OSError, UnicodeError):
        return {}
    if not reader.readNextStartElement() or reader.name() != "TS":
        return {}
    translations = {}
    while reader.readNextStartElement():
        if reader.name() != "context":
            reader.skipCurrentElement()
            continue
        context = ""
        messages = {}
        while reader.readNextStartElement():
            if reader.name() == "name":
                context = reader.readElementText()
            elif reader.name() == "message":
                source, target = read_message(reader)
                if source and target:
                    messages[source] = target
            else:
                reader.skipCurrentElement()
        if context == "CrsImport":
            translations.update(messages)
    return {} if reader.hasError() else translations


def read_message(reader):
    source = target = ""
    while reader.readNextStartElement():
        if reader.name() == "source":
            source = reader.readElementText()
        elif reader.name() == "translation" and reader.attributes().value(
            "type"
        ) not in {"unfinished", "vanished", "obsolete"}:
            target = reader.readElementText()
        else:
            reader.skipCurrentElement()
    return source, target


def _t(text):
    return catalog(language()).get(text) or catalog("en").get(text, text)


def help_text(text):
    return catalog("ru" if language() == "ru" else "en").get(text, text)
