<a id="ru"></a>
# Сколько текста попадёт в чат

**v1.8** · [Миллион строк, 600 файлов и индекс Git](large.md) · [Сравнить на сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-large)

[English](#english) · [На главную](../README.ru.md) · [Как повторить](#repeat-ru)

Здесь измерен размер текста до и после обработки. Чтобы узнать, сколько токенов ушло на всю задачу с учётом инструкций и команд, откройте [замеры в Codex CLI](benchmark.md) или [результаты на сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-real).

**До обработки** · 10 000 строк тестового лога, 139 006 токенов.

**После обработки** · 35 токенов. Вот вся сводка из [примера](examples/benefits.py).

> `3 errors. E_IO x2 at 1, 5000. E_Карта x1 at 10000. 0 omitted, 0 unparsed.`

Две ошибки `E_IO` находятся в строках 1 и 5 000, третья — в строке 10 000. Можно сразу открыть нужные места.

## Шесть замеров на тестовых данных

| Задача | Токены до → после | Исходный текст, байт | Сводка, байт |
|---|---:|---:|---:|
| [Разбор лога](../recipes/logs.md) | 139 006 → 35 | 316 779 | 79 |
| [Поиск в коде](../recipes/search.md) | 2 033 → 30 | 6 223 | 107 |
| [Проверка перед коммитом](../recipes/precommit.md) | 1 563 → 32 | 4 390 | 129 |
| [Разбор PR](../recipes/diff.md) | 1 416 → 37 | 3 984 | 128 |
| [Сбои тестов](../recipes/failed.md) | 1 387 → 48 | 4 172 | 158 |
| [Покрытие правки](../recipes/report.md) | 830 → 32 | 1 298 | 103 |

**Что осталось в сводке**

- **Лог.** Оба кода, число ошибок и номера строк. Все 10 000 записей JSONL разобраны.
- **Поиск.** Все 102 совпадения `retry_limit` из `git grep -n -F` сгруппированы по двум файлам. В `src/retry.py:1–2` заданы границы, в `tests/test_retry.py:4–103` проверяются 100 значений.
- **Коммит.** По `git status --short` и `git diff --cached` видно, что в коммит попадут два файла. `notes.txt` останется за его пределами. В `tests/test_retry.py:42` лишний пробел. Секреты не проверялись.
- **PR.** В `src/retry.py:2` лимит повторов вырос с 5 до 10. Изменились 44 проверки для входных значений от 6 до 49. Тесты не запускались. Стоит проверить, хватит ли времени на дополнительные попытки.
- **Тесты.** В примере отчёта JUnit из 100 тестов 90 прошли, 2 пропущены. У 6 тестов при подготовке не нашёлся `rates.csv`. В двух других ожидали 3, получили 5. Сначала проверьте наличие файла.
- **Покрытие.** Из пяти изменённых строк, для которых есть данные, тесты выполнили три. Пропущены строки 22 и 24 в `src/cart.py`. По `src/rules.py:8` данных нет. Комментарий в строке 19 не учитывался.

> [!NOTE]
> **Считаем только токены двух текстов** в кодировке `o200k_base`. Скрипт не вызывает модель, не учитывает инструкции навыка и не измеряет общий расход чата. Сокращайте вывод до передачи модели. Если Codex и так фильтрует данные локально, разницы может не быть. [Сравнить два запуска на своей задаче](usage.md)

<a id="repeat-ru"></a>
## Как повторить

В корне репозитория запустите команду с Python 3.10+ и Git. На Windows замените `python3` на `py -3`.

```sh
python3 -I -B docs/examples/benefits.py
```

Скрипт работает без сети во временном репозитории. Он сверяет номера строк в логе, все совпадения поиска и результат `git diff --cached --check`. В [демо на 59 байт](examples/log_demo.py) идентификаторы записей идут общим списком. Здесь видно, где встретился каждый код.

В примере PR скрипт меняет лимит в копии файла и проверяет каждую изменённую строку с ожидаемым результатом в `git diff`. Два других примера независимы от PR. Скрипт сверяет суммы по группам с итогами вымышленного отчёта JUnit и сопоставляет изменённые строки с данными покрытия в тестовом JSON. Сетевые запросы и запуск тестов проекта не нужны.

В обеих версиях страницы измерены одни и те же англоязычные сводки из поля `summary`. Считаем байты UTF-8 с переводами строк LF, включая последний. JSON с результатами измерений в расчёт не входит.

<details>
<summary>Как проверить число токенов</summary>

Для этой проверки использованы Node.js 24 и пакет `tiktoken@1.0.22` из npm. Они не нужны для самих навыков. Если хотите повторить замер, подготовьте отдельную копию проекта с этим пакетом и выполните в ней команду.

```sh
python3 -I -B docs/examples/benefits.py --include-text | node -e "const t = require('tiktoken').get_encoding('o200k_base'); const data = JSON.parse(require('node:fs').readFileSync(0,'utf8')); for (const [k,v] of Object.entries(data)) console.log(k, t.encode(v.text).length, t.encode(v.summary+'\n').length); t.free()"
```

Флаг `--include-text` добавляет полные вымышленные данные в поле `text`. Считаем отдельно `text` и `summary` с добавленным LF. Поле `reduction_pct` показывает сокращение в байтах.

</details>

<a id="english"></a>
# How much text goes into chat?

**v1.8** · [A million lines, 600 files and the Git index](large.md#english) · [Compare on the website](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-large)

[Русский](#ru) · [Back to the README](../README.md) · [Reproduce the results](#repeat-en)

This page measures text size before and after processing. For whole-task usage, including instructions and command output, see the [Codex CLI measurements](benchmark.md#english) or [explore the results](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-real).

**Before** · 10,000 synthetic log lines, 139,006 tokens.

**After** · 35 tokens. Here’s the complete summary from the [example](examples/benefits.py).

> `3 errors. E_IO x2 at 1, 5000. E_Карта x1 at 10000. 0 omitted, 0 unparsed.`

The two `E_IO` errors are on lines 1 and 5,000. The third error is on line 10,000. You can jump straight to any of them.

## Six measurements on synthetic data

| Task | Tokens before → after | Full text in bytes | Summary in bytes |
|---|---:|---:|---:|
| [Analyze logs](../skills/codex-fit-analyze-logs/SKILL.md) | 139,006 → 35 | 316,779 | 79 |
| [Search code](../skills/codex-fit-search-code/SKILL.md) | 2,033 → 30 | 6,223 | 107 |
| [Check a commit](../skills/codex-fit-precommit/SKILL.md) | 1,563 → 32 | 4,390 | 129 |
| [Explain a PR](../skills/codex-fit-explain-diff/SKILL.md) | 1,416 → 37 | 3,984 | 128 |
| [Test failures](../skills/codex-fit-triage-test-failures/SKILL.md) | 1,387 → 48 | 4,172 | 158 |
| [Changed-line coverage](../skills/codex-fit-read-coverage-report/SKILL.md) | 830 → 32 | 1,298 | 103 |

**What the summaries keep**

- **Log.** Both error codes, counts and line numbers. All 10,000 JSONL records parsed successfully.
- **Search.** All 102 matches for `retry_limit` from `git grep -n -F` fall into two files. Lines 1–2 in `src/retry.py` define the bounds. Lines 4–103 in `tests/test_retry.py` check 100 values.
- **Commit.** The summary of `git status --short` and `git diff --cached` identifies two staged files, an untracked `notes.txt` and a trailing space at `tests/test_retry.py:42`. Secrets were not checked.
- **PR.** Line 2 of `src/retry.py` raises the retry cap from 5 to 10. This changes 44 assertions for inputs 6–49. Tests were not run. Check whether the extra retries fit the time budget.
- **Tests.** Of 100 cases in the sample JUnit report, 90 passed and 2 were skipped. Six had setup errors because `rates.csv` was missing. Two expected 3 and got 5. Check the fixture first.
- **Coverage.** Tests ran three of the five changed lines with known coverage. Lines 22 and 24 in `src/cart.py` were missed. The report has no data for `src/rules.py:8`. The comment on line 19 is excluded.

> [!NOTE]
> **These are text sizes in `o200k_base` tokens.** The script makes no model calls. It excludes skill instructions and does not measure total chat usage. Filter output before it reaches the model. Codex may already do this for your task. [Compare two runs on your own task](usage.md#english)

<a id="repeat-en"></a>
## Reproduce the results

Run this from the repository root with Python 3.10+ and Git. On Windows, replace `python3` with `py -3`.

```sh
python3 -I -B docs/examples/benefits.py
```

The script runs offline in a temporary repository. It checks the log locations, all search results and the output of `git diff --cached --check`. The [59-byte demo](examples/log_demo.py) lists the record IDs together. Here each error code has its own line numbers.

The PR example changes the cap in a file copy and checks every changed assertion in `git diff`. The two report examples are independent of this PR. The script reconciles grouped failures with the totals in synthetic JUnit XML and compares changed lines with a synthetic JSON coverage report. Neither example runs your project's tests.

Both tables use the same English text from the `summary` fields. Sizes count UTF-8 bytes with LF line endings, including the final LF. The JSON wrapper and measurements are excluded.

<details>
<summary>Reproduce the token counts</summary>

The token check used Node.js 24 and the npm package `tiktoken@1.0.22`. The skills themselves need neither. To repeat the measurement, run this command in a disposable copy of the project with that package installed.

```sh
python3 -I -B docs/examples/benefits.py --include-text | node -e "const t = require('tiktoken').get_encoding('o200k_base'); const data = JSON.parse(require('node:fs').readFileSync(0,'utf8')); for (const [k,v] of Object.entries(data)) console.log(k, t.encode(v.text).length, t.encode(v.summary+'\n').length); t.free()"
```

The `--include-text` flag adds the full synthetic input in `text`. The command counts `text` and `summary` plus a final LF separately. The `reduction_pct` field measures the reduction in bytes.

</details>
