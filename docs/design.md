# Как сделать Codex Fit понятным с первого раза

[English](#english) · [На главную](../README.ru.md) · [Проверки перед выпуском](#check) · [Источники](#sources)

Новичок должен понять, **что открыть, куда вставить запрос и что произойдёт дальше**. Начните проверку с пустого окна браузера. Знание терминала, MCP или устройства профиля для первого шага не требуется.

## На GitHub

- В начале README покажите пользу, переключатель языка и один очевидный способ начать. Назовите пользу первого запроса — что уже работает, какой шаг попробовать и как проверить результат. Затем объясните, что пользователь сам выбирает правки. Укажите, когда расходуется лимит Codex.
- Запрос поместите в один копируемый блок. Покажите, какую строку заменить своей задачей. Рядом дайте запасной путь на случай, если Codex не откроет ссылку.
- Оставьте команды, форматы и историю версий в подробной инструкции. По названию ссылки должно быть понятно, куда она ведёт. В обеих версиях README используйте точные названия кнопок.
- На снимке показывайте результат на вымышленных данных. Добавьте краткое текстовое описание вывода. Проверьте, что шаги понятны без картинок, а обложка и подписи читаются в светлой и тёмной темах GitHub.

## В конструкторе

| Что видит человек | Правило |
|---|---|
| Первый экран | Один заголовок, короткая подсказка и одно главное действие на текущем шаге. Дополнительные режимы раскрываются по запросу. Начальный режим — «Только отчёт». |
| Выбор и предпросмотр | Перед копированием покажите задачу, область и допустимые действия. Смена языка сохраняет выбор. Для одинаковых действий используйте одни и те же названия, отступы, стили кнопок и состояния. |
| После копирования | Подскажите, куда вставить запрос. Для продолжения покажите, как проверить совет и выбрать один пункт плана. Не выдавайте выбор за разрешение на запись. |
| Нет своих данных | Дайте пример и понятный способ вернуться к своим данным. Пометьте вымышленные значения. Неизвестные значения поясните, не подставляйте ноль. |
| Чтение файла и результат | Покажите ход чтения и короткий итог рядом с действием. После очистки запоздалый результат не должен возвращаться. Изменения статуса объявляйте программам экранного доступа без переноса фокуса. |
| Ошибка | Назовите проблему и способ исправления. Например, «Выбраны разные проекты. Выберите два снимка одной папки». Сохраните корректные поля. Если копирование не удалось, дайте выделить текст вручную. |
| Перенос | Покажите, что попадёт в файл. Область и разрешения остаются на принимающем компьютере. Снимки, секреты и личные пути исключите из общих примеров и файла для коллеги. |

Текст запроса описывает желаемые действия Codex. Права остаются под управлением клиента. Сравнение файлов и просмотр примера обходятся без вызова модели.

## Читаемость и управление

- Используйте системный шрифт, основной текст около 1 rem и межстрочный интервал около 1,5. Оставляйте место для длинных русских подписей. Для значков и схем предпочтителен SVG. Сохраняйте смысл при увеличении и без анимации.
- Для обычного текста держите контраст от 4,5:1, для крупного текста, необходимых границ элементов и индикатора фокуса — от 3:1. Отмечайте выбор, предупреждения и направление изменения также текстом или формой.
- Для главных действий проект предусматривает область нажатия от 44 × 44 CSS-пикселей. Для остальных отдельных кнопок минимум 24 × 24. Эти размеры относятся к странице Codex Fit. Оформлением интерфейса GitHub управляет сама платформа.
- Используйте стандартные элементы HTML и постоянные подписи полей. Порядок Tab следует порядку чтения. Фокус всегда виден. Подсказки доступны с клавиатуры и касанием, даже без наведения мыши. Учитывайте настройку уменьшения движения.

<a id="check"></a>
## Проверки перед выпуском

- [ ] На русском и английском пройдите путь от README до первого запроса. Сверьте область, режим, предпросмотр, скопированный текст и скачанный файл.
- [ ] Без мыши выберите задачу, откройте подсказку, скопируйте запрос и вернитесь к выбору. Проверьте объявления результата и ошибки программой экранного доступа.
- [ ] При ширине 320 CSS-пикселей и отдельно при увеличении текста до 200% проверьте все разделы. Подписи не обрезаются, действия доступны, страница не требует горизонтальной прокрутки. Если таблице нужна прокрутка, ограничьте её самой таблицей.
- [ ] Откройте пример, выберите неверный файл, исправьте выбор и очистите данные. Проверьте, что старый результат исчез. Убедитесь, что повторный перенос не меняет исходный запрос.
- [ ] При [отправке изменений](../.github/CONTRIBUTING.md) укажите браузер, ОС, язык и фактический результат. Отдельно укажите пропущенные проверки. Этот список сам по себе не подтверждает соответствие WCAG.

---

<a id="english"></a>
## Make Codex Fit easy to use on the first visit

[Home](../README.md) · [Sources](#sources)

Start with a blank browser window. A first-time visitor should know **what to open, where to paste the prompt and what happens next** without familiarity with the terminal, MCP or Codex profiles.

### On GitHub

- Lead with the benefit, a language switch and one clear way to start. Explain what the plan delivers, including what works already, one step to try and how to check it. Then explain who decides on changes. Say when a step uses the Codex allowance.
- Provide one copyable prompt. Point out the line to personalize and the fallback if Codex cannot follow the link.
- Link to technical details and version history separately. Use exact button labels in both languages. Pair each screenshot with a short explanation of its result. Use fictional data. Check both GitHub themes and try the instructions with images hidden.

### In the builder

| Situation | Expected behavior |
|---|---|
| First visit | Give the current step one heading, a short hint and one primary action. Put advanced options behind a clear control. Start in Report only. |
| Preview | Show the task, scope and allowed actions before copying. Keep choices when switching languages. Reuse component styles, spacing, labels and states. |
| After copying | Say where to paste the prompt. Show how to review the advice and select one item. Keep selection separate from approval to write. |
| No data | Offer a labeled example and a way back. Explain missing measurements. Keep them distinct from zero. |
| Loading and results | Give brief feedback near the action. Announce status changes to screen readers without moving focus. Ignore late results after a reset. |
| Errors | Describe the problem and how to recover. For example, “Different projects selected. Choose two snapshots of the same folder.” Preserve valid inputs. Offer manual selection if copying fails. |
| Sharing | Show what the file contains. Keep permissions and scope local. Exclude snapshots, secrets and personal paths from shared examples and preferences. |

Codex controls permissions. The prompt describes what to ask it to do. Comparing files and viewing demos require no model calls.

### Readability and controls

- Prefer system fonts, body text around 1 rem and line height around 1.5. Allow room for longer translations. Use scalable icons and diagrams. Preserve meaning without animation and respect reduced motion.
- Target at least 4.5:1 contrast for regular text and 3:1 for large text, essential control boundaries and focus indicators. Use text or shape alongside color to show selection, warnings and direction of change.
- Size primary targets at least 44 × 44 CSS pixels and other standalone buttons at least 24 × 24. These are project rules for the builder. GitHub controls its own interface.
- Use native HTML controls and persistent labels. Keep focus visible and follow reading order. Make help available by keyboard and touch without relying on hover.

### Release checks

- [ ] In both languages follow the README to the first prompt. Verify scope, mode, preview, clipboard and download.
- [ ] With the keyboard alone choose a task, open help, copy the prompt and return to the choices. Check success and error announcements with a screen reader.
- [ ] Test each section at 320 CSS pixels wide and separately with text enlarged to 200%. Keep controls visible and labels intact. Confine any necessary horizontal scrolling to the table itself.
- [ ] Try a demo, choose an invalid file, correct it and clear the data. Check that stale results disappear. Import the same choice twice and confirm the original prompt stays intact.
- [ ] [Report](../.github/CONTRIBUTING.md#english) the browser, OS, language, outcomes and untested steps. This checklist alone cannot establish WCAG conformance.

<a id="sources"></a>
## Принципы и источники · Principles and sources

Из каждого руководства берём принцип. Компоненты, цвета и размеры выбираем для задач Codex Fit.

Each guide contributes a principle. Choose components, colors and sizing to suit Codex Fit.

| Руководство · Guide | Что применяем · Application |
|---|---|
| [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/typography) | Иерархия и масштабирование текста · Typography and scaling |
| [Google Material Design 3](https://m3.material.io/foundations/designing/structure) | Структура страницы и порядок фокуса · Structure and focus order |
| [Microsoft Fluent 2](https://fluent2.microsoft.design/components/web/react/core/button/usage) | Приоритет главного действия · Primary action hierarchy |
| [IBM Carbon](https://www.carbondesignsystem.com/building-blocks/core/patterns/empty-states) | Первый шаг при отсутствии данных · Empty states and next steps |
| [Atlassian Design System](https://atlassian.design/content/designing-messages/writing-error-messages) | Ошибка и способ её исправить · Error recovery |
| [Ant Design](https://ant.design/docs/spec/feedback/) | Своевременная обратная связь · Timely feedback |
| [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Контраст, размер, клавиатура и доступные сообщения · Contrast, sizing, keyboard and status messages |
