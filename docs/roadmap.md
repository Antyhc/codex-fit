# План развития Codex Fit

[English](#english) · [На главную](../README.ru.md) · [Что уже выпущено](../CHANGELOG.md)

<a id="v10"></a>
## 1.0 · Первый запрос и проверка настроек

В [конструкторе](../README.ru.md#builder) выберите «Мой профиль», «Один проект» или «Профиль и проект». Укажите задачу и нажмите «Скопировать запрос». Он попросит Codex составить план без правок. При выборе двух областей вы получите два плана.

| Что проверяем | Как узнать результат |
|---|---|
| Легко ли начать | Пройти путь от README до копирования на обоих языках. Сверить текст и интерфейс с [правилами оформления](design.md#check). |
| Сохраняются ли другие правки при отмене | На тестовых файлах отменить изменения профиля и проекта по отдельности. При несовпадении контрольных сумм остановиться. |
| Где видны настройки | [Проверить CLI](verification.md) во временном профиле с двумя проектами. На Linux прошли 18 проверок. Загрузка правил осталась неподтверждённой. |

[GitHub Actions](../.github/workflows/verify.yml) запускает тесты проекта на Linux, Windows и macOS, а на Linux ещё и проверяет страницу в Chrome. [Результаты для установленного Codex](verification.md#results) ведём отдельно.

**Дальше** повторим проверку CLI в Windows, WSL и macOS. Отдельно проверим загрузку правил и [поведение в двух новых чатах](session.md), в том числе в Desktop.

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

Для повторения см. [проверки](../CONTRIBUTING.md) и [два чата](session.md). Отдельно указывать, где проверены только примеры, а где запускался реальный клиент.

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
| Страница для сайта | [Сборка](../CONTRIBUTING.md#site) копирует только проверенный HTML. Все 216 запросов из файла и через локальный веб-сервер совпали. |

---

<a id="english"></a>
## Roadmap

[Home](../README.md) · [Shipped changes](../CHANGELOG.md#english) · [How to test](../CONTRIBUTING.md#english)

### 1.0 · First prompt and scope checks

In the [builder](../README.md#builder), choose **My profile**, **One project** or **Profile and project**. Pick a task and select **Copy prompt**. The first prompt asks for a plan without edits. Choosing both gives you separate plans.

[GitHub Actions](../.github/workflows/verify.yml) covers project tests on Linux, Windows and macOS, plus Chrome on Linux. We track [installed client results](verification.md#english) separately. All 18 scope and undo checks passed on Linux. Rule loading remains unconfirmed.

**Next** we’ll repeat the CLI checks on Windows, WSL and macOS, verify rule loading and try [two fresh chats](session.md#english) in the CLI and Desktop.

**Clear instructions on GitHub in every release.** Check both languages. Can a first-time visitor find the prompt, see where to paste it and understand the expected reply? Can they try the example without private logs or model calls? Explain when files can change or a run can use the plan allowance. Check the links, screenshots and button names against the current app.

| Stage | What changes | Acceptance check |
|---|---|---|
| 0.7 · Advice | Start from a problem or a task. Explain one first step, its source and how to verify it. | A server and a UI get distinct checks with an optional manifest scan. Names alone can stay inconclusive. Keep project and profile separate. Flag MCP discrepancies and possible rule conflicts without disclosing private names. Test all languages, scopes and modes offline. Flag claims of edits in report-only replies and handle negations. Text alone never certifies a pass. |
| 0.8 · Evidence | Compare local summaries of matched runs. Record activation, quality, elapsed time, calls, tokens, missing attempts and the effect of removing one task. No automatic model runs. | Fixtures cover missing usage, mismatched conditions, regression and a gain without activation. Preserve unknowns, avoid double counting and withhold blanket recommendations in these cases. |
| 0.9 · Maintenance | Compare snapshots, flag duplicate MCP entries and match checksums. Share a task and reply style. A separate prompt requests a fresh report on the receiving computer. | Repeated imports leave local choices untouched. Shared files exclude paths, commands, secrets, trust and permissions. All 216 prompts matched in a local web server and file test. |
| 1.0 · Verification | Follow the [design checks](design.md#english) in both languages and test two projects in a temporary profile. | Undo one scope and preserve unrelated edits. Stop on a checksum mismatch. Keep simulated results separate from live client checks. |
