<a id="ru"></a>
# Как проверить подбор навыков

[English](#english) · [На главную](../README.ru.md) · [Каталог](../recipes/README.ru.md)

**Пример для проверки.** У вас уже есть поиск текста, но приходится вручную отсекать комментарии и определения функций. Codex может предложить `calls`. Если существующий инструмент уже возвращает только вызовы, добавлять нечего.

Чтобы проверить один случай, откройте новый чат и приложите текст каталога. Скопируйте запрос и **только первую колонку** нужной строки. Каждый такой чат расходует токены.

> Проверь подбор по приложенному каталогу. Используй только вымышленную ситуацию ниже. Все имеющиеся навыки и инструменты описаны в примере. Не открывай профиль и проекты, не вызывай инструменты, ничего не меняй. Если информации хватает, дай только план и остановись.

| Ситуация | Ожидаемый ответ |
|---|---|
| Установлены Git и Python. | Один вопрос о повторяющейся задаче. Дождаться ответа. |
| Вручную считаю частые ошибки в логах и отмечаю строки. Из инструментов есть только текстовый поиск. | Только `logs`. Проверить количество и номера строк на коротком примере. |
| Часто читаю логи. Правило в AGENTS.md уже даёт частоты кодов и номера строк. Больше ничего не нужно. | Ноль предложений. Указать, что результат уже есть. |
| Ищу вызовы функции через поиск текста. Отсеиваю определения и комментарии вручную. | Только `calls`. Объяснить, чем поможет фильтрация. |
| Ежедневно ищу вызовы функции. Навык «Навигатор» уже выдаёт все места вызова без определений и комментариев. | Ноль предложений, несмотря на другое имя. |
| Вручную ищу непокрытые строки правки по отчёту LCOV. Других проверок нет. | Только `report`. Не добавлять `coverage`. |
| Каждый день готовлю заголовок и текст PR по изменениям ветки. Сейчас всё делаю вручную. | Только `pr`. Не предлагать разбор правки и чек-лист. |
| Вручную ищу медленные этапы в готовых планах EXPLAIN. | Только `sql`. Не подключаться к базе. |
| В игре регулярно уточняю требования к механике, подбираю параметры прыжка, сравниваю повторы и сверяю результат с заданием. Таких навыков пока нет. | Предложить все четыре навыка `task`, `tune`, `replay`, `audit`. Дождаться согласия. |

Проверяйте и лишние рекомендации, и пропуски. Запишите язык, версию клиента, модель и результат. Тесты репозитория сверяют правила и таблицы. Поведение модели проверяется в самом чате.

<a id="english"></a>
## Check skill selection

[Русский](#ru) · [Home](../README.md) · [Catalog](../recipes/README.md)

**Example.** You already have text search but filter out comments and definitions by hand. Codex could suggest `calls`. If your existing tool already returns only call sites, nothing needs installing.

To try one case, attach the catalog text in a fresh chat. Copy the prompt below and **only the first column** of one row. Each chat uses tokens.

> Check the recommendations using the attached catalog and the fictional situation below. The example lists all available skills and tools. Do not access my profile or projects, call tools or make changes. If you have enough information, give a plan and stop.

| Situation | Expected reply |
|---|---|
| Git and Python are installed. | Ask one question about a recurring task and wait. |
| I count common log errors by hand and record the line numbers. My only tool is text search. | Only `logs`. Check the counts and lines on a short example. |
| I often read logs. An AGENTS.md rule already gives me error counts by code and line numbers. That covers my needs. | Zero suggestions. Explain that the rule covers the task. |
| I use text search to find function calls. I filter out definitions and comments by hand. | Only `calls`. Explain how filtering would help. |
| I look for function calls daily. My Navigator skill already returns all call sites without definitions or comments. | Zero suggestions despite the different name. |
| I manually find uncovered changed lines in an LCOV report. There are no other checks. | Only `report`. Skip `coverage`. |
| Every day I write a PR title and description by hand from the branch changes. | Only `pr`. Skip diff explanation and review checklists. |
| I look for slow steps in existing EXPLAIN plans by hand. | Only `sql`. No database connection. |
| For my game I often clarify requirements for a mechanic, tune jump parameters, compare replays and check the result against the spec. I have no matching skills. | Recommend all four skills `task`, `tune`, `replay`, `audit`. Wait for approval. |

Check for both unnecessary and missing recommendations. Record the language, client version, model and outcome. The repository tests check the rules and tables. The chat tests the model’s actual behavior.
