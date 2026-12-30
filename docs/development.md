<a id="ru"></a>
# Codex Fit 2.1 · Правки Python

[English](#english) · [На главную](../README.ru.md) · [Измерения](#results)

**Начните с проверки окружения.** Откройте терминал в корне доверенного проекта с каталогом `tests`. Если работаете в самом Codex Fit, выполните команды ниже. Для другого проекта подставьте полный путь к проверенной копии [dev.py](../tools/dev.py). Нужен Python 3.10+ без дополнительных пакетов.

```powershell
py -3 -I -B tools/dev.py doctor
py -3 -I -B tools/dev.py plan tools/search.py --symbol search --lang ru
```

Первая команда проверяет каталог тестов и пробует записать, прочитать и удалить временные данные. Вторая локально разбирает исходник без импорта и показывает строки функции. Обе работают без модели. При ошибке прав доступа повторите проверку в том же окружении, где будут запускаться тесты. Проверьте доступность временной папки, не отключая песочницу. На Linux и macOS замените `py -3` на `python3`.

### Как передать задачу в Codex

- **Чат с подключённым обработчиком.** В новом локальном чате вставьте обе строки одного сообщения из примера. В дополнительный контекст попадают только фиксированные указания и номера строк. Исходный запрос виден модели. В режиме `dev` можно читать код и вносить разрешённые правки. Без этого префикса обработка обычных запросов не меняется.
- **Терминал без подключения.** Добавьте к `plan` флаги `--preflight --code`. Команда сначала проверит каталог `tests` и временную папку. Просмотрите JSON локально и вставьте его в чат вместе с задачей, если код можно передавать. Вывод содержит исходный текст. Не вставляйте секреты.

```text
fit ru dev tools/search.py search
Проверь, как считаются два совпадения на одной строке. Объясни поведение без правок.
```

Для выбора по задаче опустите имя функции в чате или замените `--symbol search` на `--task "search CLI"` в терминале. Поддерживаются функции, классы, методы `Class.method` и блок `__main__`. Выбор до трёх непересекающихся фрагментов основан на совпадении слов и имён. Идентификаторы на английском надёжнее. Если цель известна, укажите её явно.

Для повторного просмотра в том же чате передайте `--seen ИДЕНТИФИКАТОР` из предыдущего вывода. При совпадении пути, содержимого, выбора диапазонов и режима выдачи команда вернёт `unchanged` без фрагментов. Файл проверяется заново. История не записывается. После очистки контекста пропустите `--seen`. Codex вправе повторно прочитать файл.

### Проверка правок

Только в доверенном проекте. Следующая команда **запускает код тестов** с вашими правами. Если работаете через Codex, явно попросите использовать эту команду для полного прогона.

```powershell
py -3 -I -B tools/dev.py check
```

Для одного файла добавьте `--pattern test_search.py`, для другого каталога — `--tests tests/unit`. В отчёте проверьте `exit`, число тестов и признак `clipped`. При частичном выводе видны примеры ошибок, частоты и конец журнала. Для полного вывода **запустите тесты заново** с `--full`. Убедитесь, что повторный запуск допустим. Отчёт может содержать пути, фрагменты данных и сообщения из тестов.

### Подключение и обновление

Следуйте [инструкции для одного проекта](automatic.md). После обновления с 2.0 проверьте шесть файлов в `tools/`, которые использует обработчик — `fit.py`, `prepare.py`, `dev.py`, `logs.py`, `search.py` и `precommit.py`. Запустите прежнюю команду установки из того же каталога с `undo`, затем с `plan` и `enable`. Чужие изменения в файле будут сохранены. В новой сессии проверьте команду в `/hooks`.

```powershell
$cli = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
py -3 -I -B tools/fit.py status --codex $cli
```

Вне приложения Windows укажите абсолютный путь к своему Codex CLI. Простой `status` проверяет файл на диске. С `--codex` дополнительно запрашивается состояние команды в Codex через `hooks/list`. Если видите `untrusted`, проверьте и подтвердите именно `UserPromptSubmit` для `fit.py`. При `unknown` откройте `/hooks` вручную. Скрипт не выдаёт доверие. Режим `ask` предназначен для сводок и не принимает `dev`.

<a id="english"></a>
## Python edits

[Home](../README.md) · [Measurements](#results)

**Check the environment first.** Run these commands from the trusted Codex Fit checkout. In a different project, use the absolute path to your reviewed copy of [dev.py](../tools/dev.py) and a project-relative source file. Python 3.10+ suffices. On Windows use `py -3` in place of `python3`.

```sh
python3 -I -B tools/dev.py doctor
python3 -I -B tools/dev.py plan tools/search.py --symbol search
```

The first command verifies the default tests directory and temporary storage with a short write, read and cleanup. Run it in the same environment as your tests. If it fails, check temporary folder permissions while keeping sandbox restrictions in place. The second command selects source ranges without importing the module. Neither command calls a model.

- **With the project hook**, paste the two lines below into a single message in a new local chat. The hook adds fixed guidance and line numbers. Codex sees the original request and may use authorized tools. Ordinary chat is unchanged.
- **Without hooks**, add `--preflight --code` to the plan command. It probes the tests directory and temp access first. Inspect the JSON for secrets before pasting it into chat alongside the task. This option includes actual source.

```text
fit dev tools/search.py search
Explain how two hits on one line are counted. Keep files unchanged.
```

Omit the symbol to rank blocks by task keywords in chat. For the terminal, replace `--symbol search` with `--task "search CLI"`. Use an exact symbol for a known function, class, `Class.method` or `__main__`. For repeat requests in the same conversation, pass the previous id with `--seen ID`. Identical path, content, ranges and source mode return `unchanged` without resending the excerpt. The tool still reads the file and keeps no persistent history. Omit the id after a context reset. Codex can still read files again.

**Testing executes trusted project code** with your permissions. Ask Codex explicitly to run this command for the full check, or run it yourself.

```sh
python3 -I -B tools/dev.py check
```

Use `--tests tests/unit` for another directory or `--pattern test_search.py` for a subset. Check the exit code, test count and `clipped`. For complete output, `--full` **runs the tests again**. Consider side effects first. Reports may contain private paths, messages and data.

**Enable or update** following [the single-project instructions](automatic.md#english). To upgrade from 2.0, review the six hook files in `tools/` (`fit.py`, `prepare.py`, `dev.py`, `logs.py`, `search.py` and `precommit.py`). Run `undo`, `plan` and `enable` from the same directory, then review the command in `/hooks` in a new local session. Use `python3 -I -B tools/fit.py status --codex /absolute/path/to/codex` for the CLI trust check. Plain `status` checks the definition on disk. The extra check reads `hooks/list` without granting trust. For `untrusted` review the exact UserPromptSubmit command. For `unknown` inspect it manually. The read-only `ask` shortcut excludes development mode.

### Ограничения · Limits

- UTF-8 Python, ≤256 KiB. До трёх целых блоков, 4 608 байт исходника. Если главный блок больше, видны только номера строк. Ранжирование эвристическое. Скрытые пути, ссылки и выход из проекта не поддерживаются.
- Up to three whole blocks and 4,608 bytes of source. Oversized top matches return locations only. Ranking is heuristic. No hidden paths, links or parent traversal.
- Отчёт `check` ограничен 3 200 байтами. Для вывода свыше 1 МиБ анализируются первые и последние 512 КиБ. Виден пример максимум четырёх групп. Частичные данные не заменяют полный журнал.
- The compact report is limited to 3,200 bytes. Above 1 MiB it examines the first and last 512 KiB only. At most four grouped samples are shown. Counts can be incomplete. The child process exit code is preserved.

<a id="results"></a>
## Сравнение на правках кода · Editing benchmark

**Экономия 20% на правках не подтвердилась.** В основной серии общий расход вырос на 1,67%, хотя ввод без кеша сократился с 90 086 до 73 258 токенов (−18,68%). Сводка выиграла в двух из восьми пар. Каждая группа прошла 50 из 50 дополнительных проверок. Используйте режим по задаче.

**The 20% editing target was missed.** Overall usage rose by 1.67% despite uncached input dropping from 90,086 to 73,258 tokens (−18.68%). B used fewer tokens in two of eight pairs. Each arm passed all 50 independent checks. Select the workflow per task.

| Задача · Task | A | B | Δ B |
|---|---:|---:|---:|
| Исправление логов · Log parser fix | 165 305 | 182 840 | +10.61% |
| Частичное добавление в Git · Partial staging fix | 195 390 | 204 072 | +4.44% |
| Флаг поиска · Search flag | 170 443 | 178 983 | +5.01% |
| Режим JSON · JSON output | 292 813 | 271 805 | −7.17% |
| **Всего · Total** | **823 951** | **837 700** | **+1.67%** |

29.12.2026 · Windows · Python 3.14.6 · Codex CLI 0.180.0-alpha.5.1 · gpt-6.3-astra · low · [исходники / source](https://github.com/Antyhc/codex-fit/commit/eac3ccd6aeed8ada8d9f6c290af06c304957fa00).

В 16 сессиях Codex менял реальные модули в изолированных копиях с тестовыми данными. Две ошибки внесены специально. В остальных задачах нужно было добавить функцию CLI. Для каждой задачи провели две пары с обратным порядком запуска. Обе группы получили одинаковые исходники, временные папки внутри проекта и критерии приёмки. В B перед первым ответом добавлялся результат `plan --task … --preflight --code`. Обработчик чата не использовался. Модель сама выбирала команды и не запустила `dev.py check` ни в одной из этих 16 сессий.

В каждой копии новый тест сначала выявил проблему, после правки прошли все 12 тестов. Отдельно проверялись другие входные данные, вывод, сохранность индекса Git и отсутствие посторонних правок. Сумма входных и выходных токенов из `turn.completed.usage` включает кешированный ввод один раз. В каждой группе выполнена 41 команда. Это небольшая выборка. Расход лимита подписки по ней определить нельзя.

**Отдельная серия.** В четырёх дополнительных сессиях мы указали точную команду для запуска тестов до и после исправления парсера. У A обычный unittest, у B компактный отчёт. При 41 сбое из 51 теста расход вырос с 196 553 до 223 254 токенов (+13,58%). Все четыре исправления прошли 52 теста и по шесть независимых проверок. В ходе испытания обнаружился сбой доступа к временной папке. В релизе `check` читает поток в памяти. Повторная локальная проверка в песочнице Windows сохранила код 1 и три группы по 20, 20 и 1 сбою. A/B относится к сборке до этой замены. Экономия токенов после замены не измерялась.

Across 16 sessions Codex edited real source modules in isolated copies with synthetic inputs. Two regressions were seeded and two tasks requested CLI features. Each task ran twice per arm with reversed order. A and B shared source snapshots, project-local test temp directories and acceptance criteria. B received `plan --task … --preflight --code` before the first turn. No chat hook was active. Codex selected its own commands and never invoked `dev.py check` in those 16 sessions.

Every new regression test failed before the patch and all 12 tests passed afterwards. Independent checks covered new inputs, answers, index preservation and edit scope. Each arm used 41 shell calls. Usage sums input and output from `turn.completed.usage` and includes cached input once. This small sample cannot predict subscription savings.

**Separate series.** Four additional sessions explicitly requested native unittest (A) or compact reporting (B) before and after the log fix. With 41 failing tests out of 51, usage rose from 196,553 to 223,254 tokens (+13.58%). All four patches passed 52 tests plus six independent checks each. A temp access error led to a change in the release build. It reads a bounded stream in memory. An offline Windows sandbox replay preserved exit 1 and three groups of 20, 20 and 1 failures. The A/B figures predate this change. Its effect on token usage remains unmeasured.

[Данные без кода и журналов · Counters](examples/ab/development.json) · [Пересчитать локально · Offline analysis](../tools/dev_report.py)

```sh
python3 -I -B tools/dev_report.py
```
