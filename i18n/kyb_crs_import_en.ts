<?xml version='1.0' encoding='utf-8'?>
<TS version="2.1" language="en" sourcelanguage="ru">
  <context>
    <name>CrsImport</name>
    <message>
      <source>Руководство: {path} {url}</source>
      <translation><![CDATA[<h1>Import coordinate reference systems from CSV</h1>
<p>The plugin adds custom coordinate reference systems (CRS) to your active QGIS profile. It does not change the CRS of your project or layers.</p>
<h2>Example.csv</h2>
<p>File path: <code>{path}</code></p>
<p><b>Load Example.csv into the plugin</b> closes this guide and loads the example into the preview table without importing any definitions. <a href="{url}">Open Example.csv in the default application</a> opens the same file outside QGIS without changing the table.</p>
<h2>Prepare a CSV file</h2>
<ul>
<li>The first row must contain <code>Epsg</code>, <code>OgcWkt</code>, and at least one of <code>FullName</code> or <code>ShortName</code>. If both name columns are present, a nonempty <code>FullName</code> takes priority. Click the information icon in a row to see any nonempty extra fields. The optional <code>Id</code> column is ignored.</li>
<li><code>OgcWkt</code> contains the WKT definition used for import. The <code>Epsg</code> column is required, but individual values may be empty; the displayed EPSG code does not determine the CRS to import.</li>
<li>Use UTF-8, with or without a BOM. Allowed delimiters are semicolon, comma, and tab. Wrap fields containing delimiters, line breaks, or quotes in double quotes, and double any embedded quotes. A WKT definition can span multiple lines inside a quoted field.</li>
</ul>
<h2>Load, sort and check rows</h2>
<ol>
<li>Browse for a CSV file or drop it in the drop area. The progress bar shows reading and validation. Loading a file does not write to the QGIS database. Structural errors prevent the entire file from loading; rows with an empty name or invalid WKT remain visible but cannot be checked. Hover over such a row to see why.</li>
<li>Click a column header to sort by name or by numeric EPSG code. Click again to reverse the order. Drag a header boundary to resize its column. Sorting retains your check marks.</li>
<li>Click a checkbox to mark a row for import. To work with several rows, use <b>Ctrl+click</b> to add or remove individual rows from the selection, or <b>Shift+click</b> to select a range in the displayed order. Selecting rows alone does not change their check marks.</li>
<li>With focus in the table, press <b>Space</b> to check all eligible selected rows. If all eligible selected rows are already checked, Space unchecks them. <b>Check all</b> and <b>Uncheck all</b> apply to the entire table, not just the selection.</li>
</ol>
<h2>Import and save a report</h2>
<p>Click <b>Import</b> to process the checked rows only. The progress bar shows the duplicate check and import. Equivalent definitions already in QGIS, duplicates within the batch, and name conflicts with a different user-defined CRS are skipped without overwriting existing entries.</p>
<p>When the import finishes, the dialog shows how many definitions were added or skipped. If any checked rows were not imported, you can save <code>report.txt</code> with their CSV line numbers, names, EPSG codes and reasons. Imported systems are available in the active profile's custom CRS list.</p>]]></translation>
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
      <source>Загрузить Example.csv в плагин</source>
      <translation>Load Example.csv into the plugin</translation>
    </message>
    <message>
      <source>Не удалось открыть Example.csv в приложении по умолчанию. Проверьте, что файл на месте и для CSV выбрано приложение.</source>
      <translation>Could not open Example.csv in the default application. Check that the file exists and a default CSV application has been selected.</translation>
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
    <message>
      <source>Описание системы координат</source>
      <translation>Coordinate reference system description</translation>
    </message>
    <message>
      <source>Показать описание</source>
      <translation>Show description</translation>
    </message>
    <message>
      <source>Информация отсутствует</source>
      <translation>No information available</translation>
    </message>
  </context>
</TS>