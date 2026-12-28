# Что изменилось в Codex и как поделиться выбором

[English](#english) · [На главную](../README.ru.md) · [Поделиться](#share) · [Скачать ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip)

**[Посмотреть пример без скачивания](https://codex-fit.aheadiguana64.chatgpt.site/#ru-settings-demo)**. В вымышленном профиле изменились два файла. Запись подтверждает только правку `AGENTS.md`. Перед откатом нужно отдельно проверить `config.toml`. Модель не запускается.

**Для своих снимков** [скачайте ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) и распакуйте его. Внутри есть скрипт `scripts/snapshot.py`. Страница сама не сканирует компьютер.

| Файл | Для чего он нужен | Передавать коллеге? |
|---|---|---|
| `before.local.json` и `after.local.json` | Состояние одного профиля или проекта в разное время | Нет |
| `SHA256SUMS` | Сверка с записью о конкретной правке | Нет |
| `Codex-Fit-preferences.json` | Задача и формат ответа | Да, после просмотра |

<a id="snapshot"></a>
## Сделать первый снимок

Откройте терминал в распакованной папке. Скрипту нужен Python 3.10+. Для разбора MCP проще использовать Python 3.11+. В Python 3.10 подойдёт уже доступный в изолированном режиме `tomli`.

**Для личного профиля** выполните одну команду. Если не хотите запускать установленный Codex, уберите `--check-version`. С этим параметром скрипт вызывает только `codex --version` во временной папке. Используйте его, если доверяете установленной программе.

**Windows · PowerShell**

```powershell
py -3 -I -B scripts/snapshot.py "$HOME/before.local.json" --check-version
```

**Linux, macOS или WSL**

```sh
python3 -I -B scripts/snapshot.py "$HOME/before.local.json" --check-version
```

**Для одного проекта** замените `--check-version` на `--project` и путь к его корневой папке. Например, на Windows команда для папки «Мой проект» выглядит так.

```powershell
py -3 -I -B scripts/snapshot.py "$HOME/before.local.json" --project "C:\Work\Мой проект"
```

Снимок появится в домашней папке. Для следующего снимка выберите новое имя с окончанием `.local.json`. Скрипт откажется перезаписывать файлы и сохранять результат внутри выбранной папки. Храните снимки в личном каталоге вне репозитория.

## Сравнить два снимка

1. После обновления повторите ту же команду, заменив `before.local.json` на `after.local.json`. Если первого снимка нет, сохраните его сейчас для следующего обновления.
2. Откройте `Codex-Fit.html` → **Изменения**. Выберите первый снимок в поле **A · До**, второй в **B · После**. Для Windows и WSL делайте отдельные пары. При смене папки, области или системы начните новую пару.
3. Новые снимки сохраняют время с миллисекундами. Старые снимки с точностью до секунды тоже подходят. Если по времени порядок неясен, страница попросит его подтвердить. При сомнениях сделайте новую пару.
4. Откройте **Дополнительно** и выберите `SHA256SUMS` для этой правки, если он у вас есть. Строка **Подтверждено по записи** показывает, сколько изменённых файлов удалось сверить. Без записи можно увидеть разницу. Для отката нужна отдельная проверка каждого файла.
5. Посмотрите блок **Что проверить сначала**. После работы нажмите **Очистить данные**. Снимки останутся на диске.

![Два файла изменились. Для одного обе суммы подтверждены.](../assets/maintenance-ru.webp)

**Что проверяет снимок**

- Скрипт читает только три файла настроек в выбранной области размером до 1 МиБ каждый. Это `AGENTS.md`, `AGENTS.override.md` и `config.toml` (в проекте — `.codex/config.toml`). Отпечаток папки помогает заметить случайный выбор разных путей. Одинаковый путь на двух компьютерах может дать тот же отпечаток.
- Первым кандидатом служит непустой `AGENTS.override.md`. В проекте проверяется только выбранный корень. Вложенные правила, доверие и загрузка в настоящем чате требуют [отдельной проверки](check.md#scope).
- Для MCP сравниваются включённые записи одной таблицы `mcp_servers` со всеми параметрами, кроме имени регистрации и самого флага включения. Номера начинаются с 1 и учитывают выключенные записи. Сверьте порядок секций. У разных имён могут быть разные пользователи. Автоматического удаления нет.
- Команда в PATH могла появиться после смены терминала. Список показывает доступность известных имён. Происхождение установки, версию каждой программы и её работу в чате снимок установить не может.
- Число файлов `SKILL.md` проверяется отдельно для `~/.agents/skills` и каталога `skills` профиля либо для `.agents/skills` проекта. Неполные результаты и недоступные счётчики обозначены прочерком.

В снимке есть время, система, версия CLI при проверке, отпечатки пути и файлов, известные имена команд, состояния и счётчики. Содержимое настроек, тексты правил, аргументы команд, частные имена MCP и адреса в снимок не входят. Сравнение принимает только снимки `codex-fit/snapshot/1` до 64 КиБ. Обычный отчёт `profile.py` служит для [первичной диагностики](check.md#profile).

<a id="record"></a>
## Если суммы разошлись

**Остановите откат.** Сверьте область, запись и более поздние правки. Не заменяйте текущий файл резервной копией. [Как сохранить новые изменения](../examples/rollback/changes.md).

Для одного файла нужны две строки в `SHA256SUMS`. Между суммой и меткой два пробела. [Готовый пример](../examples/rollback/SHA256SUMS) использует `rules.md` как условное имя `AGENTS.md`. Для новой записи используйте точное имя из таблицы.

| Файл | Метка до | Метка после |
|---|---|---|
| Основные правила | `before/AGENTS.md` | `after/AGENTS.md` |
| Приоритетные правила | `before/AGENTS.override.md` | `after/AGENTS.override.md` |
| Настройки | `before/config.toml` | `after/config.toml` |

Используйте SHA-256 исходных байтов, 64 строчных шестнадцатеричных знака. Для отсутствовавшей версии вместо суммы пишут `missing`. При создании или удалении файла проверяются одна сумма и отметка об отсутствии. Две отметки `missing` означают, что файла не было в обоих снимках. Такой файл в число подтверждённых изменений не входит.

Если запись включает другие файлы, для сверки возьмите копию только с нужными парами. Исходную запись сохраните. Страница читает до 16 КиБ и не открывает файлы по меткам. Автор правки и разрешение на откат проверяются отдельно.

<a id="share"></a>
## Передать выбор на другой компьютер

Передаётся только основная задача из списка и формат ответа. Свой текст, дополнительные задачи и приоритет каждый задаёт на своём компьютере.

1. На вкладке **Настройка** откройте список **С чем помочь?** и выберите **Журналы и данные**.
2. В той же вкладке откройте **Поделиться**. В поле **Формат ответа** выберите **Шаги с пояснениями**.
3. Нажмите **Скачать файл · JSON**. Передайте только `Codex-Fit-preferences.json`.

[Пример файла целиком](../examples/preferences.json)

```json
{
  "format": "codex-fit/preferences/1",
  "scenario": "logs",
  "detail": "steps"
}
```

На втором компьютере откройте **Поделиться → Выбрать файл**. Для тренировки подойдёт **Посмотреть пример**.

![Сравнение своей задачи и полученной. Новый запрос просит только отчёт.](../assets/transfer-ru.webp)

Выберите область проверки на этом компьютере. Просмотрите запрос и нажмите **Скопировать запрос для проверки**. Вставьте в новый локальный чат Codex и отправьте. Только тогда начнётся проверка, которая расходует лимит. Если вы предпочитаете прежнюю задачу, нажмите **Оставить мой выбор**.

Перенос принимает один из 12 сценариев и один из двух форматов ответа. Лимит — 1 КиБ. Лишние поля отклоняются. Программы, текстовые инструкции, пути, доверие и разрешения не переносятся. Повторный импорт обновляет просмотр, сохраняя исходный запрос конструктора.

[Правила Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Области настроек](https://learn.chatgpt.com/docs/config-file/config-basic) · [MCP](https://learn.chatgpt.com/docs/extend/mcp)

---

<a id="english"></a>
## Changes before and after an update

[Home](../README.md) · [Share](#sharing) · [Download ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip)

**[Try an example without downloading anything](https://codex-fit.aheadiguana64.chatgpt.site/#en-settings-demo)**. Two files changed in a fictional profile. Only `AGENTS.md` matches the record. Check `config.toml` separately before rolling back. No model calls are needed.

**For your own snapshots**, [download the ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) and extract it to get `scripts/snapshot.py`. The page cannot scan your computer.

1. Open a terminal in the extracted folder. Run one of the commands below. Python 3.11+ reads MCP settings directly. Python 3.10 needs an existing `tomli` accessible in isolated mode for that check. Remove `--check-version` unless you trust the installed CLI. This flag runs `codex --version` in a temporary directory.
2. After an update repeat the command with `after.local.json`. Use a new private file name outside the selected folder. Existing files are never overwritten.
3. Open `Codex-Fit.html` → **EN → Changes**. Select the first snapshot under **A · Before** and the second under **B · After**. Use the same computer, scope, system and directory. Check Windows and WSL separately. A path fingerprint alone cannot identify a device.
4. New snapshots include milliseconds. Older ones with whole seconds still work. If the timestamps cannot establish the order, confirm it manually. If unsure, take a fresh pair.
5. Under **Optional**, choose the matching `SHA256SUMS` if available. **Verified by record** counts changed files covered by matching entries. Without a record you can still see the differences. Check each file before rolling back.
6. Review **What to check first**. Use **Clear data** when done. Your local files remain on disk.

**Windows · PowerShell**

```powershell
py -3 -I -B scripts/snapshot.py "$HOME/before.local.json" --check-version
```

**Linux, macOS or WSL**

```sh
python3 -I -B scripts/snapshot.py "$HOME/before.local.json" --check-version
```

For a single project replace `--check-version` with `--project "/path/to/project"` on both runs. To check a profile and a project, use two separate pairs of files.

![Two changed files. One matches both checksums in the record.](../assets/maintenance-en.webp)

Keep `*.local.json` private. Snapshots contain time, platform, optional CLI version, file and directory fingerprints, known command names and counts. Use `scripts/snapshot.py` for these files. The [profile report](english.md) is a separate format. The page accepts `codex-fit/snapshot/1` up to 64 KiB.

- The scan covers `AGENTS.override.md`, `AGENTS.md` and `config.toml` in a profile, or both rule files and `.codex/config.toml` at a project root, up to 1 MiB per file. A rules candidate on disk needs a fresh chat check. Nested directories, project trust and app behavior are outside the comparison.
- MCP position numbers count all entries in the selected file’s `mcp_servers` table starting at 1. Only identical enabled definitions are grouped, ignoring the registration name and enabled flag. Review why each is used. No tool is disabled.
- A command becoming visible can reflect a change to PATH. The snapshot cannot tell who installed it. Skill counts cover complete scans of user and profile skill folders or the project's `.agents/skills` folder. Missing measurements appear as dashes.

**Check a change record.** Use two lowercase SHA-256 digests of the exact file bytes separated from their labels by two spaces. Use `missing` in place of a digest for an absent version. A creation or deletion requires one matching hash and one absence marker. Two `missing` markers mean the file was absent in both snapshots and do not count as a verified change.

Each pair uses `before/` and `after/` plus the same file name from the [table](#record). The [example](../examples/rollback/SHA256SUMS) uses `rules.md` as an alias for `AGENTS.md`. For larger records use a separate copy containing only the supported pairs, up to 16 KiB. No paths in the record are opened.

A match only confirms the two versions agree with the record. If either hash differs, **pause rollback**. Check any later edits and [agree on a new plan](english.md#rollback) before touching files.

<a id="sharing"></a>
## Share a choice with a teammate

Only the main selection and reply style travel. Each person chooses their own text, extra tasks and priority.

1. In **Setup**, open **What do you need help with?** and select **Logs and data**.
2. In the same tab, open **Share**. Under **Reply format**, choose **Steps with explanations** and click **Save choice · JSON**. Send only `Codex-Fit-preferences.json`. See [the complete example](../examples/preferences.json). Keep snapshots and records on your own computer.
3. Your teammate selects **Share → Choose preferences**. Compare the choices and select a local scope. Use **Copy check prompt** or **Keep my choice**.
4. Paste the check prompt into a fresh local Codex chat. Sending it uses your allowance. It asks for a fresh assessment and a plan only.

![The incoming task and existing local choice are shown together.](../assets/transfer-en.webp)

The format accepts one of 12 scenarios and one of two reply styles, up to 1 KiB. Extra fields are rejected. Opening the file again replaces the preview. It leaves local choices, installations, paths, permissions and trust untouched.

[Codex rules](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [MCP](https://learn.chatgpt.com/docs/extend/mcp)
