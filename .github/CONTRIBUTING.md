# Как помочь Codex Fit

[English ↓](#english) · [На главную](../README.ru.md) · [Открыть задачу](https://github.com/Antyhc/codex-fit/issues/new/choose)

[Сообщите об ошибке](https://github.com/Antyhc/codex-fit/issues/new?template=bug.yml) или [предложите идею](https://github.com/Antyhc/codex-fit/issues/new?template=idea.yml). Покажите на вымышленном примере, что вы сделали и какой результат ожидали. Оставьте ключи, частные пути, настройки и журналы у себя.

- **Процедура.** Правьте обе версии вместе, например [logs.md](../recipes/logs.md) и [SKILL.md](../skills/codex-fit-analyze-logs/SKILL.md). До 25 строк на язык. Сохраните общее имя `name`, переведите `description`. Опишите задачу, действия и проверку результата. Покажите на примере «Плохо / Хорошо», что вернуть в чат и что исключить. Для нового навыка добавьте ID и суффикс имени в `NAMES` в [recipes.py](../tools/recipes.py), затем обновите таблицы вызовов на [русском](../docs/recipes.md) и [английском](../docs/recipes.en.md).
- **Текст и интерфейс.** Начните с [правил оформления](../docs/design.md). Покажите, на каком шаге человек терялся и что поможет ему продолжить.
- **Новый инструмент.** Укажите источник, лицензию, ОС, стоимость, доступ к файлам и сети, область действия и способ отключения. Приведите случай, когда он лишний.
- **Экономия токенов.** Приложите [сопоставимые замеры](../docs/usage.md). Время и размер текста укажите отдельно.

<a id="update"></a>
## Если изменился Codex

1. Сверьте `codex --version` и локальную справку с [журналом обновлений](https://learn.chatgpt.com/docs/changelog) и нужным разделом документации — [правила](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [настройки](https://learn.chatgpt.com/docs/config-file/config-basic), [навыки](https://learn.chatgpt.com/docs/build-skills) или [MCP](https://developers.openai.com/codex/mcp/).
2. Исправьте [START.md](../docs/START.md) и [START.en.md](../docs/START.en.md) вместе. Оставьте пять шагов, выбор области, возможность отказаться и откат. Подробности об отдельных программах лучше хранить в [каталоге](../docs/tools.md). Оба запроса должны работать без него.
3. При изменении инструкции обновите номер `vX.Y.Z` в заголовках обоих START и в README.md и README.ru.md. Добавьте запись в [историю](../docs/CHANGELOG.md).
4. Обновляйте [результаты проверки клиента](../docs/verification.md#results) только после запуска в указанной среде. Для изменений интерфейса обновите снимки экрана на обоих языках. Скройте адресную строку и личные данные.

## Где править запросы

- Стартовый запрос правьте в первом блоке `text` в [README.md](../README.md) и [README.ru.md](../README.ru.md). [Синхронизация](../tools/sync_prompts.py) переносит обе версии в HTML.
- Для ручного выбора правьте `BRIEF` в скрипте синхронизации, для отдельных файлов REPORT — `report_only`.
- Для таблицы `catalog` в каждом рецепте укажите `**Когда** — …` и `**Пропустить** — …`, в английской версии `**When** — …` и `**Skip** — …`. На каждое условие отведите одну строку без символа `|`.
- Синхронизация обновит [русский](../recipes/README.ru.md) и [английский](../recipes/README.md) каталоги и офлайн-страницу. Русский исходник хранится в `recipes/<id>.md`, английский — в `skills/<name>/SKILL.md`. [Другие установщики](../docs/recipes.md#installers) используют этот же английский файл.

## Проверки перед отправкой

Нужны Python 3.10+ и Node.js 20+. На Windows вместо `python3` можно написать `py -3`. Из корня репозитория запустите следующие команды.

```sh
python3 -B tools/sync_prompts.py
python3 -B tools/sync_prompts.py --check
python3 -B -m unittest discover -s tests -v
node tests/test_ui.cjs
node --test tests/test_usage.cjs tests/test_maintenance.cjs
git diff --check
```

Первая команда перезаписывает встроенные копии. Для проверки без изменений начните со второй. [GitHub Actions](workflows/verify.yml) проверяет проект на Linux, Windows и macOS с Python 3.12 и Node.js 24. В `test_ui.cjs` браузер и буфер обмена имитируются. На Linux есть дополнительная проверка в Chrome. Если Playwright и Chrome или Chromium уже доступны, запустите `node tests/browser.cjs`. При необходимости задайте путь к браузеру в `CHROME_PATH`.

### Выберите сценарии для вашей правки

1. **Текст и интерфейс.** Пройдите от README до копирования по [списку проверок](../docs/design.md#check) на русском и английском. Попробуйте без мыши, при ширине 320 пикселей и отдельно при увеличении до 200%. Проверьте ошибку и повторную попытку.
2. **Собрать запрос.** Сверьте первый запрос в README, на сайте и в буфере обмена. Проверьте, что он просит только план и ждёт выбора. В ручном режиме выберите один навык, затем профиль Game Development и все 33 навыка. Сверьте каждый запрос с выбором. При смене набора или области нужно заново подтвердить, что сохранить. В подробной настройке сверьте ещё и скачанный файл. Режим «Без установок» должен исключать пакетные менеджеры.
3. **Расход токенов.** В [примере](../docs/usage.md) ожидаются −16,67% по всем задачам и +4,55% без четвёртой. Проверьте, что выгрузка не содержит исходных текстов и путей, а очистка сохраняет запрос.
4. **Изменения.** Сверьте [контрольные суммы](../docs/examples/rollback/SHA256SUMS) с двумя снимками. Новая строка в тестовом файле должна сохраниться и вызвать предупреждение.
5. **Поделиться.** Дважды импортируйте [один файл](../docs/examples/preferences.json). Оба запроса должны совпасть и просить только отчёт. Локальный выбор сохраняется. Текст «Моя задача» в файл не попадает. Лишнее поле вызывает ошибку.
6. **Область процедур.** В Windows используйте результаты GitHub Actions для одноразовой машины. В Linux и macOS с Git и Codex CLI запустите `python3 -I -B tools/check_recipes.py`. Ожидается `"discovery": "passed"` после проверки обоих языков и отмены в двух временных проектах. Проверка не вызывает модель. [Проверка поведения в чате](../docs/recipes.md) выполняется отдельно.

### Проверка CLI в GitHub Actions

При отправке в `main` и ручном запуске workflow устанавливает CLI 0.172.0 во временную папку каждой машины и выполняет `python -I -B tools/check_scope.py --check-input`. Отдельная проверка `tools/check_recipes.py` запускается только при отправке в `main`. В pull request оба шага пропускаются.

Читайте JSON в сводке. В [прогоне до изменений v1.1](https://github.com/Antyhc/codex-fit/actions/runs/52252247698) Windows, macOS и Linux дали одинаковый результат — `scope: passed`, `checks: 18`, `prompt_input: matched_both`. Если проверка области прошла, но проверка входа завершилась с кодом 2, workflow может закончиться успешно с предупреждением. В этом случае отметьте, что разделение правил не подтверждено.

### Если изменилось поведение Codex

[Проверьте область и отмену](../docs/verification.md) в двух временных проектах. Проверка CLI не вызывает модель. Для проверки поведения в новых чатах нужен [отдельный сценарий](../docs/session.md), который расходует лимит Codex.

В описании правки разделите результаты на примерах, в браузере и в установленном клиенте. Укажите ОС, версию и пропущенные проверки. Отдельно отметьте, если вы проверили только CLI или только Desktop.

<a id="english"></a>
## Contributing in English

[Report a bug or suggest an idea](https://github.com/Antyhc/codex-fit/issues/new/choose). Show a small synthetic example and the expected outcome. Keep secrets, private paths, settings and logs private. For a tool, include its source, license, OS, cost, file and network access, scope, rollback and a case that should skip it. Back token savings with [matched runs](../docs/usage.md#english).

**Recipes.** Edit the pair together, for example [logs.md](../recipes/logs.md) and [SKILL.md](../skills/codex-fit-analyze-logs/SKILL.md). Keep each file within 25 lines. Keep the same `name` and translate the `description`. Describe the task, steps and verification. Use a Bad / Good pair to show what to include in chat and what to omit. For a new skill, register its ID and name suffix in `NAMES` in [recipes.py](../tools/recipes.py) and update the [English](../docs/recipes.en.md) and [Russian](../docs/recipes.md) invocation tables.

**If Codex changes**, check `codex --version` and local help against the [official changelog](https://learn.chatgpt.com/docs/changelog). Update both START files together and keep them self-contained. For a prompt change, bump the version in both START titles and both main READMEs. Update the [history](../docs/CHANGELOG.md#english) and refresh both screenshots if the page changed.

**Where to edit prompts**

- Edit the first `text` block in [README.md](../README.md) and [README.ru.md](../README.ru.md). [Sync](../tools/sync_prompts.py) copies both starter prompts to HTML.
- In the sync script, edit `BRIEF` for the manual picker and `report_only` for the standalone REPORT files.
- For `catalog`, include `**When** — …` and `**Skip** — …` in each recipe, with `**Когда** — …` and `**Пропустить** — …` in Russian. Use one line per condition and omit the `|` character.
- Sync regenerates the [English](../recipes/README.md) and [Russian](../recipes/README.ru.md) catalogs and the offline page. Edit `recipes/<id>.md` in Russian and `skills/<name>/SKILL.md` in English. [Other installers](../docs/recipes.en.md#installers) read that same English file.

**Run the command block above** with Python 3.10+ and Node.js 20+. On Windows you can use `py -3` for `python3`. Skip the first command for a read-only check. [GitHub Actions](workflows/verify.yml) covers Linux, Windows and macOS with Python 3.12 and Node.js 24. The UI test uses a mock browser. Linux also runs `node tests/browser.cjs` with Playwright and Chrome. To run locally, point `CHROME_PATH` at Chrome or Chromium if needed.

**Pick checks for your change.**

1. Follow the [design checks](../docs/design.md#english) from README to copy in both languages. Try the keyboard, a 320 px viewport and 200% zoom separately. Recover from an error.
2. Compare the starter prompt in the README, on the website and on the clipboard. Check that it requests a plan and waits for a choice. In the manual picker, try one skill, the Game Development profile and all 33 skills. Match each prompt to the selection. Check that changing the set or scope clears previous approvals. In advanced settings check the download too. No-install mode must exclude package managers.
3. Try the usage example. Expect −16.67% overall and +4.55% without task four. Check that the export omits raw text and paths. Clearing data should preserve the prompt.
4. Compare [checksums](../docs/examples/rollback/SHA256SUMS) against two snapshots. A later edit should remain intact and trigger a warning.
5. Import [the same choice](../docs/examples/preferences.json) twice. Confirm matching report-only prompts, unchanged local choices and rejection of unknown fields. Check that the file excludes free text from **My task**.
6. On Windows, use the disposable VM results in GitHub Actions. On Linux and macOS with Git and Codex CLI, run `python3 -I -B tools/check_recipes.py`. Look for `"discovery": "passed"` after testing both languages and undo in two temporary projects. This makes no model calls. Check [behavior in chat](../docs/recipes.en.md) separately.

**CLI in GitHub Actions.** On pushes to `main` and manual runs, each runner installs CLI 0.172.0 in a temporary directory and runs `python -I -B tools/check_scope.py --check-input`. Only pushes to `main` run `tools/check_recipes.py` as an extra step. Pull requests skip both steps.

Read the JSON in the job summary. In the [run before the v1.1 changes](https://github.com/Antyhc/codex-fit/actions/runs/52252247698), Windows, macOS and Linux each reported `scope: passed`, `checks: 18` and `prompt_input: matched_both`. If scope passed but the input check returned exit 2, the workflow can succeed with a warning. Report the input check as inconclusive in that case.

**If Codex behavior changes**, [check scope and undo](../docs/verification.md#english) in two disposable projects. The CLI check uses no model. The [two-chat test](../docs/session.md#english) uses your Codex allowance. List fixture, browser and installed client results separately. Give OS, versions and skipped checks. Only report CLI or Desktop results for the client you actually tested.

<a id="site"></a>
## Страница для сайта · Static build

```sh
python3 -I -B tools/build_site.py fit-site
```

Команда создаёт новую папку с одним `index.html`. Если папка уже есть, выберите другое имя. Сравните файл с `Codex-Fit.html` побайтно. Проверьте одинаковые запросы из файла и через локальный веб-сервер. Для публикации достаточно одного `index.html`. Сама команда ничего не публикует. Снимки и записи отката храните отдельно.

The command creates a new folder containing only `index.html`. Choose a fresh directory name on every run. Compare its bytes with `Codex-Fit.html` and check the same prompts locally and over HTTP. Only the single HTML file is needed for hosting. This command does not deploy anything. Keep snapshots and records outside the site.

## Apache-2.0

Код, подсказки и графика проекта доступны по [Apache License 2.0](../LICENSE). При распространении прикладывайте лицензию, сохраняйте применимые уведомления и явно отмечайте изменения в изменённых файлах. Патентные условия описаны в разделе 3, условия распространения — в разделе 4. Для сторонних программ действуют их собственные лицензии.

When redistributing, include the [license](../LICENSE), retain applicable notices and mark modified files prominently. See sections 3 and 4 for the patent and redistribution terms.
