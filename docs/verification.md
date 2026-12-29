# Как проверить, где действуют настройки

[English](#english) · [На главную](../README.ru.md) · [Проверить два чата](session.md)

**Для первого запуска эта проверка не нужна.** Она пригодится, если вы обновили Codex и хотите убедиться, что локальная настройка одного проекта не появляется в другом.

## Какую проверку выбрать

- **Codex предложил лишнее?** [Проверьте подбор](selection.md) на примере с уже работающим аналогом.
- **Помог ли навык?** [Разберите готовый тест A/B](benchmark.md) или [повторите его в CLI](benchmark.md#run-ru). Просмотр отчёта не расходует лимит. Отправка запроса модели расходует лимит.
- **Видны ли настройки в нужном проекте?** Для этого подходит проверка ниже. Обнаружение навыка и чтение его инструкций проверяются отдельно.

В задаче перед коммитом `git diff --cached --check` может вернуть ненулевой код из-за намеренно оставленного пробела. Это ожидаемая диагностика. Сверяйте найденные файлы и строки с эталоном. В отчёте A/B учитывается строгая проверка всего ответа.

## Проверить установленный CLI без вызова модели

Откройте терминал в распакованной папке Codex Fit. Вам понадобятся Python 3.11+ и доверенные команды `codex` и `git` в PATH. Подойдёт и Python 3.10, если в режиме `-I` уже доступен `tomli`.

**Windows · PowerShell**

```powershell
py -3 -I -B scripts/check_scope.py
```

**Linux, macOS или WSL**

```sh
python3 -I -B scripts/check_scope.py
```

Если пользуетесь Windows и WSL, проверяйте их отдельно. Для отчёта сохраните название среды и итоговый JSON. Указывать имена пользователей и пути не нужно.

[Скрипт](../scripts/check_scope.py) создаёт временный профиль и два тестовых репозитория Git. Сначала он проверяет версию CLI. Временный профиль доверяет только этим двум папкам. Скрипт добавляет в тестовые настройки выключенные записи MCP и сверяет вывод `codex mcp list --json` с диагностикой Codex Fit. Он не вызывает инструменты MCP, не устанавливает программы и не запрашивает вход в аккаунт. После проверки временная папка удаляется.

| Какие записи добавлены | Проект A | Проект B |
|---|---|---|
| Нет | Нет | Нет |
| Общая | Общая | Общая |
| Только для A | Только для A | Нет |
| Обе | Общая и местная | Общая |

После добавления обеих записей скрипт убирает их по одной. Затем повторяет проверку с обратным порядком отмены. Всего проверяются девять состояний в двух папках. В конце исходные файлы должны совпасть побайтно. Любое неожиданное изменение перед записью останавливает проверку.

## Как прочитать ответ

- **Код 0** и `scope: passed`, `checks: 18` означают, что области действия и отмена тестовых записей проверены.
- **Код 1** указывает на расхождение. Посмотрите поле `reason`. Сохраните текущие настройки до выяснения причины.
- **Код 2** означает, что часть проверки выполнить не удалось. Например, `codex_unavailable` означает, что скрипт не нашёл CLI. При `unexpected_baseline` во временном профиле уже видны посторонние записи.

**Дополнительно** можно дописать `--check-input` в конец команды. После проверки областей скрипт добавит три разные метки в тестовые файлы `AGENTS.md` и вызовет `codex debug prompt-input` в обеих папках. При `prompt_input: matched_both` в каждой найдены общая и своя метки, без метки соседнего проекта. При `inconclusive` вывод подтвердить нельзя. Не ослабляйте изоляцию ради этой проверки.

Список MCP и входные данные CLI не гарантируют, что модель выполнит правило. Для проверки поведения есть [сценарий в двух новых чатах](session.md). Он расходует лимит аккаунта.

<a id="results"></a>
## Что показали проверки

### Codex CLI 0.172.0 в GitHub Actions

[Прогон 52252247698](https://github.com/Antyhc/codex-fit/actions/runs/52252247698) выполнен до изменений v1.1. На каждой машине CLI установили во временную папку только для этой проверки. Модель не запускали.

| Среда | Область и отмена · `scope` | Проверок · `checks` | Метки правил · `prompt_input` |
|---|---|---|---|
| Windows | `passed` | 18 | `matched_both` |
| macOS | `passed` | 18 | `matched_both` |
| Linux | `passed` | 18 | `matched_both` |

Во входных данных каждого проекта нашли общую метку и метку своего проекта. Метки соседнего проекта не было. Ещё предстоит проверить WSL, Desktop и то, как модель выполняет инструкции.

### Ранее · v1.0.0 и локальная проверка на Linux

28 декабря 2026 года. [Автоматические проверки v1.0.0](https://github.com/Antyhc/codex-fit/actions/runs/52241456286) прошли на Windows, macOS и Linux. В Chrome на Linux проверены оба языка на ширине 320, 390, 768 и 1280 пикселей. Для проверки интерфейса использовали тестовые данные.

Отдельно проверили установленный Codex CLI 0.172.0-alpha.2 на Linux.

| Среда | Что удалось проверить |
|---|---|
| Linux · CLI 0.172.0-alpha.2 | 18 из 18 проверок областей и отмены прошли. |
| Linux · входные данные CLI | Справка команды доступна. При чтении правил системный помощник изоляции остановился с ошибкой. Результат `sandbox_helper_unavailable`, код 2. |
| Другие среды | В локальном прогоне не участвовали. |

---

<a id="english"></a>
## Check profile and project scope

[Home](../README.md) · [Two-chat test](session.md#english)

### Which check do I need?

- **Unnecessary recommendation?** [Try a case](selection.md#english) where an existing tool already covers the task.
- **Did the skill help?** [Review the saved A/B test](benchmark.md#english) or [repeat it in the CLI](benchmark.md#run-en). Viewing the report makes no model calls. Sending a prompt to the model uses your allowance.
- **Are the settings visible in the right project?** Use the scope check below. Skill discovery and evidence that Codex read the instructions are separate checks.

In the precommit task, `git diff --cached --check` can exit with a nonzero code because of deliberate trailing whitespace. This is an expected diagnostic. Compare the reported files and lines with the answer key. The A/B report grades the complete response strictly.

### Check the installed CLI without a model call

This optional check is useful after a CLI update. From the extracted folder run `python3 -I -B scripts/check_scope.py`. On Windows use `py -3 -I -B scripts/check_scope.py`. Check Windows and WSL separately. Use trusted installations of Git and Codex CLI on PATH and Python 3.11+ or 3.10 with an existing `tomli` available in isolated mode.

The script checks the CLI version, then uses a temporary profile and two temporary Git repositories. It compares disabled MCP entries from `codex mcp list --json` with the Codex Fit inventory. A profile registration should appear in both projects. A registration for project A should appear only in A. The check removes the entries in both orders and verifies the original bytes. It makes no model calls, runs no MCP tools and removes the temporary directory.

Exit 0 with `scope: passed` and `checks: 18` confirms all nine states in both folders. Exit 1 indicates a mismatch. Exit 2 means a check could not finish. Inspect `reason` and leave existing settings intact.

Add `--check-input` to check synthetic rule markers with `codex debug prompt-input`. When `prompt_input` is `matched_both`, each folder’s input shows the shared marker and its own marker only. This cannot establish that the model follows a rule. The [two-chat test](session.md#english) checks behavior and uses your allowance.

### Codex CLI 0.172.0 in GitHub Actions

[Run 52252247698](https://github.com/Antyhc/codex-fit/actions/runs/52252247698) predates the v1.1 changes. The workflow installed the CLI in a temporary directory on each runner. It made no model calls.

| Runner | Scope and undo · `scope` | `checks` | Rule markers · `prompt_input` |
|---|---|---|---|
| Windows | `passed` | 18 | `matched_both` |
| macOS | `passed` | 18 | `matched_both` |
| Linux | `passed` | 18 | `matched_both` |

Each project’s input contained the shared marker and its own marker only. Model behavior, WSL and Desktop remain unverified.

### Earlier checks · v1.0.0 and local Linux CLI

**December 28, 2026.** [The v1.0.0 test suite](https://github.com/Antyhc/codex-fit/actions/runs/52241456286) passed on Windows, macOS and Linux. Chrome on Linux covered both languages at 320, 390, 768 and 1280 pixels with synthetic data.

**Local run.** On Linux with CLI 0.172.0-alpha.2 all 18 scope and undo checks passed. The CLI offered prompt inspection but its filesystem sandbox helper failed. The optional check returned `sandbox_helper_unavailable` and exit 2.
