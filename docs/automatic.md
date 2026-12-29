<a id="ru"></a>
# Codex Fit · Сводка до первого ответа

[English](#english) · [На главную](../README.ru.md) · [40 запусков](#results) · [Отмена](#undo)

Для правок кода откройте [режим разработки](development.md). Там же описана проверка доверия к команде.

**Если достаточно чисел, остановитесь на предварительном просмотре.** Чтобы получить рекомендацию, используйте `ask` один раз или подключите команду `fit` для локального чата в одном проекте. Обычные команды терминала остаются без изменений.

## Попробовать без установки

Распакуйте [копию проекта](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) в отдельную папку. Проверьте [fit.py](../tools/fit.py), [prepare.py](../tools/prepare.py), [dev.py](../tools/dev.py) и [три обработчика](recipes.md#helpers). В корне доверенного проекта подставьте свой путь к Codex Fit и имя файла.

```powershell
py -3 -I -B "C:\codex-fit\tools\fit.py" preview "fit ru logs app.jsonl"
```

Команда работает локально. Если нужен ответ модели, замените `preview` на `ask`. Потребуется вход через ChatGPT. Это расходует лимит Codex. Скрипт передаст в отдельную временную сессию только подготовленный вопрос и числовые данные с обозначениями. Режим чтения, без поиска в сети и без инструмента командной строки. Если Codex отсутствует в PATH, укажите `--codex` с полным путём к исполняемому файлу. Для приложения Windows путь можно получить в PowerShell.

```powershell
$cli = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
py -3 -I -B "C:\codex-fit\tools\fit.py" ask "fit ru logs app.jsonl" --codex $cli
```

## Подключить к одному проекту

1. В корне репозитория с обычной папкой `.git` выполните `py -3 -I -B "C:\codex-fit\tools\fit.py" plan`. Проверьте путь проекта и команду. Для Linux и macOS замените начало на `python3 -I -B "$HOME/codex-fit/tools/fit.py"`.
2. Если согласны, повторите с `enable`. Появится локальный файл `.codex/hooks.json`. Не добавляйте его в Git. Чужой или изменённый файл скрипт не перезапишет.
3. Откройте новую локальную сессию Codex из корня этого проекта. Проверьте источник через `/hooks` и подтвердите доверие после проверки кода. Убедитесь, что проект доверенный. `status` проверяет файл на диске. Факт включения смотрите в самом Codex.
4. Вставьте в чат **одну строку** из таблицы. Первый запуск проверьте на примере без секретов. Если Codex начал открывать файлы вместо ответа по сводке, проверьте `/hooks` или воспользуйтесь `ask`.

| Ввести в чат | Что обработается локально |
|---|---|
| `fit ru logs app.jsonl` | Частоты до пяти кодов ERROR, первые три номера строк для каждого и число негодных записей |
| `fit ru search retry.limit src` | Число строк с точным совпадением, первые позиции в пяти отслеживаемых файлах и пропуски |
| `fit ru precommit` | Файлы в индексе, вне индекса, новые и строки с пробелами в конце. До десяти записей в каждом списке |

Свой вопрос для чата добавьте **со второй строки** того же сообщения. Например, после `fit ru logs app.jsonl` напишите «Какова доля самого частого кода и с какой строки начать?». Условные C1, F1 действуют в пределах запуска. [Как получить расшифровку и проверить пропуски](prepare.md).

**Границы.** В чате Codex видит ваш исходный запрос целиком, включая набранное имя файла, текст поиска и вопрос. Не вводите секреты. Обработчик получает событие при каждом запросе, разбирает только префикс `fit` и передаёт в дополнительный контекст только фиксированные инструкции, обозначения и числа. Это подсказка модели. Она может вызвать инструменты. Не используйте для запрета доступа к файлам. Хук работает с правами пользователя. Подключайте только к доверенным проектам.

Пути относительные, с прямыми слешами, без пробелов, скрытых каталогов и переходов вверх. Для поиска подойдёт простой литерал. Для логов нужен UTF-8 JSONL. Действуют [ограничения обработчиков](recipes.md#helpers). Нужны Python 3.10+ и Git, для `ask` на Windows — Python 3.11+. Пакеты Python не требуются. Код Apache-2.0. Если нужен полный текст или причина сбоя, отдельно проверьте исходные строки.

<a id="undo"></a>
**Отмена.** Запустите ту же команду с `undo` в корне проекта. Удаляется только совпадающее определение. При изменении шести скриптов проверка контрольной суммы остановит обработку. После проверки обновления повторите `undo`, `plan`, `enable` и проверку доверия. При переносе проекта или смене пути к Python проверьте старый файл вручную. Глобальные настройки Codex не меняются.

<a id="results"></a>
## Что показали 40 запусков

Windows, Codex CLI `0.180.0-alpha.5.1`, `gpt-6.3-astra`, low, 29 декабря 2026 года. По два повтора, во втором порядок обратный. Контроль A решал задачу самостоятельно. Вариант B получал сводку. В обеих группах одинаковый критерий ответа в JSON. Время подготовки включено. Вход и выход из `turn.completed.usage` суммируются один раз. Ввод из кеша входит в итог.

| Задача в серии 2.0 | Обычный Codex | Команда fit | Изменение |
|---|---:|---:|---:|
| Миллион строк JSONL | 63 265 | 24 922 | −60,61% |
| Поиск в 600 файлах | 150 524 | 24 882 | −83,47% |
| Проверка Git | 50 748 | 24 888 | −50,96% |
| **6 пар** | **264 537** | **74 692** | **−71,77%** |

Все 12 ответов прошли проверку. В B во всех шести сессиях было ноль команд модели, в A суммарно 11. Ввод без кеша снизился с 46 668 до 22 092 (−52,66%). Медиана времени — с 18,12 до 6,69 с. Без поиска снижение общего расхода составило 56,31%. Проверяли три узкие задачи на [тестовых данных](../scripts/large_fixtures.py). Экономию подписки и эффект на произвольной разработке по этим данным оценить нельзя.

- [Автоматическая подготовка 2.0](../examples/ab/prompt.json) добавляла сводку через UserPromptSubmit. Для теста использовали временное определение в процессе CLI. Числа относятся к этому сценарию. Установка в приложении и отдельная команда `ask` не входили в серию.
- [Готовая сводка 1.9](../examples/ab/prepared.json) в отдельной серии дала 185 487 → 74 572 токена, 12 из 12 верных ответов. Разница между двумя вариантами B всего 120 токенов. Контрольные серии различались. Преимущество 2.0 — отсутствие ручного копирования.
- [Перехват вывода](../examples/ab/rewrite.json) отклонили. В тесте PreToolUse строки сжимались в диапазоны, пути группировались. Правильных ответов 3 из 8 против 8 из 8 в контроле. На одном логе модель посчитала восемь строк представления вместо 360 исходных. В поставке перехвата нет.

<a id="english"></a>

For Python edits or to verify hook trust, see [development mode](development.md#english).

# Codex Fit · Local summaries before the first turn

[Русский](#ru) · [Home](../README.md) · [Repeat the tests](#repeat)

**If the counts answer your question, stop at preview.** For advice use `ask` once or enable a project-only `fit` shortcut in local Codex. Ordinary shell commands keep their original output.

### Try it once

Extract [Codex Fit](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) outside your project. Review [fit.py](../tools/fit.py), [prepare.py](../tools/prepare.py), [dev.py](../tools/dev.py) and the [three helpers](recipes.en.md#helpers). In a trusted project root, substitute your path and file name.

```sh
python3 -I -B "$HOME/codex-fit/tools/fit.py" preview "fit logs app.jsonl"
```

Preview is local. Replace `preview` with `ask` to use Codex quota with an existing ChatGPT login. Only the prepared question and alias summary go into the prompt for a fresh read-only CLI session in a temporary directory, with shell and web search disabled. Pass an absolute executable path with `--codex` if needed. On Windows use `py -3` and the path to your copy.

### Enable in one Git project

1. From the project root with a regular `.git` directory, run `python3 -I -B "$HOME/codex-fit/tools/fit.py" plan`. Review the target and command.
2. Repeat with `enable` if you agree. Keep the new machine-specific `.codex/hooks.json` out of Git. Existing or edited definitions are preserved.
3. Start local Codex in that trusted root. Inspect and trust the reviewed source in `/hooks`. The `status` action verifies the local file only. Confirm activation in Codex itself.
4. Enter one line from the table in a new chat. Use a harmless test file first. If Codex starts opening files, check `/hooks` or switch to `ask`.

| Chat shortcut | Local result |
|---|---|
| `fit logs app.jsonl` | Up to five ERROR codes, three first line numbers per code and invalid row count |
| `fit search retry.limit src` | Matching lines, first hits in up to five tracked files and skips |
| `fit precommit` | Staged, unstaged, untracked and added staged trailing whitespace, up to ten entries each |

An optional second line in the same chat message can ask a specific question. Use one-line requests with `ask`. C1 and F1 are per-run aliases. [Read the key and check omissions](prepare.md#english).

**Scope and privacy.** In chat the entire original message goes to Codex, including the path, literal and question you typed. Keep secrets out. The hook receives each prompt event and handles the `fit` prefix. Only fixed instructions, aliases and counts enter additional developer context. Models can still use tools. This is not an access boundary. The hook runs with your permissions. Use trusted projects only.

Use simple project-relative slash paths without spaces, hidden folders or parent traversal. Use a simple search literal and UTF-8 JSONL logs. [Helper restrictions](recipes.en.md#helpers) apply. Requires Python 3.10+ and Git, Python 3.11+ for Windows `ask`. No Python packages. Apache-2.0. For diagnosis inspect the original lines separately.

**Undo** with the same command and `undo`. Only the matching definition is removed. Changes to the six scripts invalidate the fingerprint. Review updates before running `undo`, `plan`, `enable` and checking trust again. Review the old file manually if the project or interpreter moved. The installer leaves global settings alone.

### Results from 40 sessions

Windows, Codex CLI `0.180.0-alpha.5.1`, `gpt-6.3-astra`, low, December 29, 2026. Two repeats in reverse order per task. A investigated the files. B received a summary. Same JSON grading criteria. Times include preparation. We added input and output tokens from `turn.completed.usage`, counting cached input once.

| 2.0 trial | Ordinary Codex | fit | Change |
|---|---:|---:|---:|
| One million JSONL lines | 63,265 | 24,922 | −60.61% |
| Search across 600 files | 150,524 | 24,882 | −83.47% |
| Git precommit check | 50,748 | 24,888 | −50.96% |
| **6 pairs** | **264,537** | **74,692** | **−71.77%** |

All 12 answers passed. Model shell calls fell from 11 to zero. Uncached input fell from 46,668 to 22,092 (−52.66%). Median time fell from 18.12 to 6.69 seconds. Excluding search, total usage fell by 56.31%. Three narrow [synthetic tasks](../scripts/large_fixtures.py) cannot predict subscription savings or general development results.

- [2.0 automatic preparation](../examples/ab/prompt.json) used a process-local UserPromptSubmit definition. These numbers exclude app setup and the separate `ask` shortcut.
- [1.9 prepared messages](../examples/ab/prepared.json) used 185,487 → 74,572 tokens in a separate series, 12/12 correct. The two B totals differed by just 120 tokens. The controls differed. Version 2.0 removes the manual handoff.
- [Rejected output rewriting](../examples/ab/rewrite.json) used PreToolUse, ranges for repeated lines and grouped paths. Only 3/8 answers passed versus 8/8 in the control. In a diagnostic follow-up the model counted eight compressed rows instead of 360 original lines. No command rewriting ships in 2.0.

<a id="repeat"></a>
## Проверить результаты · Reproduce

Локальный пересчёт из корня Codex Fit. Создаются новые папки отчётов. Модель не вызывается.

Offline verification from the checkout creates new report directories, with no model calls.

```sh
python3 -I -B scripts/ab_report.py examples/ab/prompt.json fit-ab-prompt
python3 -I -B scripts/ab_report.py examples/ab/prepared.json fit-ab-prepared
python3 -I -B scripts/ab_report.py examples/ab/rewrite.json fit-ab-rewrite
python3 -I -B scripts/compare_fit.py
```

Последняя команда выводит план. [Тестовый сценарий](../scripts/compare_fit.py) требует отдельных флагов `--run NEW_FOLDER` и `--reviewed-test-hook` для 12 сессий, которые расходуют лимит. Только для изолированной тестовой машины с проверенными источниками. В тестовых процессах B отключается интерактивная проверка доверия к хукам на один запуск. Обычная установка требует проверки через `/hooks`. [Документация Codex](https://learn.chatgpt.com/docs/hooks).

The last command prints the plan. [The test runner](../scripts/compare_fit.py) requires both `--run NEW_FOLDER` and `--reviewed-test-hook` to spend quota on 12 sessions. Use an isolated test machine with reviewed sources only. B processes bypass interactive hook trust for that invocation. Normal setup requires review via `/hooks`. [Codex hook documentation](https://learn.chatgpt.com/docs/hooks).
