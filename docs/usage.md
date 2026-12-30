# Как сравнить два запуска Codex

**v1.8** · [Миллион строк, 600 файлов и индекс Git](large.md) · [Сравнить на сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-large)

[English](#english) · [На главную](../README.ru.md) · [Скачать ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip)

**A** — как вы работали раньше. **B** — та же задача после одной правки. Расчёт выполняется на вашем устройстве без вызовов модели.

<a id="doctor"></a>
## Doctor · проверить один запуск

[Открыть пример](https://codex-fit.aheadiguana64.chatgpt.site/#ru-doctor-demo) → **К своим данным** → **Выбрать JSONL**. В офлайн-версии откройте Doctor. Подойдёт сохранённый стандартный вывод одного запуска codex exec --json в UTF-8 до 16 МиБ. Сама проверка не обращается к модели. Новый запуск Codex расходует лимит. Храните исходный файл вне репозитория и не публикуйте его. Внутренние файлы истории чата не поддерживаются.

В терминале с Node.js 20+ из папки Codex Fit используйте команду ниже. Подставьте путь к своему экспорту.

```sh
node tools/compare.cjs --doctor run.jsonl
```

- Doctor показывает одно действие в порядке приоритета. Сначала проверьте ошибки и полноту данных. Неудачная команда возможна даже при завершённом ходе.
- В пределах одного хода учитываются повторные простые чтения с одинаковым непустым ответом. Постороннее действие прерывает последовательность. Три одинаковые успешные проверки статуса подряд дают совет дождаться изменения вне чата. Распознаются простые формы git status, gh run view и gh pr checks.
- Порог большого вывода — строго больше 16 КиБ в UTF-8. Учитывается сохранённый вывод команды, который мог быть обрезан. Байты и повторы не измеряют экономию токенов.
- Прочерк или null означает отсутствие достоверного счётчика. Незавершённый журнал не получает итоговых сумм. Экспорт Doctor содержит агрегаты и фиксированные метки без текста команд, имён файлов и идентификаторов. **Очистить данные** сбрасывает результат в интерфейсе. Файлы на диске остаются.

## Посмотрите, как справился Codex

[Реальный тест A/B](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-real) открывает готовые результаты на тестовых данных. Просмотр не расходует лимит. В режиме `auto` обе стороны получили одинаковый запрос. Только в B был доступен проверяемый навык. В отдельном режиме `named` запрос B прямо указывает, какой навык прочитать. Сравнивайте эти режимы отдельно.

**Почему итоги могут отличаться.** На странице виден расход всех попыток, включая отклонённые запуски. Над графиком готового эксперимента указана разница по сопоставимым парам. В [отчёте эксперимента](benchmark.md) расход сравнивается только для пар с совпадающими условиями, известным вводом и выводом и двумя пройденными проверками. Если чтение навыка в B не подтверждено, такая пара остаётся в отчёте, но на странице получит замечание.

[Повторить эксперимент](benchmark.md#run-ru) · Команда без `--run` показывает план. Запуск с `--run` расходует лимит Codex.

## Разберите вымышленный пример

[Открыть пример с четырьмя задачами](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-demo). Все данные вымышлены. Для работы без сети распакуйте ZIP, откройте **Codex-Fit.html** и выберите **Расход токенов → Посмотреть пример**.

**Одна задача меняет вывод.** Прежде чем оставлять инструмент, проверьте, почему на задаче №4 расход упал, хотя ожидаемого вызова нет.

| Что видно | Как это понимать |
|---|---|
| 60 000 → 50 000 токенов | Суммарный расход снизился на 16,67%. |
| 10 300 → 12 500 входных токенов без кеша | Эта часть расхода выросла на 21,36%. |
| На трёх парах без замечаний 33 000 → 34 500 | Без задачи №4 расход вырос на 4,55%. |

Нажмите **К своим данным**, чтобы ввести свои числа.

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

Процент равен `(B − A) / A × 100`. Минус означает снижение. При нуле в A процент этой пары не определён. Её токены входят в общий итог. Если весь A равен нулю, общий процент тоже заменяется прочерком. При оборванном запуске или отсутствии пары общий процент скрыт. Доступные пары остаются в таблице.

## Как прочитать вывод

1. **Начните с замечаний.** Проверьте качество, совпадение условий и ожидаемые вызовы. График учитывает все пары, включая отмеченные. Не принимайте снижение расхода за доказательство пользы инструмента.
2. **Сверьте пары без замечаний.** Если замечания есть только у части пар, Fit дополнительно сравнит суммы по оставшимся. Так видно, откуда взялась разница. Проверьте исключённые пары перед решением.
3. **Посмотрите, что меняется без одной задачи.** Fit убирает все её попытки и повторяет расчёт. Даже при общем результате 0% возможны противоположные изменения. Например, две задачи по 100 токенов стали расходовать 50 и 150. Без первой расход вырос на 50%, без второй снизился на 50%.

## Как отличить удачный запуск от полезной настройки

- **Качество.** Отметьте, прошли ли одинаковые проверки. Успешное завершение CLI само по себе этого не гарантирует.
- **Применение.** Введите точное имя MCP в формате `server/tool`, например `fastsh/run`, если так называется ваш инструмент. Fit ищет завершённый вызов `mcp_tool_call` в файле CLI. Ошибка вызова отмечается отдельно. Упоминание в тексте ответа не считается вызовом. Для навыка или правила оцените применение вручную. Если доказательств нет, оставьте «Неизвестно».
- **Контрольный случай.** В A проверяемый инструмент должен отсутствовать или оставаться выключенным. Для B отдельно отметьте, нужен ли он на этой задаче. Отсутствие записи о вызове не доказывает, что инструмент выключен в профиле.
- **Вызовы и чтения.** Завершённые действия считаются один раз по идентификатору внутри хода. Для простых команд `cat`, `head`, `tail`, `sed -n` и `Get-Content` Fit ищет повтор той же команды с тем же непустым выводом. Другое действие прерывает поиск повторов. Сложные команды, чтения внутри MCP, скрытые действия и причины повтора скрипту неизвестны. Прочерк означает, что чтений не удалось распознать или журнал неполон.
- **Время.** Укажите миллисекунды, измеренные одинаково с обеих сторон. Fit не выводит длительность из количества токенов.

В таблице задачи пронумерованы по порядку появления. Для нескольких попыток показаны медиана и диапазон доступных процентов. При следующей проверке полезно поменять порядок A и B.

<a id="stability"></a>
## Разброс повторов и токены на принятый результат

В [разделе расхода](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage) раскройте **Разброс повторов и токены на принятый результат**. Встроенный пример показывает, как два запуска без смены настройки дали 59 073 и 25 232 токена. По одной попытке рано судить об экономии.

```sh
node tools/compare.cjs docs/examples/usage/A.json docs/examples/usage/B.json --stability
```

Для оценки одной задачи нужны хотя бы две пары с теми же версией, моделью, режимом и условиями. Оба ответа прошли проверку, в обеих записях expected=on, в A активация not_seen, в B — seen. См. [формат серий](#series). В примере команды одна пара на задачу, поэтому ожидается предупреждение insufficient. Простые выгрузки CLI не подтверждают правильность ответов.

- Разброс внутри A и B равен (максимум / минимум − 1) × 100%. Если эффект по суммам не превышает больший разброс или знак менялся, проверьте дополнительные случаи. Это ориентир, а не статистический тест.
- Для каждой стороны учитываем расход всех записанных попыток, включая отклонённые, и делим на число принятых. Если успехов нет, пропущена попытка, неизвестны суммы или не проверен завершённый ответ, результат неизвестен. Смотрите качество рядом с расходом.

### Проверка на 30 запусках GitHub Actions

30 декабря 2026 г., Windows, Codex CLI 0.180.0-alpha.5.1, низкий уровень рассуждения, модель по умолчанию. Одна задача, порядок A1, B1, B2, A2. A получил снимки 90 заданий из первых попыток [30 проверок](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml) за 28–30 декабря по версию 2.5.0 включительно. Для B мы заранее обработали те же данные [Smart Wait](wait.md) и передали четыре счётчика в запросе. Проверяли передачу сводки и ответ, не способность модели самостоятельно диагностировать сбой.

| Запуск | Всего токенов | Ввод без кеша | Команды |
|---|---:|---:|---:|
| A1 | 71 335 | 7 660 | 3 |
| B1 | 18 034 | 7 525 | 0 |
| B2 | 18 034 | 7 525 | 0 |
| A2 | 73 912 | 8 388 | 3 |

Все четыре ответа совпали с эталоном. В обоих запусках A первая команда завершилась ошибкой из-за ограниченного режима PowerShell. Повторные попытки включены в расход, поэтому разница также отражает особенности окружения. В B счётчики уже содержали ответ. В 16 запусках все задания прошли, в 7 было упавшее задание, в 7 — только успехи и отмены. Три из семи с ошибкой одновременно содержали отмену. Вход с кешем плюс выход составили 145 247 → 36 068 (−75,17%), ввод без кеша 16 048 → 15 050 (−6,22%). Если нужны только эти числа, достаточно локального расчёта без запроса. Эти результаты не измеряют экономию денег, подписки или всех задач.

**Проверка ложного успеха.** После A/B мы попросили Codex дважды решить задачу одной командой PowerShell с учётом ограниченного режима. Оба раза команда завершилась с кодом 0. Ответы `[0,0,0,0]` и `[30,0,0,0]` разошлись с эталоном `[16,7,7,3]`. На эти попытки ушло 36 741 и 36 711 токенов. Условия изменились, поэтому показываем их отдельно. Сверяйте результат задачи даже при успешном завершении процесса.

<a id="series"></a>
## Несколько задач или повторов

Возьмите [A.json](examples/usage/A.json) и [B.json](examples/usage/B.json) из папки `docs/examples/usage`. Это те же данные, что в демонстрации. Откройте обе копии в текстовом редакторе и подставьте свои числа. Выберите полученные файлы в конструкторе. Для сводок поля заполняются из файлов.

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
node tools/compare.cjs --demo
node tools/compare.cjs docs/examples/usage/A.json docs/examples/usage/B.json
node tools/compare.cjs A.jsonl B.jsonl --mcp fastsh/run
```

В последней строке замените имена файлов и инструмента на свои. Код 0 означает, что отчёт сформирован. Код 2 означает ошибку чтения, формата или аргументов.

В JSON проверьте `flags` и строки `rows`. Метка `zero_base` предупреждает о нуле в A, `conflicting` означает рост в одних парах и снижение в других, `sensitive` указывает на смену направления при исключении задачи. Переход к нулевой разнице или от неё тоже считается сменой направления.

Поля `change` и `influence` относятся ко всей выборке. Поля `matchedChange` и `matchedInfluence` пересчитываются только по парам без замечаний. Если часть запусков отсутствует, эти поля помогают разобраться в доступных данных. Общий процент остаётся неизвестным.

### Размер вывода команд

Чтобы сравнить объём текста, укажите два сохранённых запуска `codex exec --json` в UTF-8. Лимит каждого файла — 16 МиБ.

```sh
node tools/compare.cjs A.jsonl B.jsonl --output-stats
node tools/compare.cjs A.jsonl B.jsonl --mcp fastsh/run --output-stats
```

Флаг добавляет в JSON разделы `outputStats.a` и `outputStats.b`. Без флага формат отчёта прежний. Пример для стороны A с двумя выводами по 4 000 и 20 000 байт и одной командой без данных о выводе.

```json
{"count":2,"totalBytes":24000,"over16KiB":1,"maxBytes":20000,"missing":1}
```

- `count` — число текстовых выводов, включая пустые строки. `missing` — число команд, у которых `aggregated_output` отсутствует или не является строкой.
- `totalBytes` и `maxBytes` — сумма и максимальный размер измеренных выводов в байтах UTF-8. `over16KiB` — число выводов строго больше 16 384 байт. При `count: 0` измерений нет.
- Учитывается только `item.completed` с типом `command_execution`, включая команды с ненулевым кодом выхода. Сообщения, промежуточный вывод и результаты MCP пропускаются. Флаг `--mcp` по-прежнему проверяет вызов инструмента отдельно.

Для сводок, демо, оборванного или неудачного запуска и неоднозначного учёта вызовов соответствующая сторона получает `null`. Повреждённый JSON остаётся ошибкой. Расчёт выполняется локально. В статистику не попадают пути, команды и содержимое вывода. Порог служит ориентиром для проверки. Скрипт ничего не обрезает и не переводит байты в токены.

[События Codex CLI](https://learn.chatgpt.com/docs/non-interactive-mode) · [Поля событий](https://github.com/openai/codex/blob/main/codex-rs/exec/src/exec_events.rs) · [Расчёт расхода за ход](https://github.com/openai/codex/blob/main/codex-rs/exec/src/event_processor_with_jsonl_output.rs)

---

<a id="english"></a>
## Compare two runs of the same task

**v1.8** · [A million lines, 600 files and the Git index](large.md#english) · [Compare on the website](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-large)

[Home](../README.md) · [Download ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip)

<a id="doctor-en"></a>
### Doctor · check one run

[Try the demo](https://codex-fit.aheadiguana64.chatgpt.site/#en-doctor-demo) → **Back to my data** → **Choose JSONL**. In the offline page, open Doctor. Use saved stdout from one codex exec --json run, UTF-8 up to 16 MiB. Checking a file uses no model calls. Starting a new Codex run uses your allowance. Keep raw exports outside the repository and private. Internal chat histories are unsupported.

From the Codex Fit directory, replace the example filename with your own export. Requires Node.js 20+.

```sh
node tools/compare.cjs --doctor run.jsonl
```

- Doctor suggests a single next step. Start with failed commands and missing evidence. A completed turn can include unsuccessful commands.
- Within one turn, Doctor checks simple reads with identical nonempty results. An unrelated action breaks the sequence. Three consecutive identical successful status checks suggest waiting outside the chat. Supported forms include basic git status, gh run view and gh pr checks.
- Large means strictly over 16 KiB of UTF-8 command output. The recorded text may already be truncated. Bytes and repeats cannot measure token savings.
- A dash or null means a reliable count is unavailable. Incomplete runs have no totals. Reports contain aggregate numbers and fixed labels, without commands, filenames or IDs. **Clear data** resets the view and leaves local files untouched.

<a id="stability-en"></a>
### Repeat variability and tokens per accepted result

In [Token usage](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage), expand **Repeat variability and tokens per accepted result**. Two runs of the same baseline search used 59,073 and 25,232 tokens. One comparison cannot establish savings.

```sh
node tools/compare.cjs docs/examples/usage/A.json docs/examples/usage/B.json --stability
```

Use at least two matched pairs per task. Keep version, model, effort and conditions fixed. Require two passing results, expected=on on each side, activation not_seen on A and seen on B. The example has one pair per task, so expect an insufficient warning. Raw CLI exports do not establish answer quality.

- Within-setting spread is (maximum / minimum − 1) × 100%. If the absolute aggregate change is within the greater spread, or the direction flips between runs, collect more evidence. This warning is a heuristic.
- Count tokens for every recorded attempt on each side, including rejected results, and divide by accepted outcomes. No successes, missing attempts, incomplete totals or ungraded completed runs leave this metric unknown. Review quality alongside it.

**One task, two pairs.** December 30, 2026, Windows, CLI 0.180.0-alpha.5.1, default model at low effort. A inspected 90 job records from the first attempts of [30 workflow runs](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml) through v2.5.0. B received four counts prepared locally using [Smart Wait](wait.md#english). This checks summary delivery and answer quality. It does not test independent diagnosis in B.

All four answers matched. Both A runs recovered after their first command failed in PowerShell ConstrainedLanguage mode. Totals include those retries. B received the actual counts, so the difference also reflects the environment and task preparation. Sixteen runs passed, seven had failures, seven showed only cancellations alongside successes. Three runs with failures also had cancellations. In order A1, B1, B2, A2 the totals were 71,335, 18,034, 18,034 and 73,912 tokens. Total input including cache plus output fell from 145,247 to 36,068 (−75.17%). Uncached input fell from 16,048 to 15,050 (−6.22%). The counts alone need no model. This test cannot predict costs or subscription savings.

**False success check.** After A/B we requested two more runs with a single PowerShell command under ConstrainedLanguage. Both commands exited with code 0. Neither `[0,0,0,0]` nor `[30,0,0,0]` matched the reference `[16,7,7,3]`. These attempts used 36,741 and 36,711 tokens. We report them separately because the instructions changed. Always grade the answer, even when the process succeeds.

### See how Codex performed

[Real A/B test](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-real) opens saved results on synthetic data without using your allowance. In `auto`, both sides received the same prompt and only B had the targeted skill available. In `named`, the prompt explicitly tells B which skill to read. Compare the modes separately.

**Why totals can differ.** The page counts every attempt, including rejected runs. The saved experiment shows comparable pairs above the chart. The [experiment report](benchmark.md#english) compares usage only for pairs with matching conditions, known input and output token counts and two passing checks. If the record doesn’t show B reading the skill, an otherwise valid pair stays in the report and gets flagged on the page.

[Repeat the experiment](benchmark.md#run-en) · The command shows a plan by default. Adding `--run` uses your Codex allowance.

### Try the fictional example

[Open the four-task example](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-demo). To work offline, extract the ZIP, open **Codex-Fit.html** and select **EN → Token usage → Try an example**.

1. **One task changes the result.** Four fictional tasks total 60,000 tokens before and 50,000 after, a 16.67% drop. The expected tool call is missing on task four. Across the three unflagged pairs, usage rises from 33,000 to 34,500 tokens (+4.55%). Investigate that fourth task before adopting the change.
2. Select **Back to my data**. Enter input and output tokens for A and B. Add cached input if known. Leave unknown fields blank. Alternatively choose two files, one saved UTF-8 `codex exec --json` stream per run, up to 16 MiB per file. Chat transcripts, internal session logs and cumulative snapshots are unsupported.
3. Expand **Verify conditions, outcome and tool use**. Keep the task, starting files, permissions, checks, client version, model and reasoning effort fixed. Change one setting. Record test outcomes separately. You can measure elapsed time in milliseconds if the same method was used for both runs.
4. For CLI files enter the exact MCP name, such as `fastsh/run`. Only a matching completed MCP item counts as observed. Failures are flagged separately. For skills and rules record your observation manually. A missing event cannot establish that the tool was disabled. Use a baseline without the tool and include a control task that should leave it unused in B.

**Read the report.** Fit sums `turn.completed.usage` values. Volume is `input_tokens + output_tokens`. Cached input, cache writes and reasoning are never added again. Uncached input is `input_tokens − cached_input_tokens`. Costs and subscription limits cannot be derived from this total. A negative percentage means B used less. A zero baseline, missing data or an incomplete run can leave a dash. Totals include flagged runs when counts are available. Review warnings before drawing conclusions.

**Check the direction.** Even a flat total can hide offsetting changes. Suppose two tasks each used 100 tokens in A and then used 50 and 150 in B. Removing the first task gives +50%, removing the second gives −50%. If a pair starts at zero, its counts still contribute to the total. Only that pair’s percentage is undefined unless the entire baseline is zero.

Completed tool items count once per ID within a turn. Repeat hints require the same recognized read command and identical nonempty output. Fit handles a subset of simple `cat`, `head`, `tail`, `sed -n` and `Get-Content` commands. Other actions reset the check. Reads inside MCP calls and complex shell commands are outside its scope.

**More than one task.** Copy [A.json](examples/usage/A.json) and [B.json](examples/usage/B.json). Edit the copies and select one on each side. Each file uses `format` equal to `codex-fit/1` and a `runs` list of 1–500 entries. A unique `task` string and positive integer `trial` match each pair regardless of list order. Match `version`, `model`, `effort` and `conditions` across a pair only when verified. The last field identifies everything held constant.

Use `quality` values `pass`, `fail` or `unknown`. Set `expected` to `on`, `off` or `unknown` for B on both sides. Record `activation` separately per run as `seen`, `not_seen`, `failed` or `unknown`. Default `status` is `ok`. Mark `partial`, `failed` or `missing` attempts explicitly. Leave out unknown metrics. Use only the pair key and status for a missing run. Record attempts missing from both files explicitly. The report shows a median and range for defined pair percentages and recalculates the total without each task, including all its trials.

**Privacy and export.** Only open trusted files. Keep logs local. The JSON report contains counts, flags and numbered tasks. Keep the two input summaries for future comparisons. Fit cannot reimport the exported report. Select **Clear data** when finished. Fit makes no model calls. Starting new Codex sessions may use your allowance.

For a terminal workflow use the [CLI examples](#cli) above with Node.js 20+. Exit 0 means the report was generated. Review `flags` and `rows`. Exit 2 indicates an input, format or argument error. See the [official CLI event guide](https://learn.chatgpt.com/docs/non-interactive-mode).

In the JSON report, `zero_base` flags a zero baseline, `conflicting` flags opposite changes across pairs and `sensitive` flags a change in direction after removing a task, including a shift to or from zero. Compare `change` and `influence` for the whole sample with `matchedChange` and `matchedInfluence` for unflagged pairs only. Those extra fields help diagnose partial data. The overall change stays unknown if any run is missing.

<a id="command-output-sizes"></a>
### Command output sizes

Use two saved UTF-8 `codex exec --json` streams, up to 16 MiB per file.

```sh
node tools/compare.cjs A.jsonl B.jsonl --output-stats
node tools/compare.cjs A.jsonl B.jsonl --mcp fastsh/run --output-stats
```

The flag adds `outputStats.a` and `outputStats.b` to the JSON report. Omitting it preserves the original format. Here is side A with two outputs of 4,000 and 20,000 bytes and one command with no recorded output.

```json
{"count":2,"totalBytes":24000,"over16KiB":1,"maxBytes":20000,"missing":1}
```

- `count` includes every text output, even an empty string. `missing` counts commands whose `aggregated_output` is absent or not a string.
- `totalBytes` and `maxBytes` give the sum and maximum of measured UTF-8 byte lengths. `over16KiB` counts outputs strictly larger than 16,384 bytes. A zero `count` means no measurements.
- Only `item.completed` events of type `command_execution` count, including commands with a nonzero exit code. Messages, intermediate output and MCP results are skipped. The `--mcp` flag still checks tool use separately.

Summaries, the demo, partial or failed runs and ambiguous call counts yield `null` for the affected side. Malformed JSON still causes an error. The analysis runs locally and exports no paths, commands or output text. The threshold is a review aid. The script never clips output or converts bytes to tokens.
