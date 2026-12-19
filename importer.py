import csv
from collections import Counter
from contextlib import nullcontext
from dataclasses import dataclass
from enum import Enum

from osgeo import osr
from qgis.core import Qgis, QgsApplication, QgsCoordinateReferenceSystem

from .localization import _t


class CsvStructureError(ValueError):
    pass


@dataclass(frozen=True)
class Entry:
    line: int
    name: str
    epsg: str
    wkt: str
    optional_fields: tuple[tuple[str, str], ...] = ()

    def crs(self):
        return QgsCoordinateReferenceSystem.fromWkt(self.wkt)

    def validation_error(self):
        if not self.name:
            return _t("Не указано имя системы координат.")
        if not self.wkt:
            return _t("Не указано определение WKT.")
        if not is_crs(self.crs()):
            return _t("QGIS не распознал в WKT систему координат.")
        return ""


def is_crs(crs):
    if not crs.isValid():
        return False
    if hasattr(crs, "type") and crs.type() == Qgis.CrsType.Unknown:
        return False
    # QGIS can accept coordinate operations in fromWkt(); GDAL requires a CRS.
    return compare_definition(to_wkt(crs), ())[0] is not None


def to_wkt(crs, multiline=False):
    if hasattr(Qgis, "CrsWktVariant"):
        variant = Qgis.CrsWktVariant.Wkt2_2019
    else:
        variant = QgsCoordinateReferenceSystem.WktVariant.WKT2_2019
    return crs.toWkt(variant, multiline)


def read_entries(path):
    return finish_steps(read_steps(path))


