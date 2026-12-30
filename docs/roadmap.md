# План развития Codex Fit

[English](#english) · [На главную](../README.ru.md) · [Что уже выпущено](CHANGELOG.md)

## Путь к версии 3.0

| Этап | Что проверить перед переходом дальше |
|---|---|
| 2.5.1 · Сайт | Команды на странице и в ZIP ведут к существующим файлам в tools/. |
| 2.6 · [Doctor](usage.md#doctor) | На отдельных запусках CLI сверить счётчики с исходными событиями. Не включать содержимое сессий в отчёт. |
| 2.7 · [Smart Wait](wait.md) | Проверить ожидание, таймаут и различие между отменой и ошибкой на реальных сборках. |
| 2.8 · [Повторы](usage.md#stability) | Проверить ответы по эталону. Отразить повторы, кеш и неудачные попытки. Показать, когда данных недостаточно. |
| 3.0 · [Desktop](desktop.md) | Открыть локальные экспорты в окне на двух языках, проверить числовую историю, новый сбой и остановку наблюдения. |

Для каждого этапа сверить сайт с исходниками, проверить обе языковые версии и пройти тесты совместимости. Профиль пользователя остаётся без изменений. Для дальнейших решений нужны отзывы об использовании на других задачах.

## 2.0 · Сводка в первом сообщении

[Команда fit](automatic.md) запускает локальную обработку для выбранной задачи. [40 запусков](automatic.md#results) помогли сравнить три подхода. Следующий шаг — проверить задачи с разбором причин и дополнительными вопросами.

## 1.9 · Подготовить данные до первого запроса

[Подготовка запроса](prepare.md) работает локально для JSONL, поиска и Git. [Замеры полных сессий](automatic.md#results) учитывают правильность ответа.

## 1.8 · Повторяющиеся задачи

[Три скрипта](recipes.md#helpers) работают и без Codex. Если нужна интерпретация, передайте ему только проверенную сводку. [36 запусков](large.md) показали, где скрипт внутри сессии добавляет расход.

<a id="v17"></a>
## 1.7 · Выбрать навык и проверить его пользу

- **Подбор.** [Начните с одного запроса](../README.ru.md#start). Если задача неясна, Codex спросит, что вы часто делаете вручную. [Проверьте на примерах](selection.md), когда лучше пропустить навык.
- **Обновление.** [Сравните установленный навык с копией из репозитория](recipes.md#updates). Просмотр отличий оставляет ваши файлы на месте. Решение об обновлении принимаете вы.
- **Польза.** [Откройте готовый тест A/B](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-real). Сначала проверьте правильность ответов и факт чтения навыка. Затем [сравните расход и время](benchmark.md).

## Ранее в проекте

<a id="v11"></a>
## 1.1 · От задачи до первого решения

В [быстром старте](../README.ru.md#start) можно оставить «Подберите за меня» или описать свою задачу. После плана раздел «Что дальше?» помогает проверить совет, выбрать один пункт, оценить результат или отменить правку в том же чате.

**Следующий шаг — проверка с новичками.** Предложим людям без подсказок начать с README, выбрать один проект и скопировать запрос. Покажем пример плана и попросим найти способ проверить один совет. Отметим, на каком шаге понадобилась помощь и понятно ли, когда могут измениться файлы.

**Проверка клиента.** До изменений v1.1 [CLI 0.172.0 в GitHub Actions](verification.md#results) прошёл по 18 проверок области и отмены на Windows, macOS и Linux. Входные данные двух проектов разделены. Ещё предстоит проверить WSL, Desktop и [поведение модели в двух чатах](session.md).

<a id="v10"></a>
## 1.0 · Первый запрос и проверка настроек

В [конструкторе](../README.ru.md#builder) выберите «Мой профиль», «Один проект» или «Профиль и проект». Укажите задачу и нажмите «Скопировать запрос». Он попросит Codex составить план без правок. При выборе двух областей вы получите два плана.

| Что проверяем | Как узнать результат |
|---|---|
| Легко ли начать | Пройти путь от README до копирования на обоих языках. Сверить текст и интерфейс с [правилами оформления](design.md#check). |
| Сохраняются ли другие правки при отмене | На тестовых файлах отменить изменения профиля и проекта по отдельности. При несовпадении контрольных сумм остановиться. |
| Где видны настройки | [Проверить CLI](verification.md) во временном профиле с двумя проектами. В локальном прогоне на Linux с CLI 0.172.0-alpha.2 прошли 18 проверок. Входные данные тогда не удалось проверить. |

[GitHub Actions](../.github/workflows/verify.yml) запускает тесты проекта на Linux, Windows и macOS, а на Linux ещё и проверяет страницу в Chrome. [Результаты для установленного Codex](verification.md#results) ведём отдельно.

<a id="clarity"></a>
## Понятный текст на GitHub

Перед каждым выпуском проверьте обе версии README.

1. Сразу ли видно, что открыть, куда вставить запрос и что получить в ответ?
2. Можно ли попробовать сравнение без своих журналов и запуска модели? Ясно ли, когда действие может изменить файлы или израсходовать лимит?
3. Совпадают ли подписи кнопок, снимки экрана и ссылки с текущей версией?

---

<a id="v07"></a>
## 0.7 · Помочь с конкретной проблемой

Четыре этапа реализованы в v0.7.0. [Проверки и ограничения](../README.ru.md#compatibility) перечислены отдельно.

| Этап | Что получит пользователь | Как принимаем работу |
|---|---|---|
| 1. Подбор | Причину совета и способ его проверить. Можно оставить текущие инструменты. | Для двух папок с TypeScript, сервера и формы, после разрешённого разбора манифеста подсказки различаются. При нехватке данных тип остаётся неизвестным. Просмотр имён не открывает файлы. |
| 2. Диагностика | Видно, где искать конфликт правил или расхождение в настройках MCP. | Профиль и проект проверяются раздельно. При отсутствии данных сохраняется неопределённость. Названия частных серверов и команды не попадают в отчёт. |
| 3. Конструктор | Можно выбрать проблему или привычную задачу и получить один первый шаг. | Проверить обе языковые версии, все области и режимы. Предпросмотр, копия и файл согласованы. Первый запуск останавливается на плане. Страница работает без сети. |
| 4. Проверка ответов | Предупреждение, если ответ говорит о выполненной установке или переносе настроек за пределы проекта. | Проверить утверждения и отрицания на двух языках. Отсутствие совпадений по тексту не даёт статуса успешного прогона. |

Для повторения см. [проверки](../.github/CONTRIBUTING.md) и [два чата](session.md). Отдельно указывать, где проверены только примеры, а где запускался реальный клиент.

<a id="v08"></a>
## 0.8 · Помогло ли изменение?

Реализовано в v0.8.0. [Попробовать на примере](../README.ru.md#usage) · [Как считаются показатели](usage.md)

1. Начать с двух локальных сводок уже завершённых запусков. Включить результат задачи, факт применения инструмента, версию, модель, режим рассуждения, время, вызовы, счётчики токенов и пропущенные попытки. Не собирать историю чата.
2. Сравнить пары с одинаковыми условиями и одной изменяемой настройкой. Проверить и случай, где инструмент должен остаться выключенным. Раздельно показать активацию и качество. Не прибавлять кеш или рассуждения второй раз.
3. Показать суммы, разброс и влияние каждой задачи. Если без одной задачи преимущество исчезает, так и сказать. Отдельно отмечать сбои и неизвестные значения. Запуск модели только по запросу.

**Проверка.** Тесты на вымышленных данных охватывают пропущенный запуск, разные условия, ухудшение качества и выигрыш без активации. В каждом случае отчёт показывает, что нужно перепроверить.

<a id="v09"></a>
## 0.9 · Обслуживание и обмен

Реализовано в v0.9.0. [Сравнить настройки](maintenance.md) · [Перенести выбор](maintenance.md#share)

| Что сделали | Как проверить |
|---|---|
| Сравнение двух снимков | Один профиль или один проект. Снимки из разных папок, областей и систем не смешиваются. Команды, которые уже были доступны, показаны отдельно. |
| Проверка повторов и правок | Совпадающие записи MCP отмечены по номерам. Две суммы из записи можно сверить со снимками. При последующей правке появляется предупреждение. Автоматического удаления и отката нет. |
| Перенос задачи | Файл содержит только версию формата, задачу и вид ответа. Повторный импорт сохраняет локальный выбор. Отдельный запрос заново проверяет компьютер в режиме «Только отчёт». |
| Страница для сайта | [Сборка](../.github/CONTRIBUTING.md#site) копирует только проверенный HTML. Все 216 запросов из файла и через локальный веб-сервер совпали. |

---

<a id="english"></a>
## Roadmap

[Home](../README.md) · [Shipped changes](CHANGELOG.md#english) · [How to test](../.github/CONTRIBUTING.md#english)

### Path to 3.0

| Stage | What to verify before moving on |
|---|---|
| 2.5.1 · Site | Page and ZIP commands reference existing files under tools/. |
| 2.6 · [Doctor](usage.md#doctor-en) | Check CLI counters against actual events. Keep session content out of the report. |
| 2.7 · [Smart Wait](wait.md#english) | Check waiting, timeout and the difference between cancellation and failure using real builds. |
| 2.8 · [Repeatability](usage.md#stability-en) | Grade against a reference. Include retries, cache and failed attempts. Flag missing evidence. |
| 3.0 · [Desktop](desktop.md#english) | Open local exports in both languages. Check numeric history, new failures and stopping the watch. |

At each stage check the site against source, test both languages and verify compatibility. Leave the user profile unchanged. Future decisions need feedback from other workloads.

### 2.0 · First-turn summaries

[The fit shortcut](automatic.md#english) runs local processing for a selected task. We compared three approaches over 40 sessions. Next, measure diagnosis and follow-up questions.

### 1.9 · Prepare data before the first turn

[Local preparation](prepare.md#english) handles JSONL, search and Git. [Session measurements](automatic.md#english) include answer checks.

### 1.8 · Repeatable tasks

[Three optional scripts](recipes.en.md#helpers) work without Codex. If you need help interpreting a result, share just the reviewed summary. [36 runs](large.md#english) show where running a tool inside a session costs extra tokens.

### 1.7 · Choose a skill and check its value

- **Selection.** [Start with one prompt](../README.md#start). If the task is unclear, Codex asks what you often do by hand. [Try the selection examples](selection.md#english) to see when to skip a skill.
- **Updates.** [Compare your installed skill with a repository copy](recipes.en.md#updates). Previewing changes leaves your files untouched. You choose whether to update.
- **Results.** [Open the saved A/B test](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-real). Check answer quality and evidence that the skill was read before [comparing usage and time](benchmark.md#english).

## Earlier releases

### 1.1 · From a task to a decision

[Quick start](../README.md#start) lets you keep **Choose for me** or describe your task. After the plan, **What next?** offers prompts to review the advice, apply one item, check the result or undo the change in the same chat.

**Next, test with first-time users.** Ask them to start from the README, choose a single project and copy a prompt without coaching. Give them a sample plan and ask how they would check one suggestion. Record where they needed help and whether they could tell when files might change.

**Client checks.** Before the v1.1 changes, [CLI 0.172.0 in GitHub Actions](verification.md#english) passed 18 scope and undo checks per runner on Windows, macOS and Linux. Each project received only its own and shared rule markers. WSL, Desktop and [model behavior in two chats](session.md#english) still need testing.

### 1.0 · First prompt and scope checks

In the [builder](../README.md#builder), choose **My profile**, **One project** or **Profile and project**. Pick a task and select **Copy prompt**. The first prompt asks for a plan without edits. Choosing both gives you separate plans.

[GitHub Actions](../.github/workflows/verify.yml) covers project tests on Linux, Windows and macOS, plus Chrome on Linux. We track [installed client results](verification.md#english) separately. The earlier local Linux run with CLI 0.172.0-alpha.2 passed all 18 scope and undo checks. That run could not confirm the rule markers.

**Clear instructions on GitHub in every release.** Check both languages. Can a first-time visitor find the prompt, see where to paste it and understand the expected reply? Can they try the example without private logs or model calls? Explain when files can change or a run can use the plan allowance. Check the links, screenshots and button names against the current app.

| Stage | What changes | Acceptance check |
|---|---|---|
| 0.7 · Advice | Start from a problem or a task. Explain one first step, its source and how to verify it. | A server and a UI get distinct checks with an optional manifest scan. Names alone can stay inconclusive. Keep project and profile separate. Flag MCP discrepancies and possible rule conflicts without disclosing private names. Test all languages, scopes and modes offline. Flag claims of edits in report-only replies and handle negations. Text alone never certifies a pass. |
| 0.8 · Evidence | Compare local summaries of matched runs. Record activation, quality, elapsed time, calls, tokens, missing attempts and the effect of removing one task. No automatic model runs. | Fixtures cover missing usage, mismatched conditions, regression and a gain without activation. Preserve unknowns, avoid double counting and withhold blanket recommendations in these cases. |
| 0.9 · Maintenance | Compare snapshots, flag duplicate MCP entries and match checksums. Share a task and reply style. A separate prompt requests a fresh report on the receiving computer. | Repeated imports leave local choices untouched. Shared files exclude paths, commands, secrets, trust and permissions. All 216 prompts matched in a local web server and file test. |
| 1.0 · Verification | Follow the [design checks](design.md#english) in both languages and test two projects in a temporary profile. | Undo one scope and preserve unrelated edits. Stop on a checksum mismatch. Keep simulated results separate from live client checks. |
