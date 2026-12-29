<a id="ru"></a>
# Сколько текста попадёт в чат

[English](#english) · [На главную](../README.ru.md) · [Как повторить](#repeat-ru)

**До обработки** · 10 000 строк тестового лога, 139 006 токенов.

**После обработки** · 35 токенов. Вот вся сводка из [примера](../examples/benefits.py).

> `3 errors. E_IO x2 at 1, 5000. E_Карта x1 at 10000. 0 omitted, 0 unparsed.`

Две ошибки `E_IO` находятся в строках 1 и 5 000, третья — в строке 10 000. Можно сразу открыть нужные места.

## Три замера на тестовых данных

| Задача | Токены до → после | Исходный текст, байт | Сводка, байт |
|---|---:|---:|---:|
| [Разбор лога](../recipes/logs.md) | 139 006 → 35 | 316 779 | 79 |
| [Поиск в коде](../recipes/search.md) | 2 033 → 30 | 6 223 | 107 |
| [Проверка перед коммитом](../recipes/precommit.md) | 1 563 → 32 | 4 390 | 129 |

**Что осталось в сводке**

- **Лог.** Оба кода, число ошибок и номера строк. Все 10 000 записей JSONL разобраны.
- **Поиск.** Все 102 совпадения `retry_limit` из `git grep -n -F` сгруппированы по двум файлам. В `src/retry.py:1–2` заданы границы, в `tests/test_retry.py:4–103` проверяются 100 значений.
- **Коммит.** По `git status --short` и `git diff --cached` видно, что в коммит попадут два файла. `notes.txt` останется за его пределами. В `tests/test_retry.py:42` лишний пробел. Секреты не проверялись.

> [!NOTE]
> **Считаем только токены двух текстов** в кодировке `o200k_base`. Скрипт не вызывает модель, не учитывает инструкции навыка и не измеряет общий расход чата. Сокращайте вывод до передачи модели. Если Codex и так фильтрует данные локально, разницы может не быть. [Сравнить два запуска на своей задаче](usage.md)

<a id="repeat-ru"></a>
## Как повторить

В корне репозитория запустите команду с Python 3.10+ и Git. На Windows замените `python3` на `py -3`.

```sh
python3 -I -B examples/benefits.py
```

Скрипт работает без сети во временном репозитории. Он сверяет номера строк в логе, все совпадения поиска и результат `git diff --cached --check`. В [демо на 59 байт](../examples/log_demo.py) идентификаторы записей идут общим списком. Здесь видно, где встретился каждый код.

В обеих версиях страницы измерены одни и те же англоязычные сводки из поля `summary`. Считаем байты UTF-8 с переводами строк LF, включая последний. JSON с результатами измерений в расчёт не входит.

<details>
<summary>Как проверить число токенов</summary>

Для этой проверки использованы Node.js 24 и пакет `tiktoken@1.0.22` из npm. Они не нужны для самих навыков. Если хотите повторить замер, подготовьте отдельную копию проекта с этим пакетом и выполните в ней команду.

```sh
python3 -I -B examples/benefits.py --include-text | node -e "const t = require('tiktoken').get_encoding('o200k_base'); const data = JSON.parse(require('node:fs').readFileSync(0,'utf8')); for (const [k,v] of Object.entries(data)) console.log(k, t.encode(v.text).length, t.encode(v.summary+'\n').length); t.free()"
```

Флаг `--include-text` добавляет полные вымышленные данные в поле `text`. Считаем отдельно `text` и `summary` с добавленным LF. Поле `reduction_pct` показывает сокращение в байтах.

</details>

<a id="english"></a>
# How much text goes into chat?

[Русский](#ru) · [Back to the README](../README.md) · [Reproduce the results](#repeat-en)

**Before** · 10,000 synthetic log lines, 139,006 tokens.

**After** · 35 tokens. Here’s the complete summary from the [example](../examples/benefits.py).

> `3 errors. E_IO x2 at 1, 5000. E_Карта x1 at 10000. 0 omitted, 0 unparsed.`

The two `E_IO` errors are on lines 1 and 5,000. The third error is on line 10,000. You can jump straight to any of them.

## Three measurements on synthetic data

| Task | Tokens before → after | Full text in bytes | Summary in bytes |
|---|---:|---:|---:|
| [Analyze logs](../recipes/logs.en.md) | 139,006 → 35 | 316,779 | 79 |
| [Search code](../recipes/search.en.md) | 2,033 → 30 | 6,223 | 107 |
| [Check a commit](../recipes/precommit.en.md) | 1,563 → 32 | 4,390 | 129 |

**What the summaries keep**

- **Log.** Both error codes, counts and line numbers. All 10,000 JSONL records parsed successfully.
- **Search.** All 102 matches for `retry_limit` from `git grep -n -F` fall into two files. Lines 1–2 in `src/retry.py` define the bounds. Lines 4–103 in `tests/test_retry.py` check 100 values.
- **Commit.** The summary of `git status --short` and `git diff --cached` identifies two staged files, an untracked `notes.txt` and a trailing space at `tests/test_retry.py:42`. Secrets were not checked.

> [!NOTE]
> **These are text sizes in `o200k_base` tokens.** The script makes no model calls. It excludes skill instructions and does not measure total chat usage. Filter output before it reaches the model. Codex may already do this for your task. [Compare two runs on your own task](usage.md#english)

<a id="repeat-en"></a>
## Reproduce the results

Run this from the repository root with Python 3.10+ and Git. On Windows, replace `python3` with `py -3`.

```sh
python3 -I -B examples/benefits.py
```

The script runs offline in a temporary repository. It checks the log locations, all search results and the output of `git diff --cached --check`. The [59-byte demo](../examples/log_demo.py) lists the record IDs together. Here each error code has its own line numbers.

Both tables use the same English text from the `summary` fields. Sizes count UTF-8 bytes with LF line endings, including the final LF. The JSON wrapper and measurements are excluded.

<details>
<summary>Reproduce the token counts</summary>

The token check used Node.js 24 and the npm package `tiktoken@1.0.22`. The skills themselves need neither. To repeat the measurement, run this command in a disposable copy of the project with that package installed.

```sh
python3 -I -B examples/benefits.py --include-text | node -e "const t = require('tiktoken').get_encoding('o200k_base'); const data = JSON.parse(require('node:fs').readFileSync(0,'utf8')); for (const [k,v] of Object.entries(data)) console.log(k, t.encode(v.text).length, t.encode(v.summary+'\n').length); t.free()"
```

The `--include-text` flag adds the full synthetic input in `text`. The command counts `text` and `summary` plus a final LF separately. The `reduction_pct` field measures the reduction in bytes.

</details>
