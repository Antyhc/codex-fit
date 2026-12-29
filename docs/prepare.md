<a id="ru"></a>
# Подготовить данные до первого запроса

[English](#english) · [На главную](../README.ru.md) · [Как измеряли](#measure)

[Автоматический режим 2.0 и замеры полных сессий](automatic.md)

**Сначала посмотрите, хватает ли вам чисел.** Если да, можно закончить работу в терминале без вызова модели. Если нужна интерпретация, скопируйте только проверенный запрос в новый чат. Передавать файл, устанавливать навык и просить Codex запустить скрипт не требуется.

## Попробовать на своём проекте

1. Распакуйте [копию Codex Fit](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) отдельно от проекта. Проверьте [prepare.py](../tools/prepare.py) и нужный [скрипт](recipes.md#helpers). Нужен Python 3.10+ и, для двух последних команд, Git.
2. Откройте терминал в корне доверенного проекта. Укажите свой путь к распакованной папке и выполните **одну** команду. Замените имя файла или строку поиска.

```powershell
py -3 -I -B "C:\codex-fit\tools\prepare.py" logs app.jsonl --lang ru
py -3 -I -B "C:\codex-fit\tools\prepare.py" search retry.limit src --lang ru
py -3 -I -B "C:\codex-fit\tools\prepare.py" precommit --lang ru
```

В Linux и macOS замените начало команды на `python3 -I -B "$HOME/codex-fit/tools/prepare.py"`.

3. Проверьте результат. Например, для тестового лога получится такой запрос.

```text
Только по сводке, без команд.
Какой код ERROR лидирует? Укажи долю, первую строку и что проверить.
ERROR 13, негодных строк 3, скрыто кодов 0
код число первые строки
C1 7 1,2001,56025
C2 4 55,67001,202302
C3 2 1209,1000000
```

В этом примере на C1 приходится 7 из 13 учтённых ошибок (53,8%). Начните со строки 1. Причину по счётчикам установить нельзя.

## Что увидит модель

| Команда | Что остаётся в запросе |
|---|---|
| `logs` | В одном файле UTF-8 JSONL считаются записи с `level` ровно `ERROR`. До пяти кодов по частоте и первые три номера физических строк для каждого. Негодные записи отдельно. Текст сообщений не включается. |
| `search` | Строки с точным совпадением с учётом регистра в отслеживаемых рабочих файлах. По одной позиции на файл, до пяти файлов с наименьшим номером первого совпадения. Пропущенные двоичные, отсутствующие файлы и файлы с ошибками UTF-8 считаются отдельно. |
| `precommit` | До десяти записей в каждом списке. В индексе, вне индекса, новые файлы и добавленные в индекс строки с пробелами или табуляцией в конце. Один идентификатор в двух первых списках указывает на частичное добавление. `omitted` показывает общее число скрытых записей. |

Если что-то пропущено, проверяйте оригинал перед выводом о полноте. Для поиска и Git нужна обычная папка `.git`. Действуют [ограничения скриптов](recipes.md#helpers). Проверка Git не ищет секреты.

- По умолчанию видны только обозначения C1, F1 и т. д. Для расшифровки добавьте `--show-key` сразу при запуске. Строка `LOCAL ONLY` выводится отдельно в stderr. **Не копируйте её в чат.** В терминале оба потока могут быть видны вместе. Обозначения действуют в пределах одного запуска.
- С флагом `--names` запрос содержит реальные коды или пути в JSON. Проверьте их перед передачей. Флаг несовместим с `--show-key`.
- Лимит `--max-bytes 4096` включает вопрос и переводы строк в UTF-8. При превышении скрипт не печатает часть запроса. Сузьте выборку или явно увеличьте предел. Это ограничение размера вывода в байтах.
- Скрипт из репозитория Apache-2.0 работает локально, не записывает результат, не меняет профиль и не вызывает модель. Для отмены достаточно перестать пользоваться им. Стоимость обращения к модели зависит от вашего тарифа. Для короткой диагностики Git часто достаточно самого Git.

<a id="measure"></a>
## Размер текста и расход сессии

На [тестовых данных 1.8](../scripts/large_fixtures.py) измерили исходный текст и готовый запрос целиком с инструкциями и обозначениями. Windows, Python 3.13.10, tiktoken 0.12.0, `o200k_base`, 29 декабря 2026 года.

| Текст | До, токены | Запрос RU | Запрос EN | Байт до / RU / EN |
|---|---:|---:|---:|---:|
| Миллион строк JSONL | 9 058 257 | 91 | 83 | 29 300 987 / 340 / 232 |
| 200 строк вывода поиска в 600 файлах | 2 508 | 97 | 73 | 8 546 / 432 / 230 |
| Статус Git и проверка пробелов | 64 | 61 | 55 | 198 / 209 / 166 |

Исходный текст — весь файл, вывод `git grep -n -F` или сумма вывода `git status --porcelain=v1 -uall` и `git diff --cached --check`. Вариант RU для Git выиграл всего три токена и занял больше байт. Codex может сам отфильтровать данные. По этой таблице нельзя определить экономию за сессию. В [36 запусках v1.8](large.md) короткая сводка не гарантировала снижения общего расхода.

[Команды проверки](#repeat) работают из папки Codex Fit. Первый запуск создаёт временные примеры и проверяет результат и неизменность проекта. Для подсчёта токенов нужен установленный tiktoken с данными `o200k_base`. При первом обращении библиотека может скачать словарь. Для полностью автономного замера заранее подготовьте кеш.

Для сравнения полных сессий A исследует файлы, B получает только подготовленную сводку в запросе. Обеим версиям задают один и тот же вопрос с проверяемым JSON-ответом. Ответ B с командами не засчитывается. В каждой паре одинаковые данные, модель и настройки. Второй повтор меняет порядок. Учитываются время подготовки B, число команд, правильность, ввод, кеш и вывод. Полные сессии v1.9 в таблицу не входят.

<a id="english"></a>
# Prepare data before the first turn

[Русский](#ru) · [Home](../README.md) · [Run the checks](#repeat)

**If the numbers answer your question, stop in the terminal.** For interpretation, paste the reviewed message into a fresh chat. No skill installation, file upload or in-chat command is required.

1. Extract a [copy of Codex Fit](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) outside your project. Review [prepare.py](../tools/prepare.py) and the [helper](recipes.en.md#helpers). Use Python 3.10+ and Git for the last two tasks.
2. From the root of a trusted project, choose one command. Adjust the script path, file or search literal. On Windows replace `python3` with `py -3` and use the actual Windows path.

```sh
python3 -I -B "$HOME/codex-fit/tools/prepare.py" logs app.jsonl
python3 -I -B "$HOME/codex-fit/tools/prepare.py" search retry.limit src
python3 -I -B "$HOME/codex-fit/tools/prepare.py" precommit
```

3. Review the output. The synthetic log produces this complete message.

```text
Use only the data below. No tools. Note gaps.
Which ERROR code leads? Give its share, first line and a next check.
13 ERROR, 3 invalid, 0 omitted codes
code count first lines
C1 7 1,2001,56025
C2 4 55,67001,202302
C3 2 1209,1000000
```

C1 accounts for 7 of 13 counted errors (53.8%). Start at line 1. Counts alone cannot establish cause.

| Command | What the prompt keeps |
|---|---|
| `logs` | Exact `ERROR` levels in one UTF-8 JSONL file. Up to five codes ranked by frequency, the first three physical line numbers per code and separate invalid counts. No message bodies. |
| `search` | Case-sensitive literal matching lines in Git-tracked working files. The first hit per file for up to five files ranked by earliest line. Separate counts for binary, missing and invalid UTF-8 files. |
| `precommit` | Up to ten entries each for staged, unstaged, untracked and added staged lines ending with spaces or tabs. Matching IDs in the first two lists indicate partial staging. The omitted count covers all four lists. |

Check the originals when results are incomplete. Search and Git require a regular `.git` directory. [Helper restrictions](recipes.en.md#helpers) apply. This is not a secrets check.

- Aliases such as C1 and F1 last for one run. Add `--show-key` on that run to see the mapping on stderr. **Keep the LOCAL ONLY line private.** A terminal may display both streams together.
- Use `--names` instead to include real paths or codes as escaped JSON. Inspect them before sharing.
- The default `--max-bytes 4096` includes the question and newlines in UTF-8. An oversized result produces no prompt. Narrow the scope or raise the limit explicitly.
- This Apache-2.0 tool runs locally without writing a report, changing your profile or calling a model. Stop using it to undo. Model charges depend on your plan. For short Git diagnostics, Git alone may suffice.

## Text size and session usage

We counted the original text and the entire prepared prompt, including instructions and aliases. [1.8 fixtures](../scripts/large_fixtures.py), Windows, Python 3.13.10, tiktoken 0.12.0, `o200k_base`, December 29, 2026.

| Input | Raw tokens | EN prompt | RU prompt | Bytes raw / EN / RU |
|---|---:|---:|---:|---:|
| One million JSONL lines | 9,058,257 | 83 | 91 | 29,300,987 / 232 / 340 |
| 200 matching lines in 600 files | 2,508 | 73 | 97 | 8,546 / 230 / 432 |
| Git status and whitespace check | 64 | 55 | 61 | 198 / 166 / 209 |

The baseline is the complete log, `git grep -n -F` output, or combined `git status --porcelain=v1 -uall` and `git diff --cached --check` output. The Russian Git prompt saved only three tokens and used more bytes. Codex may already filter locally. [See separate session measurements and automatic setup](automatic.md#english). [36 earlier runs](large.md#english) show why this distinction matters.

<a id="repeat"></a>
## Повторить проверку · Reproduce

From the checkout, verify both languages against fixtures and check project integrity. The first command needs no tokenizer. The second requires tiktoken and may download its vocabulary on first use. Cache `o200k_base` in advance for offline use.

```sh
python3 -I -B scripts/compare_prepared.py --measure
python3 -I -B scripts/compare_prepared.py --measure --tokens
python3 -I -B scripts/compare_prepared.py
```

The last command shows a plan. For live sessions, A investigates the files. B receives prepared facts. Both answer the same graded question in JSON. B must run zero commands. Each pair uses matching inputs, model and settings. The second repeat reverses the order. The report includes preparation time for B, command counts, quality, input, cache and output. Check failed and excluded runs before interpreting any differences.

**Только по явному выбору. Эти команды запустят 12 сессий и потратят лимит Codex.** Нужны чистый тестовый профиль, авторизация ChatGPT и две новые папки для результатов. Для Windows используйте Python 3.11+.

**Opt in only. The next block starts 12 sessions and uses Codex quota.** Use a clean test profile with ChatGPT login and two new output directories. On Windows use Python 3.11+.

```sh
python3 -I -B scripts/compare_prepared.py --run fit-ab-prepared
python3 -I -B scripts/ab_report.py fit-ab-prepared/rows.json fit-ab-prepared-report
```
