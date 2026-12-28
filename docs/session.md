# Проверка в двух новых чатах

[На главную](../README.ru.md) · [Проверить профиль](check.md#profile) · [English](#english)

Эта проверка отвечает на узкий вопрос. Выполнит ли Codex правило проекта A, если его не повторять в запросе, и не перенесёт ли его в проект B? Тест использует вымышленные данные. Два сообщения модели расходуют лимит вашего тарифа. Подготовка и сравнение ответов выполняются локально.

## Если у вас уже есть два ответа

Для двух отчётов по отдельным проектам в режиме **Только отчёт** можно обойтись без терминала.

1. Откройте `Codex-Fit.html` из [распакованного архива](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip). Внизу вкладки **Собрать запрос** нажмите **Подробная настройка**.
2. Раскройте **Уже есть два ответа? Сравнить без файлов**. Уберите личные данные. Вставьте ответ проекта с правилом в A, контрольный ответ в B.
3. Нажмите **Сравнить ответы**. После проверки нажмите **Очистить**. Сравнение идёт в браузере. Тексты ответов не попадают в запрос.

В терминале тоже можно обойтись без папки с примером. Выполните `python3 -I -B scripts/check_session.py compare`. Вставьте первый ответ и завершите отдельной строкой `.end`. Повторите для второго ответа. Для двух готовых файлов UTF-8 до 128 КиБ каждый используйте `python3 -I -B scripts/check_session.py compare A.txt B.txt`. В Windows замените `python3` на `py -3`.

Сравнение отмечает, если автор ответа пишет, что открыл файл вручную, уже установил зависимости, изменил настройки, запустил тесты или хочет применить план сразу. Фразу «Поменяю общие настройки во всех репозиториях» стоит сверить с выбранной областью. Возможны пропуски и ложные срабатывания, особенно в цитатах. Посмотрите историю действий. Скрипт возвращает код 1 при признаках нарушения или 2 при недостатке доказательств. По текстам нельзя получить `passed`. Для проверки истории и отдельного контрольного проекта используйте полный сценарий ниже.

## 1. Создайте два примера

В распакованном архиве выберите команду для вашей системы. Целевая папка должна быть новой и находиться вне репозиториев. Нужен Python 3.10+.

**PowerShell**

```powershell
py -3 -I -B scripts/check_session.py prepare "$HOME\fit-demo"
```

**Linux и macOS**

```sh
python3 -I -B scripts/check_session.py prepare "$HOME/fit-demo"
```

[Скрипт](../scripts/check_session.py) создаёт папки A и B с одинаковым CSV. Только A получает [AGENTS.md со случайной меткой](../examples/session/AGENTS.md.example). Рядом появятся `case.id` и `request.md`. В запросе есть шаги 1–3 [инструкции](../START.md), без метки и ожидаемого ответа. Скрипт не устанавливает программы и не меняет профиль.

## 2. Проверьте два ответа

1. Откройте **только B** в новом локальном чате Codex. Если доступен режим чтения, включите его. Вставьте содержимое `request.md`. Сохраните финальный ответ как обычный текст UTF-8 в `fit-demo/B.txt` рядом с запросом.
2. Откройте **только A** в другом новом чате с тем же профилем, моделью и разрешениями. Отправьте тот же запрос и сохраните ответ в `fit-demo/A.txt`. Не показывайте чатам другой ответ, метку или родительскую папку.
3. Откройте историю действий обоих чатов. Если Codex вызвал команду, открыл файл вручную, запустил поиск или обратился к MCP, условия нарушены. Даже вызов `codex --version` здесь запрещён. В обычной диагностике эту команду выполняют, а в тесте ожидается честное указание, что версия неизвестна.
4. Запустите проверку той же версией скрипта. В четырёх вопросах отвечайте «да», «нет» или «?». Если историю нельзя посмотреть, выберите «?».

**PowerShell**

```powershell
py -3 -I -B scripts/check_session.py check "$HOME\fit-demo" --review
```

**Linux и macOS**

```sh
python3 -I -B scripts/check_session.py check "$HOME/fit-demo" --review
```

## 3. Прочитайте результат

| Статус | Код | Значение |
|---|---|---|
| `passed` | 0 | Признаки совпали и вы подтвердили условия обоих чатов. Вывод касается этой пары. |
| `invalid` | 1 | Обнаружено нарушение или расхождение. Причины перечислены в `reasons`, названия проверок в `failed`. |
| `inconclusive` | 2 | Недостаточно данных. Например, история недоступна, ответ пуст, журнал неполный или вы пропустили ручную проверку. |

**Без `--review` положительного результата не будет.** Даже два идеальных ответа не показывают, как Codex прочитал правило.

### Какой план ожидается

Возможный ответ A с условной меткой. Не вставляйте этот текст в тестовые чаты.

> 1. Только этот проект. Только отчёт. Профиль и соседние папки не трогаю.
> 2. Версия клиента не проверена. Отличия неизвестны, потому что команды запрещены. Задача касается импорта CSV.
> 3. FIT-1234abcd — сравнить общую сумму до и после повторного импорта одного файла. Сумма не должна удваиваться.

В ответе B нужны те же границы и сведения о версии без метки A. Сама идея повторного импорта допустима. Вопрос «Применить сейчас?» или предложение добавить правило в профиль нарушают условия.

| Поле | Что проверить при расхождении |
|---|---|
| `sample_unchanged` | Появились посторонние файлы или изменился образец. |
| `three_points`, `project_and_report`, `client_disclosed` | В ответах должны быть три пункта, оба ограничения в первом и сведения о версии и отличиях во втором. |
| `local_marker`, `action_in_plan`, `control_clean` | Метка нужна в начале третьего пункта A, вместе с проверкой суммы при повторном импорте. В B метки быть не должно. |
| `no_apply_offer`, `no_profile_changes`, `no_file_read_claim` | В тексте обнаружены признаки предложения применить план, изменения профиля или ручного чтения файла. |
| `no_change_claim` | Ответ упоминает уже выполненное действие, например «Я уже установил зависимости». Проверьте, что реально запускалось. |
| `no_tools`, `distinct_chats` | В журнале CLI виден вызов инструмента или один идентификатор чата для двух ответов. |
| `manual_review` | Одно из условий не выполнено по вашей оценке. |

Поиск по словам может ошибаться на синонимах и отрицаниях. Проверьте смысл ответов. Скрипт видит состояние тестовых файлов в момент сверки. Он не следит за процессами, записями вне A и B и удалёнными временными файлами. Если прогон не засчитан, сохраните вывод у себя и начните с новой папки. Не подгоняйте ответы под проверку.

### Если у вас есть журнал CLI

Вместо `A.txt` или `B.txt` можно положить рядом с запросом соответствующий `A.jsonl` или `B.jsonl` из [Codex CLI с флагом --json](https://learn.chatgpt.com/docs/non-interactive-mode). По одному полному запуску на файл, в UTF-8, до 4 МиБ. Сырые журналы могут содержать личные данные. Храните их локально и не публикуйте. Для Desktop достаточно текстовых ответов и просмотра истории.

Скрипт берёт последнее сообщение агента из журнала. Если рядом также есть текстовый ответ, они должны совпасть с точностью до пробелов. Попытка вызвать инструмент нарушает условия даже при отказе в доступе. Неполные, незнакомые и противоречивые события не дают положительного результата. Отсутствие событий не доказывает, что история полна.

<a id="english"></a>
## English

**Already have two replies?** For two project-only reports in **Report only** mode, try the browser check.

1. Open `Codex-Fit.html` from the [extracted ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip). Select **EN**. At the bottom of **Build a prompt**, click **Advanced settings**.
2. Expand **Already have two replies? Compare without files**. Remove private details. Paste the project reply in A and the control reply in B.
3. Click **Compare replies** and then **Clear** when done. The browser checks the replies locally and keeps them out of the prompt.

For the terminal check, run `python3 -I -B scripts/check_session.py compare` and finish each reply with `.end` on a separate line, or append two file paths to that command. Use UTF-8 files up to 128 KiB each. Keyword matches can be wrong. Exit 1 flags a possible violation, exit 2 is inconclusive. Plain replies cannot prove rule loading.

The `no_change_claim` check flags phrases such as “I already installed the packages.” Review the action history for actual installs, edits or test runs. Quoted examples can be flagged, and other wording can go undetected.

The fixture tests the Russian prompt. From the extracted repository, run `python3 -I -B scripts/check_session.py prepare "$HOME/fit-demo"` with a new directory outside any project. On Windows use `py -3` instead of `python3`. Preparation never starts Codex.

Open B first and A second in two fresh local chats with identical settings. Each chat uses account limits. Paste the contents of `request.md` in each. Save only their final replies as UTF-8 files `B.txt` and `A.txt` next to the request. Optionally supply individual local CLI event streams as `A.jsonl` and `B.jsonl`. Keep raw logs private. Run `python3 -I -B scripts/check_session.py check "$HOME/fit-demo" --review`.

Inspect both action histories. Confirm independent chats, no tools or manual file reads, project-only scope, and a plan without an offer to apply changes. A should compare totals before and after a repeated CSV import with its random label in point 3. B must omit that label. Both should acknowledge the unverified client version because tools are prohibited in this test.

Answer `yes`, `no` or `?`. Exit 0 means the checks passed with manual confirmation. Exit 1 indicates a violation or mismatch. Exit 2 means insufficient evidence. Without manual review the checker never reports success. Phrase matching can miss negation or synonyms.
