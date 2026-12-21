# История инструкции Codex Fit

[English](#english) · [На главную](README.md)

## v0.3.0 · 21 декабря 2026

Первая редакция с явным номером. Он относится к тексту инструкции. Версию клиента проверяйте отдельно командой `codex --version`.

- В длинной переписке Codex начинает с короткого пересказа, перед правками подтверждает границы, доступные средства и выбранные изменения.
- Для каждой области требуется отдельная запись для отката с `changes.md` и `SHA256SUMS`. В режиме «Только отчёт» папки не создаются.
- Конструктор начинает с отчёта, показывает ограничения, версию и длину до копирования.
- Диагностика различает файлы профиля и снимок MCP из CLI. [Условия проверки](README.md#compatibility).

<a id="english"></a>
## v0.3.0 · December 21, 2026

First explicitly versioned prompt. Check the client separately with `codex --version`.

- Long chats start with a recap. Before edits, confirm scope, existing tools and selected changes.
- Each approved scope requires a separate rollback folder with `changes.md` and `SHA256SUMS`. Report-only mode creates no folders.
- The builder defaults to Report only and shows limits, version and character count before copying.
- Profile diagnostics separate local files from the optional CLI snapshot. [Test conditions](README.en.md#compatibility).
