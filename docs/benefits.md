<a id="ru"></a>
# Что останется в чате

[English](#english) · [На главную](../README.ru.md)

Для 10 000 строк лога получаем **139 006 токенов**, для сводки с кодами ошибок и номерами строк — **35**. Это токены двух текстов в кодировке `o200k_base`. Общий расход чата не измерялся.

| Задача | Полный текст, байт | Сводка, байт | Токены до → после | Что удалось проверить |
|---|---:|---:|---:|---|
| [Логи](../recipes/logs.md) · весь JSONL | 316 779 | 79 | 139 006 → 35 | `E_IO` в строках 1 и 5 000, `E_Карта` в строке 10 000. Пропусков нет. |
| [Поиск](../recipes/search.md) · все строки из `git grep -n -F` | 6 223 | 107 | 2 033 → 30 | 102 строки с `retry_limit`. В `src/retry.py:1–2` задаются границы, в `tests/test_retry.py:4–103` записаны проверки для 100 значений. |
| [Перед коммитом](../recipes/precommit.md) · `git status --short` и полный `git diff --cached` | 4 390 | 129 | 1 563 → 32 | В индексе два файла. `notes.txt` вне индекса. В `tests/test_retry.py:42` лишний пробел. Секреты не проверялись. |

[Скрипт](../examples/benefits.py) генерирует вымышленные данные и формирует сводки по образцу навыков. Он сверяет строки лога, все совпадения поиска и вывод `git diff --cached --check`. В [прежнем примере](../examples/log_demo.py) сводка занимает 59 байт. Здесь в ней также видны строки для каждого кода и число пропусков.

**Как повторить замер в байтах.** Из корня репозитория запустите команду с Python 3.10+ и Git. На Windows замените `python3` на `py -3`.

```sh
python3 -I -B examples/benefits.py
```

Команда работает без сети во временном репозитории. Размеры относятся к тексту в UTF-8 с переводами строк LF, включая последний. Обе таблицы используют одни и те же англоязычные сводки из поля `summary`. JSON с самими измерениями в расчёт не входит.

<details>
<summary>Как проверить число токенов</summary>

Для этой проверки использованы Node.js 24 и пакет `tiktoken@1.0.22` из npm. Они не нужны для самих навыков. Если хотите повторить замер, подготовьте отдельную копию проекта с этим пакетом и выполните в ней команду.

```sh
python3 -I -B examples/benefits.py --include-text | node -e "const t = require('tiktoken').get_encoding('o200k_base'); const data = JSON.parse(require('node:fs').readFileSync(0,'utf8')); for (const [k,v] of Object.entries(data)) console.log(k, t.encode(v.text).length, t.encode(v.summary+'\n').length); t.free()"
```

Флаг `--include-text` добавляет полные вымышленные данные в поле `text`. Считаем отдельно `text` и `summary` с добавленным LF. Поле `reduction_pct` показывает сокращение в байтах.

</details>

**Когда это помогает.** Сокращайте данные локально до передачи модели. Если полные результаты уже попали в контекст, короткий ответ не уменьшит потраченный ввод. Codex может сам отфильтровать вывод и без навыка. Скрипт не вызывает модель и не учитывает текст навыка. Для оценки токенов [сравните два запуска на своей задаче](usage.md).

<a id="english"></a>
# What goes into chat

[Русский](#ru) · [Back to the README](../README.md)

A 10,000-line log takes **139,006 tokens**. A summary with every error code and line number takes **35**. These counts use `o200k_base` for the two texts. Total chat usage was not measured.

| Task | Full text in bytes | Summary in bytes | Tokens before → after | What the summary preserves |
|---|---:|---:|---:|---|
| [Logs](../recipes/logs.en.md) · full JSONL | 316,779 | 79 | 139,006 → 35 | `E_IO` on lines 1 and 5,000, `E_Карта` on line 10,000. No skips. |
| [Search](../recipes/search.en.md) · all `git grep -n -F` results | 6,223 | 107 | 2,033 → 30 | 102 lines match `retry_limit`. The bounds appear at `src/retry.py:1–2`. Lines 4–103 of `tests/test_retry.py` check 100 inputs. |
| [Precommit](../recipes/precommit.en.md) · `git status --short` and full `git diff --cached` | 4,390 | 129 | 1,563 → 32 | Two files staged. `notes.txt` is untracked. Trailing space at `tests/test_retry.py:42`. Secrets were not checked. |

The [script](../examples/benefits.py) generates synthetic data and builds sample summaries following the recipes. It verifies log locations, every search result and the output of `git diff --cached --check`. The log summary maps lines to codes, which makes it longer than the [59-byte example](../examples/log_demo.py).

**Reproduce the byte counts.** Run this from the repository root with Python 3.10+ and Git. On Windows, replace `python3` with `py -3`.

```sh
python3 -I -B examples/benefits.py
```

The script runs offline in a temporary repository. Sizes count UTF-8 bytes with LF line endings, including the final LF. Both tables use the same English text from the `summary` fields. The JSON wrapper and measurements are excluded.

<details>
<summary>Reproduce the token counts</summary>

The token check used Node.js 24 and the npm package `tiktoken@1.0.22`. The skills themselves need neither. To repeat the measurement, run this command in a disposable copy of the project with that package installed.

```sh
python3 -I -B examples/benefits.py --include-text | node -e "const t = require('tiktoken').get_encoding('o200k_base'); const data = JSON.parse(require('node:fs').readFileSync(0,'utf8')); for (const [k,v] of Object.entries(data)) console.log(k, t.encode(v.text).length, t.encode(v.summary+'\n').length); t.free()"
```

The `--include-text` flag adds the full synthetic input in `text`. The command counts `text` and `summary` plus a final LF separately. The `reduction_pct` field measures the reduction in bytes.

</details>

**When it helps.** Filter locally before the model sees the results. A short reply cannot recover input tokens already spent on a full dump. Codex can filter output without a skill too. The script makes no model calls and excludes the skill instructions. To measure tokens, [compare two runs on your own task](usage.md#english).
