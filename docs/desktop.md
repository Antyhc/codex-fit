# Codex Fit Desktop

[English](#english) · [На главную](../README.ru.md) · [Исходный код](../tools/desktop.py) · [Apache 2.0](../LICENSE)

Откройте Desktop, чтобы сопоставить результаты нескольких запусков Doctor или заметить новый сбой в выбранном файле. Для разовой проверки достаточно [офлайн-страницы](../Codex-Fit.html).

Нужны Python 3.10+ с Tk и Node.js 20+ в PATH. [Скачайте ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) и распакуйте всю папку. В Windows дважды щёлкните `tools/Codex-Fit.cmd`. Можно также выполнить команду из корня распакованного проекта.

```powershell
py -3 -I -B tools/desktop.py --lang ru
```

1. Нажмите **Пример**. Ожидается 1 290 токенов, 3 вызова и 2 повтора проверки статуса. Синтетический пример не попадает в историю и не вызывает модель.
2. Выберите **Открыть JSONL**. Подходит локальный файл стандартного вывода одного запуска `codex exec --json` в UTF-8 до 16 МиБ. История чатов и внутренние журналы не поддерживаются. Новый запуск Codex может расходовать лимит. Для Desktop достаточно готового файла.
3. Посмотрите один совет и числа в первой строке. Статус «Завершён» означает, что запуск закончился. Проверьте ответ по эталону. Нажмите другую строку, чтобы увидеть совет для неё. Прочерк означает отсутствие замера. Из кеша — часть общего числа токенов. Повторы и выводы свыше 16 КиБ требуют проверки. Эти числа не определяют стоимость или остаток подписки.

**Следить за файлом** доступно после открытия экспорта. Раз в пять секунд Desktop проверяет признаки изменения одного выбранного файла. При изменении запускает локальный Doctor. Новый статус сбоя или рост числа неуспешных команд дают сообщение в окне и системный сигнал, если звук разрешён. Между проверками можно пропустить изменение. Удаление файла, обрыв JSON или ошибка чтения останавливают наблюдение. После завершения записи откройте файл заново. Нажмите **Остановить**, чтобы прекратить проверки вручную.

**История в памяти** хранит до 100 последних завершённых и неуспешных снимков. Несколько снимков могут относиться к одному запуску. **Сохранить копию** записывает только числа и пропуски в новый файл JSON. Имена, команды, пути и сообщения туда не попадают. **Открыть историю** заменяет список в окне и отключает наблюдение. Сохраните нужные результаты заранее. **Очистить** удаляет данные из окна и останавливает наблюдение. Копии на диске остаются.

Desktop не сканирует папки, не устанавливает навыки, не отправляет запросов в сеть и не меняет профиль. Закрытие окна завершает работу. Для проверки интерфейса без реальных данных добавьте `--smoke` к команде. Нужен доступ к графической сессии.

### Проверка версии 3.0

30 декабря 2026 г. на Windows открыли в скрытом окне Tk 14 экспортов отдельных тестовых сессий Codex CLI. В каждой сверили общее число токенов, кеш, команды и их ошибки с исходными событиями. Совпали все 14, включая 25 команд и 12 неуспешных попыток выполнения команд. Из этих сессий 8 проверяли диагностику, ещё 6 — [ответы по данным сборок](usage.md#stability). Четыре стартовые попытки без экспорта в выборку не вошли. Совпадение счётчиков не означает, что все ответы были правильными.

На обеих языковых версиях проверили работу окна. Сохранённая числовая история открылась без потерь. Отдельный синтетический тест проверил один сигнал при новом сбое, отсутствие повторного сигнала при дописывании следующего хода и остановку при удалении файла.

<a id="english"></a>
## Desktop guide

[Home](../README.md) · [Source](../tools/desktop.py) · [Apache 2.0](../LICENSE)

Use Desktop to review several Doctor runs or spot a new failure in a selected file. For a single check, try the [offline page](../Codex-Fit.html).

Use Python 3.10+ with Tk and Node.js 20+ on PATH. [Download the ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) and extract the whole project. On Windows, double-click `tools/Codex-Fit.cmd` and select **English**. For a terminal launch start in the extracted folder. On Linux and macOS use the command below. On Windows replace `python3` with `py -3`.

```sh
python3 -I -B tools/desktop.py --lang en
```

1. Select **Try demo**. Expect 1,290 tokens, 3 calls and 2 repeat polls. The synthetic example stays out of history and makes no model calls.
2. Select **Open JSONL**. Use one local UTF-8 file up to 16 MiB saved from the standard output of `codex exec --json`. Internal logs and chat history are unsupported. A fresh Codex run can consume your allowance. An existing export is enough.
3. Review the first row and one suggestion. Complete means the run ended. Check the answer against a reference. Select another row for its advice. A dash means no measurement. The total already includes cached tokens. Repeats and outputs over 16 KiB are clues. These counts cannot determine cost or remaining allowance.

**Watch file** becomes available after opening an export. Every five seconds Desktop checks the selected file for changes and reruns local Doctor only after a change. A new failure status or increase in failed commands shows a message and rings the system bell if enabled. Changes between checks can be missed. Deleting the file, truncated JSON or a read error stops the watch. Reopen the file after the writer finishes. Select **Stop watching** to stop manually.

**History in memory** holds the latest 100 completed or failed snapshots. Several snapshots may refer to a single run. **Save a copy** writes only numbers and missing values to a new JSON file, excluding names, paths, commands and messages. **Load history** replaces the list and stops watching. Save any results you want to keep first. **Clear** empties the window and stops watching. Saved copies stay on disk.

Desktop never scans folders, installs skills, contacts the network or changes your profile. Closing the window ends the session. Append `--smoke` to test both languages with synthetic data. This requires a graphical session.

### 3.0 validation

On December 30, 2026, we loaded 14 real Codex CLI test exports into a hidden Tk window on Windows. Total and cached tokens, command counts and command failures matched the original events for all 14 runs, covering 25 commands with 12 failures. Eight runs exercised diagnostics and six tested [workflow answers](usage.md#stability-en). Four startup attempts with no export were excluded. Matching counters do not establish answer quality.

We exercised both languages and verified a numeric history round trip. A separate synthetic test verified one alert for a new failure, no duplicate on the next turn and a stopped watch after file removal.
