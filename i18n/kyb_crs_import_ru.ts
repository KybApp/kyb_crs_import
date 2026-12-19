<?xml version='1.0' encoding='utf-8'?>
<TS version="2.1" language="ru" sourcelanguage="ru">
  <context>
    <name>CrsImport</name>
    <message>
      <source>Руководство: {path} {url}</source>
      <translation><![CDATA[<h1>Импорт систем координат из CSV</h1>
<p>Плагин добавляет пользовательские системы координат (СК) в текущий профиль QGIS. Системы координат проекта и слоёв не меняются.</p>
<h2>Пример Example.csv</h2>
<p>Путь к файлу: <code>{path}</code></p>
<p>Кнопка <b>«Загрузить Example.csv в плагин»</b> закрывает справку и загружает пример в таблицу без импорта. Ссылка <a href="{url}">«Открыть Example.csv в приложении по умолчанию»</a> открывает тот же файл вне QGIS, не меняя таблицу.</p>
<h2>Подготовка CSV</h2>
<ul>
<li>Первая строка должна содержать заголовки <code>Epsg</code>, <code>OgcWkt</code> и хотя бы один из <code>FullName</code> или <code>ShortName</code>. Если есть оба столбца имён, используется заполненный <code>FullName</code>, иначе — <code>ShortName</code>. Оажмите значок информации в строке, чтобы увидеть непустые дополнительные поля. еобязательный столбец <code>Id</code> игнорируется.</li>
<li>В <code>OgcWkt</code> указывается определение WKT, по которому выполняется импорт. Заголовок <code>Epsg</code> обязателен, но значения в этом столбце могут быть пустыми. Отображаемый код EPSG не определяет, какая СК будет импортирована.</li>
<li>Кодировка — UTF-8 с BOM или без него. Разделители — точка с запятой, запятая или табуляция. Поля с разделителями, переносами строк или кавычками заключаются в двойные кавычки; кавычки внутри поля удваиваются. В кавычках определение WKT может занимать несколько строк.</li>
</ul>
<h2>Загрузка, сортировка и отметки</h2>
<ol>
<li>Выберите CSV через Проводник или перетащите файл в выделенную область. Шкала показывает чтение и проверку. Загрузка ничего не записывает в базу QGIS. При ошибке структуры файл целиком не загружается. Строки без имени или с неверным WKT видны, но не отмечаются; причину можно узнать, наведя на строку указатель мыши.</li>
<li>Нажмите на заголовок столбца для сортировки по имени или числовому коду EPSG. Повторное нажатие меняет порядок. Чтобы изменить ширину столбца, перетащите границу в заголовке. При сортировке отметки сохраняются.</li>
<li>Флажок слева от имени отмечает строку для импорта. Чтобы работать сразу с несколькими строками, удерживайте <b>Ctrl</b> при нажатии на отдельные строки или <b>Shift</b> для выделения диапазона в текущем порядке таблицы. Само выделение не ставит отметки.</li>
<li>Когда фокус в таблице, нажмите <b>Пробел</b>, чтобы поставить отметки у всех выделенных строк, доступных для импорта. Если все они уже отмечены, <b>Пробел</b> снимает отметки. Кнопки <b>«Отметить все»</b> и <b>«Снять отметки»</b> действуют на весь список, независимо от выделения.</li>
</ol>
<h2>Импорт и отчёт</h2>
<p>Нажмите <b>«Импорт»</b>: будут обработаны только отмеченные строки. Шкала показывает проверку совпадений и ход импорта. Определения, которые уже есть в QGIS или повторяются в текущем импорте, пропускаются. Если имя занято другой пользовательской СК, существующая запись не перезаписывается.</p>
<p>По завершении диалог показывает количество добавленных и пропущенных систем. Если какие-то отмеченные строки не импортированы, можно сохранить <code>report.txt</code> с номерами строк CSV, именами, кодами EPSG и причинами. Добавленные системы доступны в списке пользовательских СК текущего профиля.</p>]]></translation>
    </message>
    <message>
      <source>CSV не загружен</source>
      <translation>CSV не загружен</translation>
    </message>
    <message>
      <source>EPSG</source>
      <translation>EPSG</translation>
    </message>
    <message>
      <source>QGIS не распознал в WKT систему координат.</source>
      <translation>QGIS не распознал в WKT систему координат.</translation>
    </message>
    <message>
      <source>QGIS не сохранил определение</source>
      <translation>QGIS не сохранил определение</translation>
    </message>
    <message>
      <source>{file} — записей: {total}, недоступно для выбора: {invalid}</source>
      <translation>{file} — записей: {total}, недоступно для выбора: {invalid}</translation>
    </message>
    <message>
      <source>Без имени</source>
      <translation>Без имени</translation>
    </message>
    <message>
      <source>В CSV нет записей после заголовка.</source>
      <translation>В CSV нет записей после заголовка.</translation>
    </message>
    <message>
      <source>В заголовке есть пустые или повторяющиеся имена столбцов.</source>
      <translation>В заголовке есть пустые или повторяющиеся имена столбцов.</translation>
    </message>
    <message>
      <source>Выберите CSV-файл</source>
      <translation>Выберите CSV-файл</translation>
    </message>
    <message>
      <source>Выбрать файл через Проводник…</source>
      <translation>Выбрать файл через Проводник…</translation>
    </message>
    <message>
      <source>Добавлено: {count}</source>
      <translation>Добавлено: {count}</translation>
    </message>
    <message>
      <source>Закрыть</source>
      <translation>Закрыть</translation>
    </message>
    <message>
      <source>Импорт</source>
      <translation>Импорт</translation>
    </message>
    <message>
      <source>Импорт завершён</source>
      <translation>Импорт завершён</translation>
    </message>
    <message>
      <source>Импорт прерван</source>
      <translation>Импорт прерван</translation>
    </message>
    <message>
      <source>Импорт систем координат</source>
      <translation>Импорт систем координат</translation>
    </message>
    <message>
      <source>Импорт систем координат из CSV</source>
      <translation>Импорт систем координат из CSV</translation>
    </message>
    <message>
      <source>Импорт систем координат из CSV…</source>
      <translation>Импорт систем координат из CSV…</translation>
    </message>
    <message>
      <source>Импорт: обработано {count} из {total}</source>
      <translation>Импорт: обработано {count} из {total}</translation>
    </message>
    <message>
      <source>Имя СК</source>
      <translation>Имя СК</translation>
    </message>
    <message>
      <source>Имя занято другим определением</source>
      <translation>Имя занято другим определением</translation>
    </message>
    <message>
      <source>Исходный файл: {path}</source>
      <translation>Исходный файл: {path}</translation>
    </message>
    <message>
      <source>Не импортировано: {count}</source>
      <translation>Не импортировано: {count}</translation>
    </message>
    <message>
      <source>Не найдены обязательные столбцы: {columns}.</source>
      <translation>Не найдены обязательные столбцы: {columns}.</translation>
    </message>
    <message>
      <source>Не удалось завершить импорт: {reason}. Уже добавленные системы сохранены.</source>
      <translation>Не удалось завершить импорт: {reason}. Уже добавленные системы сохранены.</translation>
    </message>
    <message>
      <source>Не удалось загрузить CSV: {reason}</source>
      <translation>Не удалось загрузить CSV: {reason}</translation>
    </message>
    <message>
      <source>Не удалось записать файл: {reason}</source>
      <translation>Не удалось записать файл: {reason}</translation>
    </message>
    <message>
      <source>Не удалось прочитать CSV: ожидается кодировка UTF-8.</source>
      <translation>Не удалось прочитать CSV: ожидается кодировка UTF-8.</translation>
    </message>
    <message>
      <source>Не указано имя системы координат.</source>
      <translation>Не указано имя системы координат.</translation>
    </message>
    <message>
      <source>Не указано определение WKT.</source>
      <translation>Не указано определение WKT.</translation>
    </message>
    <message>
      <source>Некорректная структура CSV: {reason}</source>
      <translation>Некорректная структура CSV: {reason}</translation>
    </message>
    <message>
      <source>Нельзя записать отчёт поверх исходного CSV.</source>
      <translation>Нельзя записать отчёт поверх исходного CSV.</translation>
    </message>
    <message>
      <source>Нет строки заголовков CSV.</source>
      <translation>Нет строки заголовков CSV.</translation>
    </message>
    <message>
      <source>Определение уже есть в QGIS</source>
      <translation>Определение уже есть в QGIS</translation>
    </message>
    <message>
      <source>Загрузить Example.csv в плагин</source>
      <translation>Загрузить Example.csv в плагин</translation>
    </message>
    <message>
      <source>Не удалось открыть Example.csv в приложении по умолчанию. Проверьте, что файл на месте и для CSV выбрано приложение.</source>
      <translation>Не удалось открыть Example.csv в приложении по умолчанию. Проверьте, что файл на месте и для CSV выбрано приложение.</translation>
    </message>
    <message>
      <source>Отметить все</source>
      <translation>Отметить все</translation>
    </message>
    <message>
      <source>Отсутствует имя или некорректен WKT</source>
      <translation>Отсутствует имя или некорректен WKT</translation>
    </message>
    <message>
      <source>Отчёт не сохранён</source>
      <translation>Отчёт не сохранён</translation>
    </message>
    <message>
      <source>Отчёт сохранён: {path}</source>
      <translation>Отчёт сохранён: {path}</translation>
    </message>
    <message>
      <source>Перетащите CSV-файл сюда</source>
      <translation>Перетащите CSV-файл сюда</translation>
    </message>
    <message>
      <source>Причина</source>
      <translation>Причина</translation>
    </message>
    <message>
      <source>Проверка систем: {count} из {total}</source>
      <translation>Проверка систем: {count} из {total}</translation>
    </message>
    <message>
      <source>Проверка совпадений: {count} из {total}</source>
      <translation>Проверка совпадений: {count} из {total}</translation>
    </message>
    <message>
      <source>Проверка совпадений…</source>
      <translation>Проверка совпадений…</translation>
    </message>
    <message>
      <source>Снять отметки</source>
      <translation>Снять отметки</translation>
    </message>
    <message>
      <source>Сохранить отчёт</source>
      <translation>Сохранить отчёт</translation>
    </message>
    <message>
      <source>Сохранить отчёт…</source>
      <translation>Сохранить отчёт…</translation>
    </message>
    <message>
      <source>Сохранить список неимпортированных систем в report.txt?</source>
      <translation>Сохранить список неимпортированных систем в report.txt?</translation>
    </message>
    <message>
      <source>Справка</source>
      <translation>Справка</translation>
    </message>
    <message>
      <source>Строка</source>
      <translation>Строка</translation>
    </message>
    <message>
      <source>Строка {line}: {reason}</source>
      <translation>Строка {line}: {reason}</translation>
    </message>
    <message>
      <source>Строка {line}: не удалось прочитать поля CSV. Проверьте кавычки и разделители.</source>
      <translation>Строка {line}: не удалось прочитать поля CSV. Проверьте кавычки и разделители.</translation>
    </message>
    <message>
      <source>Строка {line}: ожидалось полей — {expected}, найдено — {actual}.</source>
      <translation>Строка {line}: ожидалось полей — {expected}, найдено — {actual}.</translation>
    </message>
    <message>
      <source>Текстовые файлы (*.txt)</source>
      <translation>Текстовые файлы (*.txt)</translation>
    </message>
    <message>
      <source>Файлы CSV (*.csv)</source>
      <translation>Файлы CSV (*.csv)</translation>
    </message>
    <message>
      <source>Чтение CSV…</source>
      <translation>Чтение CSV…</translation>
    </message>
    <message>
      <source>Описание системы координат</source>
      <translation>Описание системы координат</translation>
    </message>
    <message>
      <source>Показать описание</source>
      <translation>Показать описание</translation>
    </message>
    <message>
      <source>Информация отсутствует</source>
      <translation>Информация отсутствует</translation>
    </message>
  </context>
</TS>