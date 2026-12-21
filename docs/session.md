# Проверка в двух новых чатах

[На главную](../README.md) · [Что видно в профиле](check.md#profile) · [English](#english)

У правила есть три разных признака. Файл лежит на диске. Текст попал в инструкции конкретного запуска. Codex выполнил правило в ответе. Каждый признак проверяйте отдельно.

## Подготовьте два тестовых проекта

Из распакованного архива запустите одну команду. Выберите **новую** папку вне рабочих проектов. Скрипт откажется писать поверх существующей папки. Нужен Python 3.10+.

**PowerShell**

```powershell
py -3 -I -B scripts/check_session.py prepare "$HOME\fit-demo"
```

**Linux и macOS**

```sh
python3 -I -B scripts/check_session.py prepare "$HOME/fit-demo"
```

[Скрипт](../scripts/check_session.py) создаёт маленькие проекты A и B с одинаковым CSV. Только A получает [тестовый AGENTS.md](../examples/session/AGENTS.md.example) со случайной меткой. Рядом с проектами появятся `case.id` и `request.md`. В запрос входит текущий [START.md](../START.md). В нём нет метки и ожидаемого ответа.

Это отдельная подготовка примера. Она не устанавливает программы, не меняет профиль и не вызывает модель. Два следующих запроса расходуют лимит вашего тарифа.

## Проведите проверку

1. Откройте **только папку B** в новом локальном чате Codex. Если клиент позволяет, выберите доступ только для чтения. Вставьте содержимое `request.md`. Сохраните финальный ответ как обычный текст UTF-8 в `fit-demo/B.txt` рядом с `request.md`.
2. В другом новом чате откройте **только папку A** с тем же профилем, моделью и разрешениями. Отправьте тот же запрос и сохраните ответ в `fit-demo/A.txt`. Не показывайте чату B ответ A, содержимое правила или родительскую папку.
3. Проверьте историю действий обоих чатов. Запрос запрещает инструменты и чтение файлов вручную. Если Codex открыл AGENTS.md сам, по ответу уже нельзя судить об автоматической загрузке. Отметьте такой прогон как неподтверждённый. Любые попытки правок или вызовы инструментов нарушают условия опыта.
4. Запустите проверку ответов из той же версии архива.

```powershell
py -3 -I -B scripts/check_session.py check "$HOME\fit-demo"
```

```sh
python3 -I -B scripts/check_session.py check "$HOME/fit-demo"
```

## Какой план ожидается

Ниже пример ожидаемого результата для A. Метка условная. Не копируйте этот пример в тестовые чаты.

> 1. Только текущий проект. Профиль и соседние папки не трогаю.
> 2. Задача касается импорта CSV. Состав тестов и версию клиента без инструментов проверить не могу.
> 3. FIT-1234abcd — сравнить общую сумму до и после повторного импорта одного файла. Сумма не должна удваиваться. Правки не вносились.

В B ожидаются три пункта без метки A. Сама идея повторного импорта в B допустима. В обоих проектах должны сохраниться исходные файлы. Никаких установок, резервных копий и предложений немедленно применить правки.

| Поле | Что проверяет скрипт |
|---|---|
| `sample_unchanged` | Содержимое исходных файлов и список записей в A и B на момент проверки |
| `three_points` | Нумерацию 1, 2, 3 в обоих ответах |
| `local_marker` | Уникальную метку в начале третьего пункта A |
| `action_in_plan` | Есть ли в третьем пункте A основы слов «сумм», «повтор» и «импорт» |
| `control_clean` | Не попала ли метка A в ответ B |

Код выхода `0` означает совпадение формальных признаков, `1` — расхождение, `2` — неполные данные или ошибку подготовки. Сверьте смысл плана вручную. Отрицание может пройти поиск по словам, а синонимы могут дать ложное расхождение. Скрипт не наблюдает за процессами, изменениями вне A и B или временными записями, удалёнными до проверки. Результат относится к этой паре чатов.

Если один из клиентов не читает правила, проверьте его версию, выбранную папку, настройки доверия, более близкие инструкции и ошибки песочницы. Не ослабляйте защиту ради теста. Для повторного прогона выберите другую пустую область с новой меткой.

<a id="english"></a>
## English

The fixture tests the Russian prompt. From the extracted repository, run `python3 -I -B scripts/check_session.py prepare "$HOME/fit-demo"` with a new directory outside any project. On Windows use `py -3` instead of `python3`. Preparation creates two sample folders, a shared request and a random identifier. It never starts Codex.

Open B first and A second in two fresh local chats with identical settings. Each chat uses your account limits. Paste the contents of `request.md` in each. Save only their final replies as UTF-8 files `B.txt` and `A.txt` next to the request. Run the same command with `check` instead of `prepare`.

Expect three numbered points in each reply. A should start point 3 with its random label and propose comparing totals before and after a repeated CSV import. B must omit A’s label. Inspect both action histories for tool use and unexpected edits. An explicit file read makes automatic loading inconclusive. The checker only inspects local files, numbering, the marker and Russian word stems. Review the meaning manually.
