# Smart Wait · Дождаться результата

[English](#english) · [На главную](../README.ru.md) · [Исходный код](../tools/wait.py) · [Apache 2.0](../LICENSE)

Запустите одну команду в отдельном терминале, если сборка или тесты ещё идут. Скрипт сам проверит состояние и напечатает одну строку JSON. Если есть уведомление о готовности, достаточно его. Программа не вызывает модель, не приостанавливает активный чат и не перезапускает проверки.

Нужен Python 3.10+ без пакетов. В примерах для Windows замените PID и имена файлов своими. На Linux и macOS замените `py -3` на `python3`. Для другого доверенного проекта укажите полный путь к скрипту. Пути входных файлов задавайте от рабочего каталога, без ссылок и `..`.

```powershell
py -3 -I -B tools/wait.py --pid 12345 --timeout 300
py -3 -I -B tools/wait.py --file build/done.flag --timeout 600
py -3 -I -B tools/wait.py --run-json run.json --expect-jobs 3
```

- `exited` означает, что наблюдавшийся процесс завершился. Проверьте код выхода у запустившей его программы. Если PID изначально отсутствовал, результат — `not_found`. Повторное использование PID и ожидание очистки процесса ОС могут задержать обнаружение.
- `present` означает, что обычный файл уже существует. Возьмите уникальный маркер для текущей сборки, создаваемый после окончания записи. Содержимое маркера не читается.
- `--run-json` сразу разбирает один сохранённый снимок GitHub Actions в UTF-8 до 4 МиБ. `waiting` означает, что работа продолжалась на момент снимка. Укажите число ожидаемых заданий, если оно известно. По обрезанному списку без этого числа нельзя обнаружить пропажу целого задания.

Если GitHub пометил запуск как неуспешный, а среди полученных заданий есть только успехи и отмены, в отчёте будет пометка only_cancellations_visible. Код возврата останется 1. Проверьте очередь, причину отмены и полный список заданий, прежде чем искать дефект в коде.

## GitHub Actions по выбору

Только следующие две команды используют сеть. Нужен уже настроенный [GitHub CLI](https://cli.github.com/manual/gh_run_view) (MIT). Учитывайте права текущего аккаунта и лимиты API. Выберите первый вариант для одного снимка в локальном файле или второй для ожидания в терминале. Замените репозиторий и номер запуска. Сохраняйте снимок вне Git под новым именем, он может содержать имена заданий и ссылки. В Windows PowerShell используйте `| Set-Content -Encoding utf8 run.json` вместо `> run.json`.

```sh
gh run view 123456 --repo github.com/OWNER/REPO --json status,conclusion,jobs,headSha,attempt,databaseId > run.json
python3 -I -B tools/wait.py --github-run 123456 --repo OWNER/REPO --expect-jobs 3 --timeout 900
```

Скрипт опрашивает GitHub раз в 15 секунд, локальные условия — раз в секунду. Ожидание ограничено 600 секундами по умолчанию, допустимо 1–86 400. Один вызов `gh` ограничен 30 секундами. Ctrl+C останавливает ожидание. Установка, фоновая служба и откат не требуются.

```json
{"status":"failed","jobs":3,"passed":1,"failed":1,"cancelled":1,"pending":0,"unknown":0}
```

В примере отмена одного задания не скрывает сбой другого. Если нужна помощь Codex, сначала проверьте сводку и передайте только необходимые данные. [Навык разбора CI](../recipes/ci.md) поможет, когда есть журнал сбоя.

| Код | Результат |
|---|---|
| 0 | `passed` для завершённого успешного запуска со всеми успешными заданиями. Для локальных условий `present` и `exited` подтверждают только событие. |
| 1 | `failed` — сбой запуска или задания. |
| 2 | Нет подтверждения. При `incomplete` проверьте отмены, пропуски и число заданий. При `changed` сменились запуск, ревизия или попытка. При `unavailable` проверьте параметры, формат и права. Также возможны `waiting`, `not_found`, `interrupted`. |
| 3 | `timeout` — истекло время проверки или ожидания. |

<a id="english"></a>
## Smart Wait · Wait for a result

When a run fails but the available jobs only show successes and cancellations, look for only_cancellations_visible. The exit code stays 1. Check the queue, reason for cancellation and completeness of the job list before investigating code.

[Home](../README.md) · [Source](../tools/wait.py) · [Apache 2.0](../LICENSE)

Run one command in a separate terminal while tests or a build are still in progress. Skip this step if an existing notification already works. The script prints one JSON line, makes no model calls and never reruns a job. It cannot pause an active agent.

Use Python 3.10+ on Linux, macOS or Windows with no extra packages. On Windows replace `python3` with `py -3`. For another trusted project, use the absolute path to the script. Supply input files relative to the working directory without links or `..`. Replace the examples with your own PID or file names.

```sh
python3 -I -B tools/wait.py --pid 12345 --timeout 300
python3 -I -B tools/wait.py --file build/done.flag --timeout 600
python3 -I -B tools/wait.py --run-json run.json --expect-jobs 3
```

- `exited` means a previously observed process ended. Check its exit code with the program that launched it. An initially missing PID yields `not_found`. PID reuse or delayed process cleanup can delay detection.
- `present` means a regular file exists, even if it was already there. Choose a fresh marker created only after the producer finishes writing. Marker contents stay unread.
- `--run-json` immediately checks one saved GitHub Actions snapshot in UTF-8, up to 4 MiB. A `waiting` snapshot was still active. Specify the expected job count when known. A missing job in a truncated list can otherwise go unnoticed.

### Optional network check

Only the next two commands use the network. They require a configured [GitHub CLI](https://cli.github.com/manual/gh_run_view) (MIT) with suitable access and available API quota. Replace the repository and run ID. Choose a single snapshot or live checks. Save the snapshot under a fresh name outside version control. It can contain names and URLs. In Windows PowerShell use `| Set-Content -Encoding utf8 run.json` instead of `> run.json`.

```sh
gh run view 123456 --repo github.com/OWNER/REPO --json status,conclusion,jobs,headSha,attempt,databaseId > run.json
python3 -I -B tools/wait.py --github-run 123456 --repo OWNER/REPO --expect-jobs 3 --timeout 900
```

The script checks GitHub every 15 seconds or local state every second. The default timeout is 600 seconds, configurable from 1 to 86,400. Each `gh` call has a 30-second limit. Press Ctrl+C to stop. No service, installation or rollback is needed.

```json
{"status":"failed","jobs":3,"passed":1,"failed":1,"cancelled":1,"pending":0,"unknown":0}
```

A cancellation leaves the other job's failure visible. Review the summary before sharing. If you have a failure log, use [CI failure groups](../skills/codex-fit-group-ci-errors/SKILL.md) with only the evidence needed.

| Exit | Result |
|---|---|
| 0 | `passed` requires a completed successful run with all jobs successful. Local `present` and `exited` confirm only the event. |
| 1 | `failed` indicates a failed run or job. |
| 2 | Unconfirmed. For `incomplete` check cancellations, skips and job counts. For `changed` check the run, revision and attempt. For `unavailable` check arguments, format and permissions. Also covers `waiting`, `not_found` and `interrupted`. |
| 3 | `timeout` means the check or wait reached its deadline. |
