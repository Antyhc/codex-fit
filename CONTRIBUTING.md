# Как помочь Codex Fit

[English ↓](#english) · [На главную](README.ru.md) · [Открыть задачу](https://github.com/Antyhc/codex-fit/issues/new/choose)

Для предложения достаточно [описать задачу](.github/ISSUE_TEMPLATE/idea.yml). Что приходится делать снова и снова? Чем вы пользуетесь сейчас? Покажите маленький вымышленный пример, правильный результат и случай, когда новинка будет лишней.

Для программы добавьте официальный источник, лицензию, ОС, нагрузку, права на файлы и сеть, стоимость и способ отключения. Укажите, нужна ли она всему профилю или одному проекту. Для [ошибки](.github/ISSUE_TEMPLATE/bug.yml) укажите клиент, версию, выбранный режим и шаги воспроизведения. Не публикуйте личные пути, ключи, полные журналы и конфигурации.

<a id="update"></a>
## Если изменился Codex

1. Сверьте `codex --version` и локальную справку с [журналом обновлений](https://learn.chatgpt.com/docs/changelog) и нужным разделом документации — [правила](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [настройки](https://learn.chatgpt.com/docs/config-file/config-basic), [навыки](https://learn.chatgpt.com/docs/build-skills) или [MCP](https://developers.openai.com/codex/mcp/).
2. Исправьте [START.md](START.md) и [START.en.md](START.en.md) вместе. Оставьте пять шагов, выбор области, возможность отказаться и откат. Подробности об отдельных программах лучше хранить в [каталоге](docs/tools.md). Оба запроса должны работать без него.
3. При изменении инструкции обновите номер `vX.Y.Z` в заголовках обоих START и в README.md и README.ru.md. Старый адрес README.en.md ведёт к английской версии. Добавьте запись в [историю](CHANGELOG.md). После изменения START, `scripts/usage.cjs` или `scripts/maintenance.cjs` обновите встроенные копии в HTML первой командой ниже.
4. Проверьте результат в двух временных проектах с отдельным тестовым профилем. Сравните [ожидаемую область](docs/check.md#scope) с фактической. В режиме «Только отчёт» не должно быть записей. В режиме «Оба» отмените одну часть и проверьте, что вторая сохранилась.
5. В запросе на изменение укажите версию, ОС, результаты и ограничения. Меняйте дату проверки в README только после реального прогона. Если изменили страницу, обновите соответствующие снимки на обоих языках без адресной строки и личных данных.

## Проверки перед отправкой

Нужны Python 3.10+ и Node.js 20+. На Windows вместо `python3` можно написать `py -3`. Из корня репозитория запустите следующие команды.

```sh
python3 -B scripts/sync_prompts.py
python3 -B scripts/sync_prompts.py --check
python3 -B -m unittest discover -s tests -v
node tests/test_ui.cjs
node --test tests/test_usage.cjs tests/test_maintenance.cjs
git diff --check
```

Для проверки чужой работы начните со второй команды, чтобы увидеть расхождение. Тест Node.js проверяет 216 сочетаний и заменяет страницу и буфер обмена тестовыми объектами. Примеры для обеих проверок ответов хранятся в `tests/reply_cases.json`.

Откройте HTML без сети, проверьте оба языка, узкое окно и отсутствие внешних запросов.

1. **Собрать запрос.** Проверьте обе группы сценариев, области и режимы. Сравните текст под кнопками, скопированный запрос и скачанный файл. Должны сохраниться общие ограничения и только выбранные варианты. В режиме «Только отчёт» нет шагов 4 и 5. В режиме «Без установок» запрещена автоматическая установка.
2. **Сравнить расход.** Откройте [пример](docs/usage.md). Проверьте −16,67% по всем задачам и +4,55% без четвёртой. В выгрузке не должно быть исходных текстов, путей и частных имён. Очистите данные и убедитесь, что сравнение не изменило запрос.
3. **Сравнить настройки.** Проверьте два снимка одной папки и отказ при разных областях. Используйте [запись](examples/rollback/SHA256SUMS) с вымышленными версиями правил. Добавьте строку в тестовый файл после правки. Сравнение должно предупредить о расхождении и сохранить строку.
4. **Перенести выбор.** Импортируйте [один файл](examples/preferences.json) дважды. Запрос проверки должен совпасть. В нём остаётся «Только отчёт» даже при режиме с установками в основном конструкторе. Передайте файл с лишним полем. Он должен быть отклонён.
5. **Текст на GitHub.** Пройдите [три проверки понятности](docs/roadmap.md#clarity) по обеим версиям README.

При изменении поведения пройдите [сценарий с двумя чатами](docs/session.md) в отдельном тестовом окружении, если доступна модель. Укажите версию инструкции и CLI, результат, неожиданные действия и непроверенные шаги. Проверка на образцах ответов не заменяет живой прогон. Не включайте ответы из частных профилей в репозиторий.

Если утверждаете, что новая настройка экономит токены, приложите сводку сопоставимых измерений. Размер текста в байтах и время выполнения учитывайте отдельно.

<a id="english"></a>
## Contributing in English

[Open an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) in English or Russian. Give a small synthetic example, what you tried, the expected result and when to skip the tool. Include source, license, OS, file and network access, cost, scope and rollback. Never post credentials or raw logs.

If Codex changes, compare `codex --version` and local help with the [official changelog](https://learn.chatgpt.com/docs/changelog). Update both root START files together. Keep them self-contained. For prompt changes, bump the same `vX.Y.Z` in both titles, README.md and README.ru.md and update [the history](CHANGELOG.md#english). Run the command block above with Python 3.10+ and Node.js 20+. Skip the first command for a read-only check. Exercise all 216 combinations offline. Compare preview, clipboard and download. The shared reply fixtures live in `tests/reply_cases.json`. Check two disposable projects with one test profile. Report-only mode must leave settings untouched. Verify independent rollback for combined mode. Report the client, OS, version and what you could not verify. Keep byte counts separate from token use. When a model is available, run the [two-chat scenario](docs/session.md#english). Distinguish tests of the scoring code from live results.

After editing either START file, `scripts/usage.cjs` or `scripts/maintenance.cjs`, sync the embedded copies with the first command above. Open **Compare usage → Try an example**. Check −16.67% overall and +4.55% without task four. Check that exported data excludes raw text, paths and private names. Clear the data and verify the prompt stayed the same. Apply the [clarity checks](docs/roadmap.md#english) to both READMEs.

Compare the [test checksums](examples/rollback/SHA256SUMS) against two snapshots and verify a later edit produces a warning. Import [the same choice](examples/preferences.json) twice. Confirm both prompts match, require a report only and leave local choices unchanged. Check that unknown fields are rejected.

<a id="site"></a>
## Страница для сайта · Static build

```sh
python3 -I -B scripts/build_site.py fit-site
```

Команда создаёт новую папку с одним `index.html`. Если папка уже есть, выберите другое имя. Сравните файл с `Codex-Fit.html` побайтно. Проверьте одинаковые запросы из файла и через локальный веб-сервер. Для публикации достаточно одного `index.html`. Сама команда ничего не публикует. Снимки и записи отката храните отдельно.

The command creates a new folder containing only `index.html`. Choose a fresh directory name on every run. Compare its bytes with `Codex-Fit.html` and check the same prompts locally and over HTTP. Only the single HTML file is needed for hosting. This command does not deploy anything. Keep snapshots and records outside the site.

## Apache-2.0

Код, подсказки и графика проекта доступны по [Apache License 2.0](LICENSE). При распространении прикладывайте лицензию, сохраняйте применимые уведомления и явно отмечайте изменения в изменённых файлах. Патентные условия описаны в разделе 3, условия распространения — в разделе 4. Для сторонних программ действуют их собственные лицензии.

When redistributing, include the [license](LICENSE), retain applicable notices and mark modified files prominently. See sections 3 and 4 for the patent and redistribution terms.
