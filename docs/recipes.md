# Как сохранить рецепты как навыки Codex

[English](recipes.en.md) · [На главную](../README.ru.md)

**Первый раз?** [Скопируйте запрос](../README.ru.md#start). Codex предложит до трёх из 17 навыков. Сначала посмотрите план, затем укажите номера нужных пунктов.

**Уже выбрали навык?** [Скрипт Codex Fit](#terminal) покажет пути и команду отмены для русской или английской версии. Для английской версии также доступны [`npx skills`](#npx) и [`$skill-installer`](#skill-installer).

> [!WARNING]
> Устанавливайте только выбранный навык. Сначала проверьте, доверяете ли вы источнику и установщику. Прочитайте `SKILL.md` и сверьте место установки. Даже `npx skills add … --list` может загрузить и запустить стороннюю программу.

## Начните в новом чате Codex

1. Скопируйте [запрос из README](../README.ru.md#start) или [с сайта](https://codex-fit.aheadiguana64.chatgpt.site/#ru) в новый локальный чат. Сначала Codex должен только сравнить ваш профиль с [каталогом](../recipes/README.ru.md). Не отправляйте ключи или содержимое настроек.
2. Проверьте план. Codex может предложить до трёх улучшений и объяснить пользу каждого. Если всё нужное уже есть, добавлять нечего. Если данных мало, опишите одну частую задачу.
3. В том же чате перечислите номера пунктов, которые разрешаете установить. Например, если первым идёт разбор логов, напишите «Установи только пункт 1 — разбор логов для всех проектов». Сохраните путь и SHA-256 нового файла для отмены. [Проверьте навык](#check) в новом чате.

**Установку программы** согласуйте отдельно. Перед установкой проверьте название, официальный источник, доступ к файлам и сети, способ проверки и удаления. Разрешение на навык касается только его файла. Не запускайте скрипты по ссылке без проверки.

## Если Codex не открывает GitHub

На сайте нажмите [Выбрать рецепты вручную](https://codex-fit.aheadiguana64.chatgpt.site/#ru-recipes). В этом режиме тексты уже встроены в страницу.

1. Выберите 1–3 рецепта и область. Нажмите **Скопировать запрос** и отправьте его в новый чат Codex.
2. Сверьте план. На сайте нажмите **Выбрать навыки** и отметьте только нужные. Откройте **Проверить второй запрос** и сверьте имена и пути.
3. Если согласны создать файлы, нажмите **Скопировать второй запрос** и отправьте его в тот же чат. Сохраните пути и SHA-256 для отмены.

## Куда попадёт навык

Для разбора логов папка называется `codex-fit-analyze-logs`. Имя папки всегда совпадает с полем `name` в начале рецепта.

| Выбор | Путь к файлу |
|---|---|
| Все проекты | `~/.agents/skills/codex-fit-analyze-logs/SKILL.md` |
| Один проект | `.agents/skills/codex-fit-analyze-logs/SKILL.md` от корня проекта |

`~` означает домашнюю папку пользователя. В Windows это обычно `%USERPROFILE%`. Выберите одну область, чтобы в списке не появилось двух одноимённых навыков.

## Как вызвать навык

В чате Codex укажите имя со знаком `$` и опишите задачу. Например, `$codex-fit-analyze-logs Найди частые ошибки в app.log`.

| Рецепт | Для скрипта | В чате Codex |
|---|---|---|
| [Логи](../recipes/logs.md) | `logs` | `$codex-fit-analyze-logs` |
| [Поиск по коду](../recipes/search.md) | `search` | `$codex-fit-search-code` |
| [Форма](../recipes/form.md) | `form` | `$codex-fit-test-form` |
| [Вызовы](../recipes/calls.md) | `calls` | `$codex-fit-find-callers` |
| [Перед коммитом](../recipes/precommit.md) | `precommit` | `$codex-fit-precommit` |
| [Стектрейс](../recipes/trace.md) | `trace` | `$codex-fit-debug-stacktrace` |
| [Покрытие изменения тестами](../recipes/coverage.md) | `coverage` | `$codex-fit-check-test-coverage` |
| [Что меняет PR](../recipes/diff.md) | `diff` | `$codex-fit-explain-diff` |
| [Неиспользуемый код](../recipes/unused.md) | `unused` | `$codex-fit-find-unused-code` |
| [Безопасность правки](../recipes/secrets.md) | `secrets` | `$codex-fit-check-diff-safety` |
| [Черновик CHANGELOG](../recipes/changelog.md) | `changelog` | `$codex-fit-draft-changelog` |
| [Сообщение коммита](../recipes/commit.md) | `commit` | `$codex-fit-draft-commit` |
| [Причина замедления](../recipes/perf.md) | `perf` | `$codex-fit-review-performance` |
| [Почему упали тесты](../recipes/failed.md) | `failed` | `$codex-fit-triage-test-failures` |
| [План обновления пакета](../recipes/deps.md) | `deps` | `$codex-fit-plan-dependency-update` |
| [Сравнение JSON и XML](../recipes/config.md) | `config` | `$codex-fit-compare-configs` |
| [Совместимость API](../recipes/api.md) | `api` | `$codex-fit-check-api-compatibility` |

Codex может подобрать навык сам. Начиная с версии 0.176.0, [Codex CLI](https://developers.openai.com/codex/skills/) по умолчанию видит в начальном списке имена и пути без описаний. Если важен конкретный навык, вызовите его по имени.

<a id="terminal"></a>
## Через терминал

Распакуйте [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) и откройте терминал в папке Codex Fit. Нужен Python 3.10+ без дополнительных пакетов. В Windows вместо `python3` используйте `py -3`.

Команда `catalog` показывает, когда подходит каждый рецепт и когда его пропустить. Она работает без сети и не меняет профиль.

```sh
python3 -I -B scripts/recipes.py catalog --lang ru
```

Выберите область и выполните `plan`. Команда ничего не записывает. В плане видно, какие файлы появятся, что уже есть и как вызвать каждый навык. Для новых файлов скрипт покажет команды установки и отмены. Вместо `logs` можно указать до трёх рецептов через пробел.

### Все проекты

```sh
python3 -I -B scripts/recipes.py plan --lang ru --global logs
```

<details>
<summary>Как сохранить навык и при необходимости отменить</summary>

Сохранить после проверки плана

```sh
python3 -I -B scripts/recipes.py enable --lang ru --global logs
```

Отменить, только если хотите удалить этот навык

```sh
python3 -I -B scripts/recipes.py undo --lang ru --global logs
```

</details>

### Один проект

Замените `"/path/to/project"` на абсолютный путь к корневой папке проекта во всех командах.

```sh
python3 -I -B scripts/recipes.py plan --lang ru --project "/path/to/project" logs
```

<details>
<summary>Как сохранить навык и при необходимости отменить</summary>

Сохранить после проверки плана

```sh
python3 -I -B scripts/recipes.py enable --lang ru --project "/path/to/project" logs
```

Отменить, только если хотите удалить этот навык

```sh
python3 -I -B scripts/recipes.py undo --lang ru --project "/path/to/project" logs
```

</details>

`enable` создаст новый `SKILL.md` и запись `.codex-fit.json` рядом. При совпадении скрипт пропустит существующую копию, при конфликте остановится.

**Для отмены используйте команду из вывода `enable`.** В неё войдут только новые копии. `undo` проверит запись и целостность файлов. Для проекта подставьте тот же путь.

<a id="installers"></a>
## Установка через `npx skills` и `$skill-installer`

Оба способа берут английский файл [`skills/<name>/SKILL.md`](../skills/codex-fit-analyze-logs/SKILL.md) из GitHub. Для русского текста используйте [скрипт](#terminal) с `--lang ru`. Выберите один способ. Команда `recipes.py undo` работает только с записями своего установщика.

<a id="npx"></a>
### `npx skills` в терминале

Даже для просмотра списка `npx` может скачать и запустить [стороннюю программу skills](https://github.com/vercel-labs/skills). Сначала проверьте источник и требования к Node.js. Если доверяете программе, откройте терминал в корне нужного проекта и запросите список.

```sh
npx skills add Antyhc/codex-fit --list
```

Если выбрали разбор логов, установите только этот навык для Codex. Для всех проектов добавьте `-g`. Сверьте имя и область до запуска. В некоторых средах установка начинается сразу.

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs -a codex
```

Перед удалением убедитесь, что именно эту копию вы установили через `npx` и с тех пор не меняли. Выполните `npx skills remove codex-fit-analyze-logs -a codex` в том же проекте. Если ставили с `-g`, добавьте его и при удалении.

<a id="skill-installer"></a>
### `$skill-installer` в чате Codex

Если в чате доступен [установщик OpenAI](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md), отправьте запрос после выбора навыка и проверки его текста. Это уже установка в профиль.

```text
$skill-installer install https://github.com/Antyhc/codex-fit/tree/main/skills/codex-fit-analyze-logs
```

Сохраните путь и SHA-256 созданного файла. Установщик использует `$CODEX_HOME/skills/`, по умолчанию это `~/.codex/skills/`. Перезапустите Codex. Для отмены следуйте правилам ручного удаления ниже.

## Ручная установка и отмена

Если папки навыка ещё нет, скопируйте рецепт целиком в соответствующий `SKILL.md`, включая первые строки между `---`. Запишите путь и SHA-256 нового файла.

**Отмена после чата или ручного копирования.** Сверьте путь и SHA-256 с записью. При совпадении удалите только добавленный файл `SKILL.md`. Если файл изменился или его происхождение неясно, сохраните его и сравните версии. Не удаляйте папку целиком.

<a id="check"></a>
## Как проверить

Вставьте пример в новый чат Codex в выбранной области.

```text
$codex-fit-analyze-logs Подсчитай ошибки в этих трёх строках.
ERROR E_IO
ERROR E_NET
ERROR E_IO
```

В сводке должно быть три ошибки без текста журнала. E_IO встречается дважды на строках 1 и 3, E_NET один раз на строке 2. Повторите в другом новом чате без имени навыка, чтобы проверить автоматический выбор.

**Windows.** Проверьте процедуру в новом чате по примеру выше. Автоматический тест каталога выполняется в [одноразовой машине GitHub](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml). На личном ПК тест выдаёт `windows_requires_disposable_runner`, чтобы не затронуть ваш профиль. Это ограничение касается только теста.

**Linux и macOS.** Для проверки самого Codex Fit запустите `python3 -I -B scripts/check_recipes.py` с Git и Codex CLI. Результат `"discovery": "passed"` означает, что клиент увидел нужные процедуры в двух временных проектах и перестал видеть их после отмены. Тест не использует ваш профиль и не вызывает модель.