def read_steps(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header_line = stream.readline()
        if not header_line.strip():
            raise CsvStructureError(_t("Нет строки заголовков CSV."))

        # Detect the separator from the header, never from the WKT payload.
        delimiter = max((";", ",", "\t"), key=header_line.count)
        stream.seek(0)
        reader = csv.reader(stream, delimiter=delimiter, strict=True)
        entries = []
        try:
            labels = [field.strip() for field in next(reader)]
            header = [label.casefold() for label in labels]
            if "" in header or len(set(header)) != len(header):
                raise CsvStructureError(
                    _t("В заголовке есть пустые или повторяющиеся имена столбцов.")
                )
            columns = {name: index for index, name in enumerate(header)}
            missing = [
                col for col in ("Epsg", "OgcWkt") if col.casefold() not in columns
            ]
            if "fullname" not in columns and "shortname" not in columns:
                missing.append("FullName / ShortName")
            if missing:
                raise CsvStructureError(
                    _t("Не найдены обязательные столбцы: {columns}.").format(
                        columns=", ".join(missing)
                    )
                )

            reserved = {"id", "fullname", "shortname", "epsg", "ogcwkt"}
            optional_columns = [
                (index, labels[index])
                for index, key in enumerate(header)
                if key not in reserved
            ]
            while True:
                line = reader.line_num + 1
                row = next(reader, None)
                if row is None:
                    break
                if not row or (len(row) == 1 and not row[0].strip()):
                    continue
                if len(row) != len(header):
                    raise CsvStructureError(
                        _t(
                            "Строка {line}: ожидалось полей — {expected}, найдено — {actual}."
                        ).format(line=line, expected=len(header), actual=len(row))
                    )
                full_name = (
                    row[columns["fullname"]].strip() if "fullname" in columns else ""
                )
                short_name = (
                    row[columns["shortname"]].strip() if "shortname" in columns else ""
                )
                entries.append(
                    Entry(
                        line,
                        full_name or short_name,
                        row[columns["epsg"]].strip(),
                        row[columns["ogcwkt"]].strip(),
                        tuple(
                            (label, value)
                            for index, label in optional_columns
                            if (value := row[index].strip())
                        ),
                    )
                )
                yield "read", 0, 0
        except csv.Error as error:
            raise CsvStructureError(
                _t(
                    "Строка {line}: не удалось прочитать поля CSV. Проверьте кавычки и разделители."
                ).format(line=reader.line_num or 1)
            ) from error

    if not entries:
        raise CsvStructureError(_t("В CSV нет записей после заголовка."))
    return entries


class Reason(Enum):
    DUPLICATE = "duplicate"
    NAME_CONFLICT = "name_conflict"
    SAVE_FAILED = "save_failed"
    INVALID = "invalid"

    def label(self):
        return {
            Reason.DUPLICATE: _t("Определение уже есть в QGIS"),
            Reason.NAME_CONFLICT: _t("Имя занято другим определением"),
            Reason.SAVE_FAILED: _t("QGIS не сохранил определение"),
            Reason.INVALID: _t("Отсутствует имя или некорректен WKT"),
        }[self]


@dataclass(frozen=True)
class Skipped:
    entry: Entry
    reason: Reason


@dataclass
class ImportResult:
    added: int
    skipped: list[Skipped]

    def summary(self):
        lines = [
            _t("Добавлено: {count}").format(count=self.added),
            _t("Не импортировано: {count}").format(count=len(self.skipped)),
        ]
        counts = Counter(item.reason for item in self.skipped)
        lines.extend(
            f"{reason.label()}: {counts[reason]}" for reason in Reason if counts[reason]
        )
        return "\n".join(lines)

    def write_report(self, path, source):
        with path.open("w", encoding="utf-8", newline="") as stream:
            stream.write(_t("Исходный файл: {path}").format(path=source) + "\n")
            stream.write(self.summary() + "\n\n")
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow([_t("Строка"), _t("Имя СК"), _t("EPSG"), _t("Причина")])
            writer.writerows(
                (item.entry.line, item.entry.name, item.entry.epsg, item.reason.label())
                for item in self.skipped
            )


def compare_definition(definition, saved_spatial_refs):
    if not definition:
        return None, False
    # Older GDAL has no scoped exception mode. Leave its settings untouched.
    manager = getattr(osr, "ExceptionMgr", None)
    with manager(useExceptions=False) if manager else nullcontext():
        spatial_ref = osr.SpatialReference()
        try:
            if spatial_ref.ImportFromWkt(definition) != 0:
                return None, False
        except RuntimeError:
            return None, False
        duplicate = any(
            spatial_ref.IsSame(ref, ["CRITERION=EQUIVALENT"])
            for ref in saved_spatial_refs
        )
    return spatial_ref, duplicate


def import_entries(entries, registry=None):
    return finish_steps(import_steps(tuple(entries), registry))


def finish_steps(steps):
    while True:
        try:
            next(steps)
        except StopIteration as finished:
            return finished.value


def import_steps(entries, registry=None):
    """Yield phase and completed/total counts, then return the import result."""
    if registry is None:
        registry = QgsApplication.coordinateReferenceSystemRegistry()

    total = len(entries)
    yield "prepare", 0, total
    names = set()
    definitions = set()
    for item in registry.userCrsList():
        names.add(item.name.strip().casefold())
        if is_crs(item.crs):
            definitions.add(to_wkt(item.crs))

    # Resolve against the current QGIS database before writing. Each write
    # invalidates QGIS's CRS cache and would make the next lookup scan it again.
    prepared = []
    for index, entry in enumerate(entries, 1):
        prepared.append((entry, entry.crs()))
        yield "prepare", index, total

    saved_spatial_refs = []
    result = ImportResult(0, [])
    yield "import", 0, total
    for index, (entry, crs) in enumerate(prepared, 1):
        name = entry.name.casefold()
        definition = to_wkt(crs) if is_crs(crs) else ""
        reason = None
        if not name or not definition:
            reason = Reason.INVALID
        elif crs.authid() or definition in definitions:
            reason = Reason.DUPLICATE
        else:
            spatial_ref, duplicate = compare_definition(definition, saved_spatial_refs)
            if spatial_ref is None:
                reason = Reason.INVALID
            elif duplicate:
                reason = Reason.DUPLICATE
            elif name in names:
                reason = Reason.NAME_CONFLICT
            elif (
                registry.addUserCrs(crs, entry.name, Qgis.CrsDefinitionFormat.Wkt) <= 0
            ):
                reason = Reason.SAVE_FAILED
            else:
                result.added += 1
                names.add(name)
                definitions.add(definition)
                saved_spatial_refs.append(spatial_ref)
        if reason is not None:
            result.skipped.append(Skipped(entry, reason))
        yield "import", index, total

    return result
