# История изменений Codex Fit

[English](#english) · [На главную](../README.ru.md)

## v3.0.0 · 30 декабря 2026

- [Codex Fit Desktop](desktop.md) открывает один экспорт Doctor на вашем компьютере. Сравните до 100 снимков, сохраните копию со счётчиками или включите уведомление о новом сбое. Все три действия доступны без установки навыков.

## v2.8.0 · 30 декабря 2026

- [Сравнение повторов](usage.md#stability) показывает естественный разброс расхода и затраты токенов на принятый результат. На странице «Расход токенов» откройте раздел с повторами. В терминале добавьте --stability.

## v2.7.0 · 30 декабря 2026

- [Smart Wait](wait.md) ждёт завершения процесса, появления файла или проверки GitHub Actions вне чата. Отмена одного задания не скрывает ошибку в другом.

## v2.6.0 · 30 декабря 2026

- [Codex Fit Doctor](usage.md#doctor) разбирает один сохранённый запуск в браузере или терминале. Проверьте повторные чтения, проверки статуса, коды выхода и объём вывода. В экспорт попадают только числа и стандартные метки.

## v2.5.1 · 30 декабря 2026

- На сайте и в архиве команды обновления и создания снимка используют одну папку tools/. Сборка проверяет наличие файлов и отклоняет старые пути scripts/. Сохранённые навыки не меняются.

## v2.5.0 · 30 декабря 2026

- Все команды теперь в `tools/`. В сохранённых командах замените `scripts/` на `tools/` или [включите старые пути](recipes.md#legacy-commands).
- Убраны 33 дубликата. Английский каталог, установщик и офлайн-страница используют одни и те же файлы `skills/<name>/SKILL.md`. Русские инструкции остались в `recipes/`. Переустанавливать навыки не нужно.

## v2.4.1 · 30 декабря 2026

- Изображения, примеры и журнал изменений теперь находятся в `docs/`. Для запуска примеров из корня используйте `docs/examples/`. Например, `python3 -I -B docs/examples/log_demo.py`.
- Основной [README](../README.md) заменяет прежнюю страницу со ссылками на английскую версию. Удалены четыре устаревшие копии рецептов из офлайн-каталога 2.1. Пути установки навыков не изменились.

## v2.4.0 · 30 декабря 2026

- Codex сам подбирает навыки и инструменты без ограничения в три рекомендации. Можно одобрить весь набор навыков одним ответом или выбрать часть. Для программ нужно отдельное согласие.
- В [офлайн-интерфейсе](../Codex-Fit.html) доступны все 33 навыка и [Game Development](../recipes/profiles/game-development.ru.md). В терминале можно проверить план сразу для 33 явно перечисленных навыков.
- [Полная инструкция](START.md) и [отчёт](REPORT.md) перенесены в `docs/`, [руководство для участников](../.github/CONTRIBUTING.md) — в .github/.

## v2.3.0 · В подготовке

- В [каталоге](../recipes/README.ru.md) 33 навыка. [Сверка с заданием](../recipes/audit.md) отделяет подтверждённые требования от нарушенных и непроверенных. [Повторная проверка](../recipes/replay.md) помогает отличить регрессию от нестабильных прогонов.
- [Проверка задания](../recipes/task.md) уточняет, что должно сохраниться, чего избегать и что отложить до следующего этапа.
- [Game Development](recipes.md#game-development) предлагает четыре варианта для игры или редактора карт. Команда `catalog --lang ru --profile game-development` выводит подборку без установки. В ручном выборе HTML остаются 27 рецептов.

## v2.2.0 · В подготовке

- В [каталоге](../recipes/README.ru.md) теперь 31 навык. Добавили [проверку задания](../recipes/task.md), [передачу задачи в новый чат](../recipes/handoff.md), [план параллельной работы](../recipes/parallel.md) и [подбор параметров](../recipes/tune.md). Все четыре дают только ответ по текущему чату, без запуска инструментов и субагентов.
- [Проверка тестов](../recipes/coverage.md) ищет случаи, когда тесты пройдут даже при безусловном успехе. [Чек-лист ревью](../recipes/review.md) учитывает старые данные и сохранённые настройки.
- Ручной выбор в HTML сохранил 27 рецептов версии 2.1. Стартовый запрос и порядок установки прежние.

## v2.1.1 · В подготовке

- [Сравнение в терминале](usage.md#cli) с флагом `--output-stats` показывает объём вывода команд в байтах UTF-8 для A и B. Отдельно учитываются выводы свыше 16 КиБ и команды без данных о выводе. Без флага отчёт не меняется.

## v2.1.0 · 29 декабря 2026

- [Разработка на Python](development.md). Проверка временной папки, выбор функций по задаче, пропуск повторного вывода и компактные отчёты unittest с кодом завершения.
- В чате команда `fit ru dev` передаёт номера строк. Проверка `status --codex` показывает доверие к обработчику отдельно от наличия файла. После обновления перепроверьте шесть скриптов и обновите локальное подключение.
- [Парные запуски на четырёх задачах](development.md#results) с независимой проверкой исправлений.

## v2.0.0 · 29 декабря 2026

- [Команда fit](automatic.md) добавляет сводку до первого ответа Codex. Подключение только для выбранного проекта с проверкой файлов и отменой. В терминале доступны предварительный просмотр и разовый запрос.
- [40 реальных запусков](automatic.md#results) на тестовых данных. Шесть пар автоматической подготовки прошли проверку. Перехват команд отклонён из-за ошибок в пяти ответах из восьми.

## v1.9.0 · 29 декабря 2026

- [Подготовка запроса](prepare.md) до открытия Codex. Скрипт обрабатывает JSONL, результаты поиска и состояние Git локально. По умолчанию заменяет имена и пути обозначениями. Лимит в байтах проверяется до вывода.
- [Сценарий A/B](../tools/compare_prepared.py) разделяет замер текста и полноценные сессии Codex. Вариант со сводкой проходит проверку только при правильном ответе без команд.

## v1.8.0 · 29 декабря 2026

- Оставили один стартовый запрос и выбор по номеру. Уточнили описания трёх навыков на русском и английском.
- Добавили [скрипты для логов, поиска и Git](recipes.md#helpers). Они работают отдельно или устанавливаются с навыком по явному флагу `--with-tools`. Проверка обновлений и отмена учитывают оба файла.
- [36 новых запусков Codex](large.md) прошли проверку на тестовых данных. Скрипты дали короткую сводку, общий расход в сравнении с обычным Codex вырос на 31,73%. [На сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-large) можно сравнить задачи и проверить влияние описаний.

## v1.7.0 · 29 декабря 2026

- [Стартовый запрос](../README.ru.md#start) предлагает назвать одну частую задачу, если информации мало. В [каталоге](../recipes/README.ru.md) уточнили, когда пропускать шесть похожих навыков. Добавили [восемь проверок подбора](selection.md).
- [Проверка обновлений](recipes.md#updates) сравнивает установленные навыки со свежей копией без записи. Команда `updates --diff` показывает изменения одного навыка с проверкой исходного хеша.
- [56 реальных запусков Codex](benchmark.md) на тестовых данных. В подборе обе версии справились с 8 из 8 ситуаций. Стабильная экономия токенов не подтвердилась. В [интерактивном отчёте](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-real) отдельно показаны все попытки и сопоставимые пары.
- Добавили воспроизведение экспериментов, проверку эталонных ответов и раздельный учёт диагностики Git. Скрипты запускают модель только с `--run`.

## v1.6.0 · 29 декабря 2026

- В [каталоге](../recipes/README.ru.md) 27 навыков. Добавили план разрешения конфликтов Git, поиск похожего кода, описание PR, разбор покрытия, лицензий, плана SQL и сбоев CI, сортировку TODO, проверку асинхронного кода и чек-лист ревью. Дополнили проверку совместимости API и заметки между тегами.
- На [главной](../README.ru.md#start) остался один запрос. Появились пример разговора, четыре результата и [шесть воспроизводимых замеров](benefits.md). Ручной выбор на сайте теперь с поиском и семью группами.
- [План установки](recipes.md#terminal) показывает пользу навыка и пример вызова. Описали выбор нескольких навыков в `npx skills`, путь установки через `$skill-installer` и [обновление](recipes.md#update).
- Добавили проверки групп, поиска, синхронизации, замеров и установки. Команды установки требуют отдельного выбора.

## v1.5.1 · 29 декабря 2026

- [На главной](../README.ru.md#start) сразу видно, как одним запросом получить подборку из 17 навыков. Рядом есть [два примера](../README.ru.md#dialogue), [замеры](benefits.md) и статус проверок ветки `main`.
- [Каталог](../recipes/README.ru.md) помогает пропустить дубли и различить похожие задачи. Если контекста мало, Codex сначала просит один пример.
- [Установка через `npx skills` и `$skill-installer`](recipes.md#installers) теперь видна в начале инструкции. Перед запуском проверьте источник, содержимое и путь установки.

## v1.5.0 · 29 декабря 2026

- В [каталоге](../recipes/README.ru.md) теперь 17 навыков. Добавили разбор PR, поиск лишнего кода, проверку правки на утечку секретов, подготовку коммита и списка изменений, диагностику замедлений и сбоев тестов, план обновления зависимостей, сравнение настроек и проверку совместимости API.
- Сохранён [один стартовый запрос](../README.ru.md#start). В ручном выборе появились четыре группы. У каждого навыка есть условие пропуска и пример короткого ответа.
- [План установки](recipes.md#terminal) показывает новые файлы, вызов и команду отмены. Английские версии также доступны для [стандартных установщиков](recipes.md#installers).
- [Три примера](benefits.md) сравнивают размер полного текста и сводки в байтах и токенах.

## v1.4.0 · 29 декабря 2026

- В [README](../README.ru.md#start) и на сайте теперь один стартовый запрос. Codex сравнит профиль с [каталогом](../recipes/README.ru.md), объяснит до трёх полезных изменений и дождётся вашего выбора.
- Если Codex не открывает GitHub, [выберите рецепты вручную](https://codex-fit.aheadiguana64.chatgpt.site/#ru-recipes). В терминале [команда `catalog`](recipes.md) показывает, когда подходит каждый навык и когда его пропустить.

## v1.3.0 · 29 декабря 2026

- [Семь рецептов](../README.ru.md#recipes) теперь показывают, что лучше вернуть в чат и какие подробности пропустить. Добавлены разбор стектрейса и проверка тестов для конкретной правки.
- [На первом экране](../README.ru.md#start) видны имя навыка и путь к файлу. Первый запрос просит короткий план. После проверки можно сохранить выбранные навыки во всех проектах или в одном.
- [Команда `plan`](recipes.md) показывает, какие файлы появятся, как вызвать навык и как его убрать.

## v1.2.0 · 29 декабря 2026

- [Выберите 1–3 процедуры](../README.ru.md#start) для разбора логов, поиска по коду, проверки формы, поиска вызовов или проверки перед коммитом. Можно добавить описание своей задачи.
- Первый запрос содержит [короткую инструкцию](REPORT.md) и только выбранные процедуры. Codex предложит план и отметит, что уже работает.
- Вторым запросом можно [сохранить нужные процедуры](recipes.md) для всех проектов или одного. Есть и вариант для терминала с проверкой и отменой. Прежние режимы доступны в расширенной настройке.

## v1.1.1 · 28 декабря 2026

- [Начните с одного запроса](../README.ru.md#start). Профиль и автоматический подбор уже выбраны. Остальные варианты раскрываются по желанию. Пример ответа виден сразу в README.
- Перед проверкой Codex должен назвать цель, область, режим и точку остановки. Для режима «Только отчёт» конструктор и [запрос из README](REPORT.md) используют шаги 1–3. Синхронизация обнаруживает пропущенные и дублирующиеся разделы.

## v1.1.0 · 28 декабря 2026

- [Опишите свою задачу](../README.ru.md#start) или оставьте «Подберите за меня». Можно объединить несколько задач, выбрать приоритет и увидеть, что Codex проверит первым.
- После плана откройте «Что дальше?». Подготовьте сообщение в тот же чат, чтобы оценить совет, согласовать одну правку, проверить результат или обсудить отмену. В файл для коллеги попадут только основная задача и формат ответа.
- В [примере расхода](../README.ru.md#usage) видно, как одна задача меняет вывод. В [примере настроек](../README.ru.md#settings) видно, какие файлы удалось сверить с записью об изменениях.
- Обновлены тексты, подсказки и снимки экрана на двух языках. Добавлены светлая и тёмная темы с выбором по настройкам системы.
- [Проверка CLI](verification.md#results) в GitHub Actions охватывает Windows, macOS и Linux. Она проверяет разделение правил двух проектов без обращения к модели.

## v1.0.0 · 28 декабря 2026

- В [конструкторе](../README.ru.md#builder) выберите, что проверить и с чем помочь. Первый запрос просит только план. Режимы с правками находятся в разделе «Подробная настройка».
- [Правила для GitHub и интерфейса](design.md) показывают, как проверить первый шаг, читаемость, управление с клавиатуры и восстановление после ошибки.
- [Проверка установленного CLI](verification.md#results) показала, что в Linux настройки двух тестовых проектов остаются раздельными при добавлении и отмене. Загрузку правил подтвердить не удалось. Для других систем и Desktop результат пока неизвестен.
- Добавлены тесты отмены на вымышленных данных и [проверки GitHub Actions](../.github/workflows/verify.yml) для Linux, Windows и macOS. На Linux предусмотрена проверка обеих версий страницы в Chrome.

## v0.9.0 · 27 декабря 2026

- [Сравнить настройки](maintenance.md) показывает, какие файлы изменились после обновления и какие команды видны теперь. Совпадающие записи MCP можно найти по номерам. Сверка с SHA256SUMS предупредит, если файл изменился ещё раз.
- [Перенести выбор](maintenance.md#share) позволяет передать задачу и формат ответа. Коллега увидит разницу и сам выберет область проверки. Импорт сохраняет его собственные настройки.
- На [главной](../README.ru.md) один запрос для начала и четыре варианта в таблице. Для каждого есть пример. [Копия для сайта](../.github/CONTRIBUTING.md#site) собирается из того же HTML.

## v0.8.0 · 27 декабря 2026

- В [Codex-Fit.html](../Codex-Fit.html) появилась вкладка «Сравнить расход». Можно открыть вымышленный пример, ввести числа или выбрать два сохранённых файла. Всё работает локально без запуска модели.
- [Отчёт](usage.md) показывает общий расход, ввод без кеша, разброс и влияние каждой задачи. Он отмечает пропуски, разные условия, ошибки и отсутствие ожидаемого вызова. Для терминала есть `node tools/compare.cjs --demo`.
- В выгрузку входят показатели, статусы и номера задач. Тексты команд, имена файлов и содержимое журналов остаются за её пределами.
- На [главной](../README.ru.md) теперь два коротких пути и один запрос для первого запуска. Остальные варианты можно раскрыть. Добавили [проверку понятности текста](roadmap.md#clarity) перед каждым выпуском.

## v0.7.0 · 27 декабря 2026

- В автономном конструкторе можно начать с проблемы или задачи. Всего 12 сценариев. В запрос входят выбранные разделы инструкции и общие ограничения. Первый запуск по умолчанию заканчивается планом.
- [Диагностика](check.md#profile) объясняет одну проверку в `next_check` и отмечает расхождения в снимках MCP. В проекте скрипт отдельно показывает наличие файлов правил. Одного расширения TypeScript для совета проверить интерфейс недостаточно.
- С разрешения пользователя [флаг --package-json](check.md#project) позволяет уточнить роль приложения без запуска команд. Содержимое манифеста остаётся локальным.
- [Сравнение ответов](session.md) предупреждает о возможной установке, правках, запуске тестов и выходе за пределы проекта. Нужна сверка истории действий.
- Добавлен [план развития](roadmap.md) с критериями проверки каждого этапа.

## v0.6.0 · 27 декабря 2026

- Для первого запуска достаточно одного запроса. В README показан пример плана для профиля и проекта. Английская версия открывается первой, русская доступна по ссылке вверху.
- Неизвестная версия клиента ограничивает работу отчётом. В режиме «Без установок» запрещены вызовы пакетных менеджеров. Без проверенной записи для отката допустим только обезличенный diff в чате.
- В HTML и команде `check_session.py compare` можно сопоставить два готовых ответа. Для проверки входных данных CLI появился флаг `profile.py --probe-cli`. Наличие файла, входные данные и поведение в чате проверяются отдельно.

## v0.5.0 · 21 декабря 2026

- В конструкторе три режима. При выборе отчёта в запрос входят только шаги 1–3. Можно согласовать правки без установок.
- В плане нужны версия клиента, источник и отличия. Новые override-файлы требуют обоснования и согласия. При сомнении в откате Codex должен оставить файлы как есть и показать обезличенный diff.
- [Тест двух чатов](session.md) различает нарушения и нехватку данных. Поддерживаются ручная сверка и локальные журналы CLI. До сверки успех не засчитывается.
- Профиль показывает перекрытие правил. Для проверки одного существующего правила доступен [режим --check-prefix](check.md#prefix). Дополнительные программы вынесены в [справочник](optional.md).

## v0.4.0 · 21 декабря 2026

- Появился [пример записи об изменениях](examples/rollback/changes.md). Если приватная папка недоступна, можно выбрать проверенную историю версий либо получить план без правок.
- Конструктор предупреждает о возможных пропусках. Инструкции требуют сверить версию клиента и проверить отличия до правок.
- [Диагностика](check.md#profile) различает файл и совпадение текста в выводе CLI. В Python 3.10 можно использовать установленный tomli с `-I`. Без него скрипт объясняет пропуск.
- [Тест двух чатов](session.md) помогает отдельно оценить поведение. При разработке проверены сценарии оценивания на образцах ответов. Запуск с моделью не подтверждён.

## v0.3.0 · 21 декабря 2026

Первая редакция с явным номером. Он относится к тексту инструкции. Версию клиента проверяйте отдельно командой `codex --version`.

- В длинной переписке Codex начинает с короткого пересказа, перед правками подтверждает границы, доступные средства и выбранные изменения.
- Для каждой области требуется отдельная запись для отката с `changes.md` и `SHA256SUMS`. В режиме «Только отчёт» папки не создаются.
- Конструктор начинает с отчёта, показывает ограничения, версию и длину до копирования.
- Диагностика различает файлы профиля и снимок MCP из CLI. [Условия проверки](../README.md#compatibility).

<a id="english"></a>
## v3.0.0 · December 30, 2026

- [Codex Fit Desktop](desktop.md#english) opens one local Doctor export. Review up to 100 snapshots, save a copy of the counters or opt into alerts for new failures. No skill installation required.

## v2.8.0 · December 30, 2026

- [Repeat checks](usage.md#stability-en) show within-setting variability and tokens per accepted result. Open the repeat section under Token usage or add --stability in the terminal.

## v2.7.0 · December 30, 2026

- [Smart Wait](wait.md#english) waits outside chat for a process, file or GitHub Actions run. A cancelled job cannot hide a failure in another job.

## v2.6.0 · December 30, 2026

- [Codex Fit Doctor](usage.md#doctor-en) checks a single saved run in the browser or terminal. Look for repeated reads, status checks, unsuccessful commands and large outputs. The export contains only counts and fixed labels.

## v2.5.1 · December 30, 2026

- The website and ZIP use the same tools/ paths for update checks and snapshots. The site build rejects missing command files and old scripts/ paths. Installed skills stay unchanged.

## v2.5.0 · December 30, 2026

- All commands now live in `tools/`. Replace `scripts/` with `tools/` in saved commands or [enable the old paths](recipes.en.md#legacy-commands).
- Removed 33 duplicates. The English catalog, installer and offline page share the same `skills/<name>/SKILL.md` sources. Russian instructions stay in `recipes/`. Existing installations need no changes.

## v2.4.1 · December 30, 2026

- Images, examples and the changelog now live in `docs/`. Run examples from the repository root using `docs/examples/`, for instance `python3 -I -B docs/examples/log_demo.py`.
- The main [README](../README.md) replaces the old English links page. Removed four obsolete recipe copies from the 2.1 offline picker. Skill installation paths are unchanged.

## v2.4.0 · December 30, 2026

- Codex picks relevant skills and tools without a three-item limit. Approve the recommended skills in one reply or choose a subset. Additional software needs separate approval.
- The [offline picker](../Codex-Fit.html) includes all 33 skills and [Game Development](../recipes/profiles/game-development.md). The CLI accepts all 33 explicit skill IDs in one plan.
- The [setup](START.en.md) and [report](REPORT.en.md) guides now live in `docs/`. The [contribution guide](../.github/CONTRIBUTING.md#english) moved to .github/.

## v2.3.0 · Unreleased

- The [catalog](../recipes/README.md) now offers 33 skills. [Feature Audit](../skills/codex-fit-audit-features/SKILL.md) separates verified, failed and unverified requirements. [Regression Replay](../skills/codex-fit-compare-replays/SKILL.md) helps distinguish regressions from unstable runs.
- [Task Check](../skills/codex-fit-check-task/SKILL.md) identifies what to preserve, what to avoid and what to defer before implementation.
- [Game Development](recipes.en.md#game-development) lists four candidates for a game or map editor. Use `catalog --lang en --profile game-development` to print the shortlist without installing anything. The HTML picker keeps its 27 recipes.

## v2.2.0 · Unreleased

- The [catalog](../recipes/README.md) now offers 31 skills. [Task Check](../skills/codex-fit-check-task/SKILL.md), [Session Handoff](../skills/codex-fit-prepare-handoff/SKILL.md), [Parallel Plan](../skills/codex-fit-plan-parallel-work/SKILL.md) and [Parameter Tuning](../skills/codex-fit-tune-parameters/SKILL.md) use only the current chat and return advice without running tools or launching subagents.
- [Negative checks](../skills/codex-fit-check-test-coverage/SKILL.md) flag tests that would pass even if the code always reported success. The [review checklist](../skills/codex-fit-review-checklist/SKILL.md) checks compatibility with existing data and saved settings.
- The HTML picker keeps the 27 recipes from 2.1. The starter prompt and installation flow are unchanged.

## v2.1.1 · Unreleased

- The [terminal comparison](usage.md#command-output-sizes) now accepts `--output-stats` to measure command output in UTF-8 bytes for A and B. It counts outputs over 16 KiB and missing results separately. The default report is unchanged.

## v2.1.0 · December 29, 2026

- [Python development](development.md#english). Probe temporary storage, select relevant definitions, skip unchanged output and compact unittest failures with the exit status.
- The `fit dev` chat command supplies line ranges. `status --codex` checks hook trust separately from file presence. Review the six scripts and refresh the local installation after updating.
- [Paired editing sessions on four tasks](development.md#results) with independent checks of each patch.

## v2.0.0 · December 29, 2026

- [The fit shortcut](automatic.md#english) prepares a summary before the first answer. Project-only setup includes file checks and undo. Preview or ask once from the terminal.
- [40 real CLI sessions](automatic.md#english) on synthetic fixtures. All six automatic preparation pairs passed. Rejected command rewriting after five incorrect answers in eight attempts.

## v1.9.0 · December 29, 2026

- [Prepare a prompt](prepare.md#english) from JSONL, search results or Git before starting Codex. Local processing replaces paths and error codes with aliases by default and checks the byte limit before printing.
- [Paired runner](../tools/compare_prepared.py) separates payload measurements from live Codex sessions. The prepared arm must answer correctly without running commands.

## v1.8.0 · December 29, 2026

- Kept the single prompt and numbered choice. Refined three skill descriptions in English and Russian.
- Added [standalone tools for logs, search and Git](recipes.en.md#helpers). Only the explicit `--with-tools` option bundles a tool. Update checks and undo verify both files.
- [36 new Codex runs](large.md#english) passed on synthetic inputs. Helpers produced short summaries. Total tokens rose 31.73% compared with plain Codex. [Compare tasks and description tests](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-large).

## v1.7.0 · December 29, 2026

- The [starter prompt](../README.md#start) asks for one recurring task when needed. The [catalog](../recipes/README.md) clarifies when to skip six overlapping skills. Added [eight selection checks](selection.md#english).
- [Check for updates](recipes.en.md#updates) compares installed skills with a fresh local copy without writing files. `updates --diff` checks the original hash before showing changes to one skill.
- [56 real Codex sessions](benchmark.md#english) on synthetic fixtures. Both versions handled all eight selection cases. No reliable token savings emerged. The [interactive report](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-real) separates all attempts from comparable pairs.
- Added reproducible experiments, answer keys and separate checks for Git diagnostics. Only `--run` launches a model.

## v1.6.0 · December 29, 2026

- The [catalog](../recipes/README.md) now offers 27 skills. Additions cover Git conflict planning, similar code, PR descriptions, coverage reports, licenses, SQL plans, TODOs, CI failures, async code and review checklists. API compatibility and release notes between tags now have more precise checks.
- The [README](../README.md#start) keeps one prompt and adds a sample conversation, four outcomes and [six reproducible measurements](benefits.md#english). The manual picker now has search and seven task groups.
- [Installation plans](recipes.en.md#terminal) show each skill’s benefit and an example invocation. Documented multiple selections with `npx skills`, the destination used by `$skill-installer` and [how to update](recipes.en.md#update).
- Added checks for grouping, search, synchronization, measurements and installation. Installing still requires a separate choice.

## v1.5.1 · December 29, 2026

- The [README](../README.md#start) shows how one prompt narrows down 17 skills. It includes [two examples](../README.md#dialogue), [reproducible measurements](benefits.md#english) and a live `main` check badge.
- The [catalog](../recipes/README.md) helps distinguish similar tasks, skip duplicates and ask for an example when the user's needs are unclear.
- [Installation with `npx skills` and `$skill-installer`](recipes.en.md#installers) is easier to find. Check the source, skill text and destination before installing.

## v1.5.0 · December 29, 2026

- The [catalog](../recipes/README.md) now has 17 skills. New recipes cover PR summaries, unused code, diff safety, commit messages, changelogs, performance, failing tests, dependency upgrades, configuration comparisons and API compatibility.
- The [start page](../README.md#start) keeps one prompt. Manual selection has four groups. Each skill explains when to skip it and shows a concise answer.
- The [install plan](recipes.en.md#terminal) shows new files, invocation and undo. English copies also support [standard installers](recipes.en.md#installers).
- [Three examples](benefits.md#english) compare full text with summaries in bytes and tokens.

## v1.4.0 · December 29, 2026

- The [README](../README.md#start) and website now share one starter prompt. Codex compares your profile with the [catalog](../recipes/README.md), explains up to three useful changes and waits for your choice.
- If Codex can’t open GitHub, [choose recipes manually](https://codex-fit.aheadiguana64.chatgpt.site/#en-recipes). In a terminal, [`catalog`](recipes.en.md) shows when each skill fits and when to skip it.

## v1.3.0 · December 29, 2026

- [Seven recipes](../README.md#recipes) show what to include in chat and what to leave out. New recipes cover stack traces and tests for a specific change.
- [The first screen](../README.md#start) previews the skill name and file path. The first prompt requests a short plan. After review, save selected skills for all projects or one.
- [The `plan` command](recipes.en.md) shows which files will be created, how to call each skill and how to undo setup.

## v1.2.0 · December 29, 2026

- [Pick 1–3 recipes](../README.md#start) for log analysis, code search, form testing, finding call sites or reviewing staged changes. Add a task description if you like.
- The first prompt includes a [short guide](REPORT.en.md) and only the selected recipes. Codex suggests a plan and flags what already works.
- Use a follow-up to [save the recipes you want](recipes.en.md) for all projects or one. The command-line option includes a preview and undo. Previous modes are available under Advanced settings.

## v1.1.1 · December 28, 2026

- [Start with one prompt](../README.md#start). My profile and Choose for me are preselected. Expand the options to personalize the prompt. See a sample plan directly in the README.
- The prompt asks Codex to state its goal, scope, mode and stopping point before checks. Both the builder and [README prompt](REPORT.en.md) use only steps 1–3 for reports. Sync rejects missing or duplicate sections.

## v1.1.0 · December 28, 2026

- [Describe your task](../README.md#start) or keep **Choose for me**. Combine tasks, pick a priority and see what Codex will check first.
- After the plan, use **What next?** to review advice, prepare one edit for approval, check the result or discuss undoing it in the same chat. Only the main task and reply format go into a shared file.
- The [usage example](../README.md#usage) shows when one task reverses the conclusion. The [settings example](../README.md#settings) identifies which changed files match the record.
- Updated both guides, screenshots and in-app help. Follow the system theme or switch between light and dark.
- The [CLI check](verification.md#english) on Windows, macOS and Linux inspects the rule markers supplied to two projects without calling a model.

## v1.0.0 · December 28, 2026

- Choose a scope and a task in the [builder](../README.md#builder). Your first prompt asks for a plan only. To review modes that allow edits, open **Advanced settings**.
- The [GitHub and interface guidelines](design.md#english) cover first use, readability, keyboard controls and recovery from errors.
- The [installed CLI check](verification.md#english) confirmed separate project settings during setup and undo on Linux. Rule loading remains unconfirmed. Other systems and Desktop still need testing.
- Added rollback tests with synthetic data and a [GitHub Actions workflow](../.github/workflows/verify.yml) for Linux, Windows and macOS. The Linux job also checks both languages in Chrome.

## v0.9.0 · December 27, 2026

- [Compare settings](maintenance.md#english) highlights file changes, command visibility and matching MCP entries. Compare both snapshots with a change record to spot later edits.
- [Share preferences](maintenance.md#sharing) exports a task and reply style. Recipients choose their scope and get a new report-only prompt without changing their own settings.
- The [home page](../README.md) starts with one prompt and a table of four tasks. The [static build](../.github/CONTRIBUTING.md#site) uses the same HTML as the download.

## v0.8.0 · December 27, 2026

- Open **Compare usage** in [Codex-Fit.html](../Codex-Fit.html). Try a fictional example, enter counts or select two saved files. The comparison works offline without model calls.
- The [report](usage.md#english) shows totals, uncached input, spread and the effect of removing each task. It flags gaps, different conditions, failed checks and missing tool calls. For the terminal try `node tools/compare.cjs --demo`.
- Export includes metrics, statuses and numbered tasks. It excludes commands, file names and raw logs.
- The [home page](../README.md) offers two starting points and a single first prompt. Other options expand on demand. [Clarity checks](roadmap.md#english) now apply to every release.

## v0.7.0 · December 27, 2026

- Choose from 12 problems and tasks in the offline builder. Prompts keep the selected sections and shared safeguards. The default first run stops at a plan.
- [Diagnostics](english.md) explain one suggestion in `next_check` and flag MCP discrepancies. Project scans show rule file presence separately. A TypeScript extension alone no longer triggers UI advice.
- Opt in to [--package-json](english.md#project) to refine project hints. Manifest contents stay local and package scripts never run.
- [Reply checks](session.md#english) flag possible installs, edits, tests and cross-project changes. Review the action history for confirmation.
- Added a [roadmap](roadmap.md#english) with acceptance checks.

## v0.6.0 · December 27, 2026

- English and Russian quick starts show an example plan for both scopes. English is now the default.
- Unverified versions limit the request to a report. No installs excludes package managers. Without a verified rollback record, edits stop at a redacted diff.
- Compare existing replies in the offline builder or with `check_session.py compare`. The optional `profile.py --probe-cli` checks CLI input separately from files on disk and observed behavior.

## v0.5.0 · December 21, 2026

- Report only sends the first three steps. No installs allows approved settings changes without downloads or updates.
- Plans state the client version, source and differences. Unsafe rollback stops edits at a redacted diff. New override files need justification and approval.
- The two-chat check supports local CLI event logs and requires manual review. Profile diagnostics flag shadowed guidance and can compare a known prefix against one observed reply.

## v0.4.0 · December 21, 2026

- Added a sample record, a verified local history alternative and a plan-only fallback.
- The builder warns about missed steps. Both prompts check client compatibility before changes.
- Profile diagnostics now separate disk and CLI evidence, warn about Windows and WSL and support optional Tomli on Python 3.10 with `-I`.
- Added a [two-chat test](session.md#english) and offline checks of its scoring logic. A live model run remains unverified.

## v0.3.0 · December 21, 2026

First explicitly versioned prompt. Check the client separately with `codex --version`.

- Long chats start with a recap. Before edits, confirm scope, existing tools and selected changes.
- Each approved scope requires a separate rollback folder with `changes.md` and `SHA256SUMS`. Report-only mode creates no folders.
- The builder defaults to Report only and shows limits, version and character count before copying.
- Profile diagnostics separate local files from the optional CLI snapshot. [Test conditions](../README.md#compatibility).
