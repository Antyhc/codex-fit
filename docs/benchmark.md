<a id="ru"></a>
# Что показали 56 запусков Codex

**v1.8** · [Миллион строк, 600 файлов и индекс Git](large.md) · [Сравнить на сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-large)

[English](#english) · [Открыть графики](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-real) · [Повторить](#run-ru) · [Начать с одного запроса](../README.ru.md#start)

**Экономия токенов не подтвердилась.** Если задачу уже удобно решать, пропустите навык. Для повторяющейся работы выберите один, попробуйте его по имени и проверьте ответ. Одна установка ещё не гарантирует, что Codex прочитает инструкцию.

### Расход на сопоставимых задачах

В таблице только пары с одинаковыми условиями и двумя пройденными проверками. Токены суммируются по таким парам. Время — медиана запуска Codex на каждой стороне. Плюс означает рост.

| Эксперимент и данные | Пары | Токены A → B | Изменение | Ввод без кеша A → B | Секунды A → B |
|---|---:|---:|---:|---:|---:|
| [Подбор v1.6 → v1.7](../examples/ab/selection.json) | 8/8 | 112 348 → 113 721 | +1,22% | 43 152 → 47 085 | 4,79 → 4,87 |
| [Навык установлен](../examples/ab/auto.json) | 8/12 | 282 607 → 318 195 | +12,59% | 56 946 → 67 507 | 13,86 → 15,63 |
| [Вызвали по имени](../examples/ab/named.json) | 5/6 | 208 575 → 267 518 | +28,26% | 31 697 → 46 784 | 15,58 → 22,78 |
| [Перепроверка Git](../examples/ab/recheck.json) | 0/2 | — | — | — | — |

**Подбор.** Сравнили русский стартовый запрос и каталог [v1.6.0](https://github.com/Antyhc/codex-fit/tree/a506d778b0e5aec445537cedd916a4a2f2952dc3) с v1.7.0. В каждой из [восьми ситуаций](selection.md) дали модели описание вымышленного профиля и текст каталога. Обе версии верно выбрали следующий шаг 8 раз из 8, в том числе дважды пропустили дубли. v1.7 использовала больше токенов во всех восьми парах. Измеряли решение по ID, уточнение или отказ от лишней рекомендации. Доступ к GitHub, качество объяснений и установку этот тест не проверяет.

**Работа с навыками.** В A не было целевого навыка. В B во временный проект добавляли один английский `SKILL.md`. В `auto` запросы совпадали. В `named` к запросу B добавили имя навыка и просьбу прочитать файл. След чтения виден в 1 из 12 запусков B при автоматическом выборе и в 6 из 6 при явном. Засчитывали успешную команду, которая вывела имя, заголовок и первый шаг инструкции. Отсутствие такого следа не исключает другого способа загрузки. Увидеть текст и выполнить каждый шаг — разные проверки.

| Задача и эталон | Автовыбор | По имени |
|---|---:|---:|
| 3 200 строк JSONL, 7 ошибок с кодами и номерами строк, 1 испорченная запись | +12,99% · 4 пары | −8,52% · 2 пары |
| 123 строки с точным совпадением в 3 отслеживаемых файлах | +12,37% · 4 пары | +54,26% · 2 пары |
| Состав коммита, изменения вне него и пробел в строке 4 | 0 пар | +57,66% · 1 пара |

В двух парах с логами по имени направление менялось. Ввод без кеша суммарно вырос на 21,94%. При автоматическом выборе B тратил меньше только в 1 из 8 сопоставимых пар. Порядок тоже важен. В порядке AB разница составила +0,43%, в BA +23,74%. Для вызова по имени получилось +54,90% и +3,94%. Выборка мала, задачи короткие и повторяются. Переносить проценты на другие проекты или на все 27 навыков рано.

**Почему Git выпал из сравнения.** Первые две серии требовали точного JSON, неизменного проекта, отсутствия запрещённых действий и хотя бы одной команды с кодом 0. В `auto` прошли A 8/12 и B 11/12, в `named` — A 5/6 и B 6/6. Все шесть отклонённых запусков относятся к Git. `git diff --cached --check` может завершиться с ошибкой именно при обнаружении пробела. В этих запусках отдельный признак правильности JSON не сохранялся.

При перепроверке отдельно записали правильность ответа и разрешили код 2 с точной диагностикой Git. Все четыре ответа верны, три запуска не подтвердили команду по этим условиям. После двух таких запусков подряд тест остановился на второй из четырёх запланированных пар. Исходные оценки сохранены. По Git отдельно вывод об экономии не делаем.

**Общий расход.** Включая отклонённые запуски, подбор потребовал 226 069 токенов, автовыбор 843 640, явный вызов 541 202, перепроверка 114 417. Итого 1 725 328 за 56 запусков. Восьми подготовительным прогонам соответствуют ещё 335 184 токена, для одного дополнительного прогона счётчик утрачен. Подготовка в сравнение не входит. На сайте график показывает все попытки выбранной серии, выше него — сопоставимые пары. Лимит подписки и стоимость из этих чисел не следуют.

<a id="run-ru"></a>
### Как проверить результат

**Без вызова модели.** Из папки проекта выполните первую команду для любой из четырёх серий. Вторая команда необязательна, нужен Node.js 20+. На Windows вместо `python3` используйте `py -3`.

```sh
python3 -I -B scripts/ab_report.py examples/ab/auto.json fit-ab-report
node scripts/compare.cjs fit-ab-report/A.json fit-ab-report/B.json
```

В `summary.json` смотрите `all.valid_pairs`, `tasks` и `orders`. В веб-компараторе `matched` дополнительно требует отсутствия замечаний, включая пропущенные вызовы. Для проверки эффекта установки все успешные пары сохранены независимо от наблюдаемого чтения.

**Повторить с моделью.** Сначала посмотрите план. Потребуются Git, Python 3.11+, совместимый Codex CLI с действующим входом ChatGPT и чистая среда без тестируемых глобальных навыков. Для Windows нужен уже настроенный режим песочницы. Если CLI вне PATH, добавьте `--codex "путь к codex.exe"`. Используйте отдельную тестовую среду. В ней могут действовать общие правила машины.

```sh
python3 -I -B scripts/benchmark.py
python3 -I -B scripts/check_selection.py
```

Только `--run` запускает модель и расходует лимит. Выберите **одну** строку из [команд ниже](#commands). Для подбора укажите путь к распакованной [v1.6.0](https://github.com/Antyhc/codex-fit/archive/a506d778b0e5aec445537cedd916a4a2f2952dc3.zip). Каждой серии нужна новая папка. Если тест остановился, проверьте `rows.json`. Пары с незавершёнными запусками исключаются.

<a id="english"></a>
# What 56 real Codex sessions showed

**v1.8** · [A million lines, 600 files and the Git index](large.md#english) · [Compare on the website](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-large)

[Русский](#ru) · [View charts](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-real) · [Reproduce](#run-en) · [Start with one prompt](../README.md#start)

**We found no reliable token savings.** Keep a workflow that already works. For repetitive tasks, try one skill by name and check the result. Installing a skill alone does not guarantee that Codex reads its instructions.

### Comparable pairs

Both arms had to pass under matching conditions. Token counts are sums over those pairs. Time is the median per arm. Positive changes mean more tokens.

| Experiment and data | Pairs | Tokens A → B | Change | Uncached input A → B | Seconds A → B |
|---|---:|---:|---:|---:|---:|
| [Selection v1.6 → v1.7](../examples/ab/selection.json) | 8/8 | 112,348 → 113,721 | +1.22% | 43,152 → 47,085 | 4.79 → 4.87 |
| [Skill installed](../examples/ab/auto.json) | 8/12 | 282,607 → 318,195 | +12.59% | 56,946 → 67,507 | 13.86 → 15.63 |
| [Called by name](../examples/ab/named.json) | 5/6 | 208,575 → 267,518 | +28.26% | 31,697 → 46,784 | 15.58 → 22.78 |
| [Git follow-up](../examples/ab/recheck.json) | 0/2 | — | — | — | — |

**Selection.** We compared the Russian welcome prompt and catalog in [v1.6.0](https://github.com/Antyhc/codex-fit/tree/a506d778b0e5aec445537cedd916a4a2f2952dc3) and v1.7.0. Each of the [eight situations](selection.md#english) supplied a fictional profile and the catalog text. Both versions chose correctly 8/8 times, including two cases where an equivalent already existed. v1.7 used more tokens in all eight pairs. We scored the recommended ID, request for clarification or decision to skip. GitHub access, explanation quality and installation were outside this test.

**Using skills.** A had no target skill. B had one English `SKILL.md` in a temporary project. Requests were identical in `auto`. In `named`, B also received the skill name and a request to read its file. We observed a read in 1/12 automatic and 6/6 named B runs. Evidence required a successful command that printed the skill name, heading and first step. Other loading paths may be invisible. Reading the text does not establish that Codex followed every step.

| Task and answer key | Automatic | Named |
|---|---:|---:|
| 3,200 JSONL records, 7 errors with codes and lines, 1 malformed record | +12.99% · 4 pairs | −8.52% · 2 pairs |
| 123 exact matching lines in 3 tracked files | +12.37% · 4 pairs | +54.26% · 2 pairs |
| Staged files, excluded changes and whitespace on line 4 | 0 pairs | +57.66% · 1 pair |

Named log results went in opposite directions and uncached input rose 21.94% in total. Automatic B used fewer tokens in only 1/8 comparable pairs. The automatic change was +0.43% in AB order and +23.74% in BA order. Named changes were +54.90% and +3.94%. These small, repeated tasks cannot predict results for other projects or the full set of 27 skills.

**Git grading.** The original gate required exact JSON, an unchanged project, no forbidden actions and at least one command with exit code 0. Pass counts were A 8/12 and B 11/12 in `auto`, A 5/6 and B 6/6 in `named`. All six rejected runs involved Git. `git diff --cached --check` can exit nonzero when it correctly detects whitespace. The original runs did not retain a separate JSON match flag.

The follow-up recorded answer correctness independently and allowed code 2 with the exact Git diagnostic. All four answers were correct. Three lacked the required command evidence. Two consecutive failures stopped the run after two of four planned pairs. Original grades remain unchanged. No separate savings claim for Git.

**All attempts.** Selection used 226,069 tokens, automatic 843,640, named 541,202 and follow-up 114,417. That totals 1,725,328 across 56 sessions, including rejected runs. Eight setup runs used another 335,184 tokens. One more setup run lost its counters. Setup runs are excluded. The website charts all attempts in a series and shows comparable pairs above the chart. These counts do not measure subscription allowance or price.

<a id="run-en"></a>
### Reproduce the results

**Offline.** Run the first command in the repository with any of the four JSON files above. The second requires Node.js 20+ and is optional. On Windows replace `python3` with `py -3`.

```sh
python3 -I -B scripts/ab_report.py examples/ab/auto.json fit-ab-report
node scripts/compare.cjs fit-ab-report/A.json fit-ab-report/B.json
```

Check `all.valid_pairs`, `tasks` and `orders` in `summary.json`. The web comparator's `matched` is stricter, as it also excludes pairs flagged for missing activations. The installation comparison retains successful pairs regardless of observed reading.

**Real sessions.** Check the offline plan first. Use Git, Python 3.11+, a compatible Codex CLI signed in with ChatGPT and a clean environment without matching global skills. Windows needs a configured sandbox. If necessary, pass `--codex "path to codex.exe"`. Shared machine instructions may still apply.

```sh
python3 -I -B scripts/benchmark.py
python3 -I -B scripts/check_selection.py
```

Only `--run` starts sessions and consumes quota. Choose **one** command below. For selection, supply the path to an extracted [v1.6.0 archive](https://github.com/Antyhc/codex-fit/archive/a506d778b0e5aec445537cedd916a4a2f2952dc3.zip). Use a new directory each time. If a run stops, inspect `rows.json`. Incomplete pairs are excluded.

<a id="commands"></a>
### Запуск с моделью · Live commands

```sh
python3 -I -B scripts/check_selection.py --before ../codex-fit-1.6 --run fit-ab-selection
python3 -I -B scripts/benchmark.py --task logs --task search --task precommit --pairs 4 --gate strict --run fit-ab-auto
python3 -I -B scripts/benchmark.py --task logs --task search --task precommit --pairs 2 --mode named --gate strict --run fit-ab-named
python3 -I -B scripts/benchmark.py --task precommit --pairs 4 --gate evidence --run fit-ab-recheck
```

### Методика · Protocol

2026-12-29 · Windows · Codex CLI `0.180.0-alpha.5.1` · `gpt-6.3-astra` · `low` · [codex exec --json](https://developers.openai.com/codex/noninteractive/)

- [Тесты задач · Tasks](../scripts/benchmark.py) · [Подбор · Selection](../scripts/check_selection.py) · [Расчёт · Report](../scripts/ab_report.py)
- Временные репозитории и новые сессии, только чтение, без веб-поиска. Порядок AB и BA чередовали, кеш не сбрасывали. Длительность включает запуск CLI. Сохраняли счётчики и признаки проверок без сырых диалогов. Код завершения теста может быть ненулевым после сохранения последней пары.
- Fresh temporary repositories and sessions, read-only sandbox, web search disabled. Both AB and BA orders, no cache reset. Timings include CLI startup. Only counters and test metadata retained by the harness. A stop check can exit nonzero after saving the final pair.
- `turn.completed.usage` · `total = input_tokens + output_tokens` · `uncached = input_tokens − cached_input_tokens` · `Δ% = 100 × (B − A) / A`. Кеш и рассуждения уже учтены. Cached input and reasoning are already included.
