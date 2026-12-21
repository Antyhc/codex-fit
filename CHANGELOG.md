# История инструкции Codex Fit

[English](#english) · [На главную](README.md)

## v0.4.0 · 21 декабря 2026

- Появился [пример записи об изменениях](examples/rollback/changes.md). Если приватная папка недоступна, можно выбрать проверенную историю версий либо получить план без правок.
- Конструктор предупреждает о возможных пропусках. Инструкции требуют сверить версию клиента и проверить отличия до правок.
- [Диагностика](docs/check.md#profile) различает файл и совпадение текста в выводе CLI. В Python 3.10 можно использовать установленный tomli с `-I`. Без него скрипт объясняет пропуск.
- [Тест двух чатов](docs/session.md) помогает отдельно оценить поведение. При разработке проверены сценарии оценивания на образцах ответов. Запуск с моделью не подтверждён.

## v0.3.0 · 21 декабря 2026

Первая редакция с явным номером. Он относится к тексту инструкции. Версию клиента проверяйте отдельно командой `codex --version`.

- В длинной переписке Codex начинает с короткого пересказа, перед правками подтверждает границы, доступные средства и выбранные изменения.
- Для каждой области требуется отдельная запись для отката с `changes.md` и `SHA256SUMS`. В режиме «Только отчёт» папки не создаются.
- Конструктор начинает с отчёта, показывает ограничения, версию и длину до копирования.
- Диагностика различает файлы профиля и снимок MCP из CLI. [Условия проверки](README.md#compatibility).

<a id="english"></a>
## v0.4.0 · December 21, 2026

- Added a sample record, a verified local history alternative and a plan-only fallback.
- The builder warns about missed steps. Both prompts check client compatibility before changes.
- Profile diagnostics now separate disk and CLI evidence, warn about Windows and WSL and support optional Tomli on Python 3.10 with `-I`.
- Added a [two-chat test](docs/session.md#english) and offline checks of its scoring logic. A live model run remains unverified.

## v0.3.0 · December 21, 2026

First explicitly versioned prompt. Check the client separately with `codex --version`.

- Long chats start with a recap. Before edits, confirm scope, existing tools and selected changes.
- Each approved scope requires a separate rollback folder with `changes.md` and `SHA256SUMS`. Report-only mode creates no folders.
- The builder defaults to Report only and shows limits, version and character count before copying.
- Profile diagnostics separate local files from the optional CLI snapshot. [Test conditions](README.en.md#compatibility).
