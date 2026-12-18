<?xml version='1.0' encoding='utf-8'?>
<TS version="2.1" language="en" sourcelanguage="ru">
  <context>
    <name>CrsImport</name>
    <message>
      <source>CSV должен содержать заголовки: Epsg, OgcWkt и FullName или ShortName.

Если есть FullName и ShortName, используется FullName, а при пустом FullName — ShortName.
Epsg может быть пустым, но заголовок Epsg обязателен. WKT хранится в OgcWkt.

Кодировка: UTF-8. Разделители: точка с запятой, запятая или табуляция.
Откройте или перетащите CSV, отметьте нужные строки и нажмите «Импорт». Если не все системы добавлены, диалог предложит сохранить report.txt.</source>
      <translation>The CSV must contain these headers: Epsg, OgcWkt, and FullName or ShortName.

If both name columns are present, FullName is used unless it is empty, in which case ShortName is used.
Epsg values may be empty, but the Epsg header is required. Store WKT in OgcWkt.

Encoding: UTF-8. Delimiters: semicolon, comma or tab.
Open or drop a CSV, check the rows you want and click Import. If some systems could not be added, the dialog offers to save report.txt.</translation>
    </message>
    <message>
      <source>CSV не загружен</source>
      <translation>CSV not loaded</translation>
    </message>
    <message>
      <source>EPSG</source>
      <translation>EPSG</translation>
    </message>
    <message>
      <source>QGIS не распознал в WKT систему координат.</source>
      <translation>QGIS did not recognize a CRS in the WKT.</translation>
    </message>
    <message>
      <source>QGIS не сохранил определение</source>
      <translation>QGIS did not save the definition</translation>
    </message>
    <message>
      <source>{file} — записей: {total}, недоступно для выбора: {invalid}</source>
      <translation>{file} — entries: {total}, unavailable: {invalid}</translation>
    </message>
    <message>
      <source>Без имени</source>
      <translation>Unnamed</translation>
    </message>
    <message>
      <source>В CSV нет записей после заголовка.</source>
      <translation>No CSV records after the header.</translation>
    </message>
    <message>
      <source>В заголовке есть пустые или повторяющиеся имена столбцов.</source>
      <translation>The header contains empty or duplicate column names.</translation>
    </message>
    <message>
      <source>Выберите CSV-файл</source>
      <translation>Select a CSV file</translation>
    </message>
    <message>
      <source>Выбрать файл через Проводник…</source>
      <translation>Browse for a file…</translation>
    </message>
    <message>
      <source>Добавлено: {count}</source>
      <translation>Added: {count}</translation>
    </message>
    <message>
      <source>Закрыть</source>
      <translation>Close</translation>
    </message>
    <message>
      <source>Импорт</source>
      <translation>Import</translation>
    </message>
    <message>
      <source>Импорт завершён</source>
      <translation>Import complete</translation>
    </message>
    <message>
      <source>Импорт прерван</source>
      <translation>Import interrupted</translation>
    </message>
    <message>
      <source>Импорт систем координат</source>
      <translation>Import Coordinate Reference Systems</translation>
    </message>
    <message>
      <source>Импорт систем координат из CSV</source>
      <translation>Import Coordinate Reference Systems from CSV</translation>
    </message>
    <message>
      <source>Импорт систем координат из CSV…</source>
      <translation>Import Coordinate Reference Systems from CSV…</translation>
    </message>
    <message>
      <source>Импорт: обработано {count} из {total}</source>
      <translation>Import: {count} of {total} processed</translation>
    </message>
    <message>
      <source>Имя СК</source>
      <translation>CRS name</translation>
    </message>
    <message>
      <source>Имя занято другим определением</source>
      <translation>Name already used by a different definition</translation>
    </message>
    <message>
      <source>Исходный файл: {path}</source>
      <translation>Source file: {path}</translation>
    </message>
    <message>
      <source>Не импортировано: {count}</source>
      <translation>Not imported: {count}</translation>
    </message>
    <message>
      <source>Не найдены обязательные столбцы: {columns}.</source>
      <translation>Required columns missing: {columns}.</translation>
    </message>
    <message>
      <source>Не удалось завершить импорт: {reason}. Уже добавленные системы сохранены.</source>
      <translation>Could not complete the import: {reason}. Systems already added were kept.</translation>
    </message>
    <message>
      <source>Не удалось загрузить CSV: {reason}</source>
      <translation>Could not load CSV: {reason}</translation>
    </message>
    <message>
      <source>Не удалось записать файл: {reason}</source>
      <translation>Could not write the file: {reason}</translation>
    </message>
    <message>
      <source>Не удалось прочитать CSV: ожидается кодировка UTF-8.</source>
      <translation>Could not read CSV: UTF-8 encoding is required.</translation>
    </message>
    <message>
      <source>Не указано имя системы координат.</source>
      <translation>No coordinate reference system name was specified.</translation>
    </message>
    <message>
      <source>Не указано определение WKT.</source>
      <translation>No WKT definition was specified.</translation>
    </message>
    <message>
      <source>Некорректная структура CSV: {reason}</source>
      <translation>Invalid CSV structure: {reason}</translation>
    </message>
    <message>
      <source>Нельзя записать отчёт поверх исходного CSV.</source>
      <translation>The report cannot overwrite the source CSV.</translation>
    </message>
    <message>
      <source>Нет строки заголовков CSV.</source>
      <translation>No CSV header row.</translation>
    </message>
    <message>
      <source>Определение уже есть в QGIS</source>
      <translation>Definition already exists in QGIS</translation>
    </message>
    <message>
      <source>Открыть Example.csv</source>
      <translation>Open Example.csv</translation>
    </message>
    <message>
      <source>Отметить все</source>
      <translation>Check all</translation>
    </message>
    <message>
      <source>Отсутствует имя или некорректен WKT</source>
      <translation>Missing name or invalid WKT</translation>
    </message>
    <message>
      <source>Отчёт не сохранён</source>
      <translation>Report not saved</translation>
    </message>
    <message>
      <source>Отчёт сохранён: {path}</source>
      <translation>Report saved: {path}</translation>
    </message>
    <message>
      <source>Перетащите CSV-файл сюда</source>
      <translation>Drop a CSV file here</translation>
    </message>
    <message>
      <source>Причина</source>
      <translation>Reason</translation>
    </message>
    <message>
      <source>Проверка систем: {count} из {total}</source>
      <translation>Validating systems: {count} of {total}</translation>
    </message>
    <message>
      <source>Проверка совпадений: {count} из {total}</source>
      <translation>Checking for matches: {count} of {total}</translation>
    </message>
    <message>
      <source>Проверка совпадений…</source>
      <translation>Checking for matches…</translation>
    </message>
    <message>
      <source>Снять отметки</source>
      <translation>Uncheck all</translation>
    </message>
    <message>
      <source>Сохранить отчёт</source>
      <translation>Save report</translation>
    </message>
    <message>
      <source>Сохранить отчёт…</source>
      <translation>Save report…</translation>
    </message>
    <message>
      <source>Сохранить список неимпортированных систем в report.txt?</source>
      <translation>Save the list of systems not imported to report.txt?</translation>
    </message>
    <message>
      <source>Справка</source>
      <translation>Help</translation>
    </message>
    <message>
      <source>Строка</source>
      <translation>Line</translation>
    </message>
    <message>
      <source>Строка {line}: {reason}</source>
      <translation>Line {line}: {reason}</translation>
    </message>
    <message>
      <source>Строка {line}: не удалось прочитать поля CSV. Проверьте кавычки и разделители.</source>
      <translation>Line {line}: could not read the CSV fields. Check quotes and delimiters.</translation>
    </message>
    <message>
      <source>Строка {line}: ожидалось полей — {expected}, найдено — {actual}.</source>
      <translation>Line {line}: expected {expected} fields, found {actual}.</translation>
    </message>
    <message>
      <source>Текстовые файлы (*.txt)</source>
      <translation>Text files (*.txt)</translation>
    </message>
    <message>
      <source>Файлы CSV (*.csv)</source>
      <translation>CSV files (*.csv)</translation>
    </message>
    <message>
      <source>Чтение CSV…</source>
      <translation>Reading CSV…</translation>
    </message>
  </context>
</TS>