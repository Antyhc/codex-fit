# Codex Fit [![Проверки Codex Fit](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml/badge.svg?branch=main&event=push)](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

**🌐 [Read in English](README.md)**　·　[Как начать](#start)　·　[Все рецепты](#recipes)　·　[Если ссылка не открывается](#offline)

<a id="start"></a>
**Один запрос — и Codex подберёт навыки под ваши задачи.** В каталоге 27 готовых навыков для работы с кодом, логами, SQL и тестами.

**[Шесть примеров с замерами](docs/benefits.md)** · Лог из 10 000 строк сократили со **139 006 до 35** токенов, результаты поиска — с **2 033 до 30**. Считали только текст для чата.

## Чем это отличается от обычного списка навыков?

1. **Скопируйте запрос** кнопкой в углу блока и вставьте в новый чат Codex на компьютере. Скачивать ничего не нужно.
2. **Codex проверит, что уже есть**, пропустит дубли и предложит до трёх навыков. Если нужно, спросит о вашей работе.
3. **Выберите по номеру**, что сохранить для всех проектов. Если всё нужное уже настроено, можно на этом закончить.

```text
Сверь мой профиль Codex (skills, AGENTS.md, config.toml) и инструменты с каталогом
https://github.com/Antyhc/codex-fit/blob/main/recipes/README.ru.md
Не открывай проекты, не раскрывай секреты и не запускай код из репозитория.
Если ссылка не работает, попроси каталог. Если задачи неясны, спроси меня.
Предложи до 3 навыков без дублей. Пронумеруй их и объясни пользу.
Ничего не меняй и не ставь до моего выбора по номерам.
Сохрани только выбранное для всех проектов. Программы согласуй отдельно.
Проверь результат и покажи, как отменить.
```

> Codex может пропустить шаг. Если он просит разрешение на установку до вашего выбора, отклоните запрос.

<a id="dialogue"></a>
### Как может пройти разговор

> **Вы** · Часто ищу ошибки в логах и готовлю описания PR. Поиск по коду уже есть.
>
> **Codex** · Поиск пропускаю. Предлагаю два навыка.<br>
> **1. Разбор логов** — сколько раз встретилась каждая ошибка и в каких строках.<br>
> **2. Описание PR** — что изменилось, что проверили и какие остались риски.<br>
> Какие сохранить для всех проектов?
>
> **Вы** · Установи только пункт 1.

### Типичные результаты

| Задача | Пример ответа |
|---|---|
| Лог из 10 000 строк | Три ошибки. `E_IO` в строках 1 и 5 000, `E_Карта` в строке 10 000. |
| 102 совпадения по `retry_limit` | Границы заданы в `src/retry.py:1–2`. В `tests/test_retry.py:4–103` проверяются 100 значений. |
| Разбор PR | В `src/retry.py:2` лимит повторов вырос с 5 до 10. Изменились 44 проверки. Тесты не запускались. |
| Восемь сбоев тестов | В шести случаях не найден `rates.csv`, ещё в двух ожидали 3, получили 5. Сначала проверьте наличие файла. |

[Повторить замеры](docs/benefits.md#repeat-ru) · Для лога это 139 006 токенов целиком и 35 в сводке. Общий расход сессии зависит от того, как Codex обработает данные.

<img src="assets/plan-ru.svg" width="540" alt="Пример плана на тестовом логе из 10 000 строк. Codex пропускает поиск и ждёт разрешения добавить разбор логов.">

<a id="builder"></a>
### Удобнее через сайт?

[![Один запрос. Codex подберёт навыки под ваши задачи. Открыть Codex Fit.](assets/cover-ru.svg)](https://codex-fit.aheadiguana64.chatgpt.site/#ru)

На [сайте](https://codex-fit.aheadiguana64.chatgpt.site/#ru) кнопка **Скопировать запрос** даёт тот же текст. Там же можно выбрать навыки для одного проекта.

<details>
<summary>Хочу выбрать рецепты вручную или настроить только один проект</summary>

Нажмите [Выбрать рецепты вручную](https://codex-fit.aheadiguana64.chatgpt.site/#ru-recipes). Найдите навык по слову или откройте одну из семи групп. Отметьте 1–3 рецепта, укажите область и скопируйте запрос. После плана нажмите **Выбрать навыки** и отправьте второй запрос в тот же чат. В этом режиме тексты рецептов уже внутри, доступ к GitHub из Codex не требуется.

![На сайте можно сразу скопировать общий запрос или перейти к ручному выбору.](assets/start-ru.webp)

[Установка через терминал, проверка и отмена](docs/recipes.md) · [Каталог для подбора](recipes/README.ru.md)

</details>

<a id="recipes"></a>
## 27 рецептов для Codex

Для разовой задачи откройте рецепт и отправьте его в чат. Для регулярной работы сохраните его как навык.

| Задача | Навыки |
|---|---|
| Логи и ошибки CI | [Логи](recipes/logs.md) · [Стектрейс](recipes/trace.md) · [Сбои CI](recipes/ci.md) |
| Тесты и покрытие | [Формы](recipes/form.md) · [Сбои тестов](recipes/failed.md) · [Пропущенные сценарии](recipes/coverage.md) · [Отчёт о покрытии](recipes/report.md) |
| Поиск по коду | [Поиск в коде](recipes/search.md) · [Вызовы функций](recipes/calls.md) · [Неиспользуемый код](recipes/unused.md) · [Похожий код](recipes/similar.md) · [TODO и FIXME](recipes/todo.md) |
| Pull request и ревью | [Разбор правки](recipes/diff.md) · [Описание PR](recipes/pr.md) · [Чек-лист ревью](recipes/review.md) · [Безопасность правки](recipes/secrets.md) |
| Git и релизы | [План решения конфликтов](recipes/conflicts.md) · [Перед коммитом](recipes/precommit.md) · [Сообщение коммита](recipes/commit.md) · [Заметки к выпуску](recipes/changelog.md) |
| Скорость и асинхронность | [Замедления и запросы N+1](recipes/perf.md) · [План SQL](recipes/sql.md) · [Асинхронный код](recipes/async.md) |
| API и зависимости | [Изменения API](recipes/api.md) · [JSON и XML](recipes/config.md) · [Обновление зависимостей](recipes/deps.md) · [Лицензии](recipes/licenses.md) |

[Когда пригодится каждый навык и когда его пропустить](recipes/README.ru.md)

## Почему навыки вместо AGENTS.md

- Общие правила для всех задач оставьте в `AGENTS.md`.
- Codex загружает инструкции поэтапно. Сначала ему доступен список навыков.
- Полный `SKILL.md` он читает, когда выбирает навык сам или вы вызываете его по имени.
- Так вы экономите токены на инструкциях для задач, которых в чате нет. [Как работают навыки Codex](https://developers.openai.com/codex/skills/)

## Как установить

1. **В чате** · [Скопируйте запрос](#start) и выберите, какие навыки добавить для всех проектов.
2. **В терминале** · [Посмотрите план](docs/recipes.md#terminal). В скачанной папке выполните `python3 -I -B scripts/recipes.py plan --lang ru --global logs`. Сверьте пути и команду отмены. Для установки отдельно запустите `enable`.
3. **Через установщик** · Английские версии можно добавить через [`npx skills`](docs/recipes.md#npx) или [`$skill-installer`](docs/recipes.md#skill-installer).

> [!WARNING]
> Сначала выберите навыки, прочитайте их `SKILL.md` и проверьте место установки. Даже просмотр списка через `npx` может загрузить и запустить стороннюю программу. `$skill-installer` сохраняет навык в профиль.

<details>
<summary>Установить один или два выбранных навыка через npx</summary>

Запустите **одну** команду в корне проекта, только если доверяете установщику. Если нужен только разбор логов

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs -a codex
```

Для разбора логов и подготовки описаний PR вместе

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs --skill codex-fit-draft-pr -a codex
```

</details>

В новом чате попробуйте `$codex-fit-analyze-logs Найди частые ошибки в app.log`.

[Как обновить выбранные навыки](docs/recipes.md#update) · [Проверка](docs/recipes.md#check)

<a id="faq"></a>
## Частые вопросы

[Расход токенов](#usage) · [Изменения](#settings) · [Поделиться](#share) · [Режимы работы](#profile) · [Помощь](https://codex-fit.aheadiguana64.chatgpt.site/#ru-help)

<details>
<summary><strong>Как выбрать между профилем и проектом?</strong></summary>

Основной запрос сохраняет выбранные навыки для всех проектов. В [ручном режиме](https://codex-fit.aheadiguana64.chatgpt.site/#ru-recipes) выберите **Все проекты**, чтобы сохранить навык в `~/.agents/skills/`, или **Один проект** для `.agents/skills/` в корневой папке репозитория. Чтобы получить два отдельных плана, откройте [настройку профиля](https://codex-fit.aheadiguana64.chatgpt.site/#ru-profile) и выберите **Профиль и проект**.

</details>

<details>
<summary><strong>Куда попадает описание задачи? Когда расходуются токены?</strong></summary>

Браузер добавляет описание в запрос. На сайт и в файл для коллеги этот текст не попадает. Уберите секреты и личные данные перед отправкой в Codex.

Копирование и просмотр примеров не расходуют токены Codex. Каждый отправленный в чат запрос расходует ваш лимит.

</details>

<a id="usage"></a>
<details>
<summary><strong>Как узнать, стал ли Codex тратить меньше токенов?</strong></summary>

[Расход токенов → Посмотреть пример](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage-demo). На четырёх вымышленных задачах расход снизился на 16,67%. Без четвёртой задачи расход вырос на 4,55%. В этой задаче нет записи о запуске инструмента. Приписывать ему экономию рано.

![Четыре вымышленные задачи и вклад каждой в итог.](assets/usage-ru.webp)

[Как сравнить свои запуски](docs/usage.md) · [Открыть «Расход токенов»](https://codex-fit.aheadiguana64.chatgpt.site/#ru-usage)

</details>

<a id="settings"></a>
<details>
<summary><strong>Что изменилось после обновления?</strong></summary>

[Изменения → Посмотреть пример](https://codex-fit.aheadiguana64.chatgpt.site/#ru-settings-demo). В примере правка `AGENTS.md` совпала с записью. В `config.toml` стоит проверить два одинаковых подключения.

![Сравнение двух снимков с предупреждением о повторе.](assets/maintenance-ru.webp)

[Как сделать два снимка](docs/maintenance.md) · [Открыть «Изменения»](https://codex-fit.aheadiguana64.chatgpt.site/#ru-settings)

</details>

<a id="share"></a>
<details>
<summary><strong>Как передать свой выбор коллеге?</strong></summary>

1. В [настройке профиля](https://codex-fit.aheadiguana64.chatgpt.site/#ru-profile) откройте **Выбрать проект или описать задачу** и выберите основную задачу.
2. **В той же вкладке** откройте **Поделиться**. Сверьте задачу, выберите формат ответа и нажмите **Скачать файл · JSON**.
3. Передайте только `Codex-Fit-preferences.json`. Коллега откроет его в разделе [Поделиться](https://codex-fit.aheadiguana64.chatgpt.site/#ru-share) на своём компьютере.

В файл попадут только основная задача из списка и формат ответа. Описание из поля **Моя задача**, пути, права и снимки останутся у вас.

![Перенос задачи и формата ответа без истории, настроек доступа и путей.](assets/transfer-ru.webp)

[Что именно попадёт в файл](docs/maintenance.md#share)

</details>

<a id="profile"></a>
<details>
<summary><strong>Какой режим выбрать?</strong></summary>

Откройте раздел [Расширенная настройка](https://codex-fit.aheadiguana64.chatgpt.site/#ru-advanced).

- **Только отчёт** — получить план и остановиться.
- **Без установок** — разрешить только согласованные правки настроек.
- **С установками** — согласовать каждую установку отдельно.

Если версия клиента неизвестна или непонятно, как вернуть прежние настройки, оставьте **Только отчёт**. Перед подключением сервера MCP проверьте доступ к файлам, командам и сети.

Сохраните путь к записи изменений. Если файл с тех пор редактировали, сравните версии перед отменой.

![Расширенная настройка с выбором задачи и режима.](assets/builder-ru.webp)

[Проверить профиль](docs/check.md#profile) · [Проверить проект](docs/check.md#project) · [Два новых чата](docs/session.md) · [Как отменить правку](docs/check.md#undo)

</details>

<a id="offline"></a>
## Если Codex не открывает GitHub

Вставьте в тот же чат [каталог](recipes/README.ru.md). После выбора приложите только нужные файлы из таблицы. Для работы без ссылок откройте [ручной выбор](https://codex-fit.aheadiguana64.chatgpt.site/#ru-recipes) или сохраните страницу заранее.


Скачайте [Codex-Fit.html](Codex-Fit.html) кнопкой **Download raw file** и откройте двойным щелчком. Для скриптов и примеров есть [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip).

<details>
<summary>Или составьте запрос вручную</summary>

Выберите один вариант ниже. Добавьте в сообщение 1–3 [рецепта](#recipes). [REPORT.md](REPORT.md) можно прочитать отдельно.

**Для профиля** откройте пустую папку. Замените строку про логи своей задачей.

```text
Режим «Глобально». Только отчёт.
Я часто ищу ошибки в больших логах.
Оцени приложенные процедуры для моего профиля. Проекты не открывай.
Если рецептов нет, попроси их. Без записей, сети и запусков. Дай план и остановись.
Источник — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.md
```

**Для одного проекта** откройте его папку.

```text
Режим «Только этот проект». Только отчёт.
Оцени приложенные процедуры для открытого проекта. Не трогай профиль и другие проекты.
Если рецептов нет, попроси их. Без записей, сети и запусков. Дай план и остановись.
Источник — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.md
```

**Для двух планов** откройте папку проекта.

```text
Режим «Оба». Только отчёт.
Оцени приложенные процедуры отдельно для профиля и текущего проекта. Исключи повторы.
Если рецептов нет, попроси их. Без записей, сети и запусков. Дай план и остановись.
Источник — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.md
```

</details>

<a id="demo"></a>
<details>
<summary><strong>Пример с журналом из 10 000 строк</strong></summary>

![Вымышленный журнал и сводка в 59 байт.](assets/logs.svg)

Из распакованной папки запустите `py -3 -I -B examples/log_demo.py` на Windows или `python3 -I -B examples/log_demo.py` на Linux и macOS. Нужен Python 3.10+. [Скрипт](examples/log_demo.py) измеряет размер текста в байтах. Расход токенов не измерялся.

</details>

<a id="compatibility"></a>
<details>
<summary><strong>Совместимость и проверки · v1.6.0</strong></summary>

Для локального Codex CLI и локальных чатов приложения. Проверяйте версию каждого клиента отдельно. В Windows и WSL настройки могут различаться.

[Полная инструкция](START.md) · [Результаты проверок](docs/verification.md) · [Правила интерфейса](docs/design.md) · [Результаты автоматических проверок](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

[Правила](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Настройки](https://learn.chatgpt.com/docs/config-file/config-basic) · [Навыки](https://developers.openai.com/codex/skills/) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Обновления](https://learn.chatgpt.com/docs/changelog)

</details>

## Связанные проекты

[OpenAI Skills](https://github.com/openai/skills) — каталог навыков OpenAI. [Vercel Skills CLI](https://github.com/vercel-labs/skills) — утилита для установки навыков из GitHub.

---

[План развития](docs/roadmap.md) · [Инструменты](docs/tools.md) · [Что нового](CHANGELOG.md) · [Как помочь](CONTRIBUTING.md) · [Сообщить об ошибке](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Независимый проект сообщества. У сторонних программ свои лицензии.

**Темы** · `codex-skills` · `codex-recipes` · `openai-codex` · `codex-cli` · `agent-skills` · `optimize-codex` · `token-efficient-skills` · `agents-md` · `codex` · `ai-coding` · `developer-tools` · `prompt-engineering` · `code-review` · `debugging`
