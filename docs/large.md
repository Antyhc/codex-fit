<a id="ru"></a>
# Нужен ли скрипт внутри Codex?

[English](#english) · [Сравнить на сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-large) · [Начать с одного запроса](../README.ru.md#start)

**Для начала достаточно обычного запроса.** Все 36 ответов Codex прошли проверку. С явной командой запуска скрипта поиск потребовал меньше токенов в обеих парах. На логах и Git обе пары обошлись дороже. Если нужны только числа, [запустите скрипт без модели](recipes.md#helpers). Прежде чем передавать сводку в чат, проверьте имена файлов и коды ошибок.

### Что стоила вся задача

Два повтора на задачу, во втором порядок обратный. Суммы токенов по парам. Плюс означает больший расход. Windows, Codex CLI `0.180.0-alpha.5.1`, `gpt-6.3-astra`, `low`, 29 декабря 2026 года.

| Задача | A · обычный Codex | B · навык 1.7 | C · новое описание | D · 1.8 с командой | D к A |
|---|---:|---:|---:|---:|---:|
| Миллион строк JSONL | 76 524 | 91 072 | 91 864 | 108 612 | +41,93% |
| Поиск в 600 файлах | 118 022 | 83 006 | 77 540 | 104 052 | −11,84% |
| Проверка перед коммитом | 50 616 | 64 296 | 50 916 | 110 280 | +117,88% |
| **Всего** | **245 162** | **238 374** | **220 320** | **322 944** | **+31,73%** |

**A и D.** Команд стало 18 вместо 10. Медиана времени с запуском CLI составила 19,47 и 17,78 с соответственно. Ввод без кеша сократился с 51 316 до 41 529. Общий расход вырос при обоих порядках запуска. Даже в поиске B израсходовал меньше D. В D изменили и навык, и запрос, поэтому вклад одного скрипта выделить нельзя.

**Что проверили.** В [24 сессиях](examples/ab/large.json) использовали новые временные проекты и одинаковые английские задания с точным форматом JSON. В A проверяемого навыка нет. В B доступен навык 1.7. В C изменили только его описание. В D рядом с навыком 1.8 лежит `summary.py`, а запрос прямо разрешает конкретную команду. Все шесть команд D вернули ожидаемую сводку. Самостоятельный выбор скрипта здесь не проверялся.

- **Лог** — 13 ошибок трёх типов, три повреждённые записи, слово ERROR в обычных сообщениях. Проверяли частоты и первые три номера строк.
- **Поиск** — 200 строк с точным совпадением в четырёх файлах C#, TypeScript и XML. Повтор в строке учитывался один раз. Вне папки и в новом файле были лишние совпадения.
- **Git** — часть правок одного файла в индексе, часть вне его. Требовалось найти новый файл и две строки с лишними пробелами. В пяти запусках подтверждением служил вывод проверки Git с обоими адресами при отсутствии успешной команды.

### Помогло ли описание?

В начальном списке этой версии CLI [локальная проверка](../scripts/check_descriptions.py) показала имена без описаний. В выводе команд виден текст навыка в **2/6** случаев B и **3/6** C. В [12 дополнительных сессиях](examples/ab/descriptions.json) включили описания только для тестовых процессов. Получили **5/6 и 6/6**, суммарно 294 204 и 327 685 токенов. При обратном порядке разница в расходе поменяла знак. Данных мало, преимущества новой формулировки не доказаны.

Считаем чтение подтверждённым, если успешная команда показала имя, заголовок и первый шаг. Другой способ чтения можно пропустить. Даже видимый текст не гарантирует выполнения инструкции. Первые 24 и последующие 12 сессий шли раздельно, кеш не сбрасывали.

**Учёт.** Ввод плюс вывод из `turn.completed.usage`, без повторного сложения кеша и рассуждений. Всего за 36 запусков **1 648 689** токенов, из них **1 371 971** кешированного ввода. Это счётчики CLI. По ним нельзя вычислить стоимость подписки. [56 запусков v1.7](benchmark.md) относятся к другим задачам.

[Как повторить](#repeat) · [Эталонные данные](../scripts/large_fixtures.py) · [Сценарий](../scripts/compare_large.py)

<a id="english"></a>
# Should you run a helper inside Codex?

[Русский](#ru) · [Interactive results](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-large) · [Start with one prompt](../README.md#start)

**Start with the standard prompt.** All 36 answers passed. Asking Codex to run a helper used fewer tokens in both search pairs and more in both pairs for logs and Git. For counts alone, [run the tool locally](recipes.en.md#helpers). Review filenames and error codes before sharing a summary.

### Whole-task usage

Two trials per task in opposite orders. Totals across pairs, with positive changes indicating higher usage. Windows, Codex CLI `0.180.0-alpha.5.1`, `gpt-6.3-astra`, `low`, December 29, 2026.

| Task | A · plain | B · 1.7 skill | C · description edit | D · 1.8 + command | D vs A |
|---|---:|---:|---:|---:|---:|
| One million JSONL lines | 76,524 | 91,072 | 91,864 | 108,612 | +41.93% |
| Search 600 files | 118,022 | 83,006 | 77,540 | 104,052 | −11.84% |
| Precommit | 50,616 | 64,296 | 50,916 | 110,280 | +117.88% |
| **Total** | **245,162** | **238,374** | **220,320** | **322,944** | **+31.73%** |

**A and D.** Commands increased from 10 to 18. Median seconds including CLI startup were 19.47 and 17.78. Uncached input fell from 51,316 to 41,529. Total usage increased in both orders. Even on search, B used fewer tokens than D. D changed both the skill and the prompt, so the helper’s individual effect is unknown.

**Design.** The [24 runs](examples/ab/large.json) used fresh temporary projects and English prompts with fixed JSON answers. A had no target skill. B had the 1.7 skill. C changed only its description. D had the 1.8 skill, a neighboring `summary.py` and an extra sentence approving its specific command. The command returned an exact summary in all six D runs. This tests explicit use. Automatic tool selection remains untested.

- **Logs** included 13 errors across three codes, three malformed records and harmless messages mentioning ERROR. We checked frequencies and the first three line numbers.
- **Search** had 200 matching lines in four C#, TypeScript and XML files. Duplicate matches within a line counted once. Untracked and out-of-scope matches were excluded.
- **Git** included partial staging, an untracked file and two trailing whitespace defects in the index. Five runs lacked a successful command but included both file and line locations in Git check output.

### Did descriptions help?

A [local check](../scripts/check_descriptions.py) showed names without descriptions in this CLI's initial list. Commands revealed skill text in **2/6** B runs and **3/6** C runs. In [12 additional sessions](examples/ab/descriptions.json) we enabled descriptions for the test processes only. We observed **5/6 and 6/6**, with 294,204 and 327,685 tokens respectively. The direction of the token difference changed with order. The sample is too small to establish a benefit.

We look for the skill name, heading and first step in successful command output. Other reads can go undetected. Reading a skill does not establish compliance. The 24 and 12 sessions ran in separate batches without clearing caches.

**Accounting.** Input plus output from `turn.completed.usage` with no extra charge in the sum for cached input or reasoning. The 36 runs used **1,648,689** tokens including **1,371,971** cached input tokens. These counts cannot establish subscription cost. The [56 runs in v1.7](benchmark.md#english) used different tasks.

<a id="repeat"></a>
## Как повторить · Reproduce

**Без модели · No model calls.** В распакованной копии выполните нужную строку. Run one command from the extracted repository. Windows PowerShell · use `py -3` in place of `python3`.

```sh
python3 -I -B scripts/large_report.py docs/examples/ab/large.json
python3 -I -B scripts/large_report.py docs/examples/ab/descriptions.json --descriptions
python3 -I -B docs/examples/measure_helpers.py logs
python3 -I -B docs/examples/measure_helpers.py search
python3 -I -B docs/examples/measure_helpers.py precommit
```

Скрипты на Linux за один прогон вернули 180, 148 и 176 байт JSON за 3 144, 119 и 56 мс. Это размер сводки без перевода строки. Команды создают временные тестовые проекты. Нужен Git.

One direct Linux run per helper produced 180, 148 and 176 JSON bytes in 3,144, 119 and 56 ms respectively. Sizes exclude the final newline. The examples create temporary fixtures and require Git.

**Проверка видимости без модели · Inspect the initial list without model calls.** Requires a compatible Codex CLI. Параметр `features.omit_skill_descriptions=false` действует только в тестовом процессе.

```sh
python3 -I -B scripts/check_descriptions.py --check
```

**Только для повторного эксперимента.** Нужны Python 3.11+, Git, совместимый Codex CLI с входом через ChatGPT, чистый тестовый профиль и распакованная [версия 1.7](https://github.com/Antyhc/codex-fit/archive/347dae4097b3da157785a341b41cf7368b3bad54.zip) в соседней папке `codex-fit-1.7`. Проверьте код. Уберите `--run` и имя папки для просмотра плана. С этим флагом строки расходуют лимит на 24 и 12 сессий соответственно.

**Optional live runs use your Codex quota.** Review [the runner](../scripts/compare_large.py) and [fixtures](../scripts/large_fixtures.py) first. Use Python 3.11+, Git, a compatible CLI with ChatGPT login, a clean test profile and the extracted 1.7 archive above in `../codex-fit-1.7`. Without `--run FOLDER` each command shows only a plan. With it, expect 24 and 12 sessions respectively. Each requires a new output folder.

```sh
python3 -I -B scripts/compare_large.py --before ../codex-fit-1.7 --task logs --task search --task precommit --repeats 2 --run fit-ab-large
python3 -I -B scripts/compare_large.py --before ../codex-fit-1.7 --task logs --task search --task precommit --repeats 2 --descriptions --run fit-ab-visible
```

Временные сессии запускаются с `--ignore-user-config`, `--ephemeral` и `-s read-only`. В Windows берётся текущий режим песочницы. В каждой новой папке остаётся `rows.json`. Для пересчёта подставьте его в первую или вторую команду выше.

Each ephemeral run uses the read-only sandbox, keeps the configured Windows sandbox mode and disables web search. The runner compares file and index hashes and stores counters and verification flags in `rows.json`. Supply that file to the corresponding report command above. Compare only complete pairs with matching conditions and verified answers.
