# Как сравнить два запуска Codex

[English](#english) · [На главную](../README.ru.md) · [Скачать ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip)

**A** — как вы работали раньше. **B** — та же задача после одной правки. Сравнение работает на вашем компьютере. Модель не запускается.

## Сначала попробуйте пример

Распакуйте ZIP, откройте **Codex-Fit.html** и нажмите **Сравнить расход → Посмотреть пример**. Данные вымышлены.

| Что видно | Как это понимать |
|---|---|
| 60 000 → 50 000 токенов | Суммарный расход снизился на 16,67%. |
| 10 300 → 12 500 входных токенов без кеша | Эта часть расхода выросла на 21,36%. |
| Без задачи №4 получается +4,55% | Одна задача меняет вывод. В ней не видно ожидаемого вызова инструмента. |

Проверьте четвёртую задачу отдельно, прежде чем сохранять настройку. Для возврата нажмите **К своим данным**.

## Теперь возьмите два своих результата

1. **Есть числа.** Укажите входные и выходные токены с обеих сторон. Если знаете размер кеша, добавьте его. Неизвестное поле оставьте пустым. Ноль означает, что измерение было.
2. **Есть файлы.** Нажмите **Выбрать файл A** и **Выбрать файл B**. Подходит сохранённый стандартный вывод `codex exec --json` в UTF-8 по одному запуску на файл. Вариант для нескольких задач описан ниже. Предел на файл — 16 МиБ.
3. **Раскройте «Сверить условия, результат и применение инструмента».** Укажите известные данные. Сравнивайте одну задачу с одинаковыми исходными файлами, правами, версией клиента, моделью, режимом рассуждения и проверками. Если меняли несколько вещей, отметьте, что условия различаются.

Если есть только ответ из обычного чата без счётчиков, точный расход восстановить нельзя. Не загружайте историю чатов, внутренние журналы сеансов или накопительные снимки. Для сравнения достаточно предоставленных чисел. Новые запуски Codex могут расходовать лимит тарифа.

## Где искать числа

В выводе CLI найдите событие `turn.completed` и блок `usage`. Для нескольких ходов удобнее выбрать файл. Fit сложит показания завершённых ходов одного потока.

| Поле CLI | Поле на странице |
|---|---|
| `input_tokens` | Ввод целиком, включая кеш |
| `cached_input_tokens` | Из него кеш |
| `output_tokens` | Вывод целиком |
| `reasoning_output_tokens` | Из него рассуждения, если клиент их указывает |

Например, при вводе 1 000, кеше 800 и выводе 150 общий объём равен **1 150**, ввод без кеша — **200**. Кеш, запись в кеш и рассуждения повторно не прибавляются. Этот показатель не определяет стоимость, остаток подписки или размер окна контекста.

Процент равен `(B − A) / A × 100`. Минус означает снижение. Если A равен нулю, процент не определён. Прочерк в суммах означает, что данных недостаточно. При оборванном запуске или отсутствии пары общий процент не выводится. Доступные пары остаются в таблице.

## Как отличить удачный запуск от полезной настройки

- **Качество.** Отметьте, прошли ли одинаковые проверки. Успешное завершение CLI само по себе этого не гарантирует.
- **Применение.** Введите точное имя MCP в формате `server/tool`, например `fastsh/run`, если так называется ваш инструмент. Fit ищет завершённый вызов `mcp_tool_call` в файле CLI. Ошибка вызова отмечается отдельно. Упоминание в тексте ответа не считается вызовом. Для навыка или правила оцените применение вручную. Если доказательств нет, оставьте «Неизвестно».
- **Контрольный случай.** В A проверяемый инструмент должен отсутствовать или оставаться выключенным. Для B отдельно отметьте, нужен ли он на этой задаче. Отсутствие записи о вызове не доказывает, что инструмент выключен в профиле.
- **Вызовы и чтения.** Завершённые действия считаются один раз по идентификатору внутри хода. Для простых команд `cat`, `head`, `tail`, `sed -n` и `Get-Content` Fit ищет повтор той же команды с тем же непустым выводом. Другое действие прерывает поиск повторов. Сложные команды, чтения внутри MCP, скрытые действия и причины повтора скрипту неизвестны. Прочерк означает, что чтений не удалось распознать или журнал неполон.
- **Время.** Укажите миллисекунды, измеренные одинаково с обеих сторон. Fit не выводит длительность из количества токенов.

Суммы включают все завершённые пары с данными, даже когда условия различаются. Сначала посмотрите на предупреждения. В таблице каждая задача получает номер по порядку появления. Для нескольких попыток показаны медиана и диапазон доступных процентов. Проверка влияния убирает сразу все попытки одной задачи и пересчитывает разницу. При следующей проверке полезно поменять порядок A и B.

<a id="series"></a>
## Несколько задач или повторов

Возьмите [A.json](../examples/usage/A.json) и [B.json](../examples/usage/B.json) из папки `examples/usage`. Это те же данные, что в демонстрации. Откройте обе копии в текстовом редакторе и подставьте свои числа. Выберите полученные файлы в конструкторе. Для сводок поля заполняются из файлов.

В каждой сводке нужен объект `{"format":"codex-fit/1","runs":[...]}` с 1–500 запусками. Каждая запись в `runs` описывает одну попытку.

| Поля | Что указать |
|---|---|
| `task`, `trial` | Одинаковая короткая метка задачи и положительный целый номер попытки в A и B. Повторять ключ внутри одной стороны нельзя. |
| `version`, `model`, `effort`, `conditions` | Версия клиента, модель, режим рассуждения и метка остальных условий. Метку повторяйте только при совпадении условий. Не включайте в неё проверяемое изменение. |
| `quality` | `pass`, `fail` или `unknown` по результатам одинаковых тестов. |
| `expected` | Ожидается ли вызов в B — `on`, `off` или `unknown`. Поставьте одно значение в обоих файлах. |
| `activation` | Наблюдавшийся результат — `seen`, `not_seen`, `failed` или `unknown`. |
| `status` | `ok` по умолчанию. Другие значения — `failed`, `partial`, `missing`. Для пропуска оставьте только ключ пары и статус. Если попытка отсутствует с обеих сторон, добавьте её явно. |
| `usage` | Счётчики из таблицы выше. Не смешивайте разные способы учёта. |
| `duration_ms`, `calls`, `reads`, `repeats` | Время, число вызовов, распознанных чтений и повторов. Неизвестные значения пропускайте. |

**Конфиденциальность.** Используйте только файлы, которым доверяете. Они разбираются локально. Журналы могут содержать пути, команды и личные данные. Кнопка **Скачать отчёт** сохраняет числа, статусы и номера задач без текстов, путей и названий. Это итог для просмотра. Для повторного расчёта сохраните исходные сводки отдельно. После работы нажмите **Очистить данные**.

<a id="cli"></a>
## Если удобнее терминал

При наличии Node.js 20+ выполняйте команды из распакованной папки. Никаких пакетов устанавливать не нужно.

```sh
node scripts/compare.cjs --demo
node scripts/compare.cjs examples/usage/A.json examples/usage/B.json
node scripts/compare.cjs A.jsonl B.jsonl --mcp fastsh/run
```

В последней строке замените имена файлов и инструмента на свои. Код 0 означает, что отчёт сформирован. Проверьте `flags` и строки `rows`. Код 2 означает ошибку чтения, формата или аргументов.

[События Codex CLI](https://learn.chatgpt.com/docs/non-interactive-mode) · [Поля событий](https://github.com/openai/codex/blob/main/codex-rs/exec/src/exec_events.rs) · [Расчёт расхода за ход](https://github.com/openai/codex/blob/main/codex-rs/exec/src/event_processor_with_jsonl_output.rs)

---

<a id="english"></a>
## Compare two runs of the same task

[Home](../README.md) · [Download ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip)

1. Extract the ZIP and open **Codex-Fit.html**. Select **EN → Compare usage → Try an example**. Four fictional tasks total 60,000 tokens before and 50,000 after. Remove task four and usage rises 4.55%. The expected call is missing on that task. Investigate before adopting the change.
2. Select **Back to my data**. Enter input and output tokens for A and B. Add cached input if known. Leave unknown fields blank. Alternatively choose two files, one saved UTF-8 `codex exec --json` stream per run, up to 16 MiB per file. Chat transcripts, internal session logs and cumulative snapshots are unsupported.
3. Expand **Verify conditions, outcome and tool use**. Keep the task, starting files, permissions, checks, client version, model and reasoning effort fixed. Change one setting. Record test outcomes separately. You can measure elapsed time in milliseconds if the same method was used for both runs.
4. For CLI files enter the exact MCP name, such as `fastsh/run`. Only a matching completed MCP item counts as observed. Failures are flagged separately. For skills and rules record your observation manually. A missing event cannot establish that the tool was disabled. Use a baseline without the tool and include a control task that should leave it unused in B.

**Read the report.** Fit sums `turn.completed.usage` values. Volume is `input_tokens + output_tokens`. Cached input, cache writes and reasoning are never added again. Uncached input is `input_tokens − cached_input_tokens`. Costs and subscription limits cannot be derived from this total. A negative percentage means B used less. A zero baseline, missing data or an incomplete run can leave a dash. Totals include flagged runs when counts are available. Review warnings before drawing conclusions.

Completed tool items count once per ID within a turn. Repeat hints require the same recognized read command and identical nonempty output. Fit handles a subset of simple `cat`, `head`, `tail`, `sed -n` and `Get-Content` commands. Other actions reset the check. Reads inside MCP calls and complex shell commands are outside its scope.

**More than one task.** Copy [A.json](../examples/usage/A.json) and [B.json](../examples/usage/B.json). Edit the copies and select one on each side. Each file uses `format` equal to `codex-fit/1` and a `runs` list of 1–500 entries. A unique `task` string and positive integer `trial` match each pair regardless of list order. Match `version`, `model`, `effort` and `conditions` across a pair only when verified. The last field identifies everything held constant.

Use `quality` values `pass`, `fail` or `unknown`. Set `expected` to `on`, `off` or `unknown` for B on both sides. Record `activation` separately per run as `seen`, `not_seen`, `failed` or `unknown`. Default `status` is `ok`. Mark `partial`, `failed` or `missing` attempts explicitly. Leave out unknown metrics. Use only the pair key and status for a missing run. Record attempts missing from both files explicitly. The report shows a median and range for defined pair percentages and recalculates the total without each task, including all its trials.

**Privacy and export.** Only open trusted files. Keep logs local. The JSON report contains counts, flags and numbered tasks. Keep the two input summaries for future comparisons. Fit cannot reimport the exported report. Select **Clear data** when finished. Fit makes no model calls. Starting new Codex sessions may use your allowance.

For a terminal workflow use the [CLI examples](#cli) above with Node.js 20+. Exit 0 means the report was generated. Review `flags` and `rows`. Exit 2 indicates an input, format or argument error. See the [official CLI event guide](https://learn.chatgpt.com/docs/non-interactive-mode).
