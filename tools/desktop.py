"""Codex Fit Desktop. One chosen file, local analysis and optional numeric history."""
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
from typing import NamedTuple

CLI = Path(__file__).resolve().with_name("compare.cjs")
MAX_ROWS = 100
STATES = ("ok", "partial", "failed")
ADVICE = {
    "wait": ("Одинаковые проверки статуса. Вынесите ожидание в Smart Wait и вернитесь к результату.",
             "Status checks repeated. Try Smart Wait outside the chat and return when the result changes."),
    "reads": ("Данные прочитаны повторно. Проверьте, достаточно ли одной локальной сводки.",
              "The same content was read again. Check whether a single local summary would do."),
    "large": ("Есть выводы больше 16 КиБ. Передайте сводку и сохраните исходные ошибки для проверки.",
              "Some outputs exceed 16 KiB. Share a summary and keep the original errors for verification."),
    "failure": ("Проверьте причину сбоя. Иногда ненулевой код означает ожидаемый результат.",
                "Check the failure first. A nonzero exit code can also signal an expected result."),
    "incomplete": ("Данных недостаточно. Дождитесь окончания записи и проверьте экспорт CLI.",
                   "Evidence is incomplete. Wait for the file to finish writing and check the CLI export."),
    "missing": ("Часть данных отсутствует. Сверьте счётчики и вывод с исходным запуском.",
                "Some data is missing. Verify the counters and output against the original run."),
    "none": ("Явных сигналов нет. Сверьте правильность ответа перед сравнением расхода.",
             "No clear signals. Check the answer before comparing usage."),
}


class Row(NamedTuple):
    state: int
    tip: int
    total: int | None
    cached: int | None
    calls: int | None
    reads: int | None
    polls: int | None
    large: int | None
    failures: int | None


def checked(data):
    if not isinstance(data, (tuple, list)) or len(data) != len(Row._fields):
        raise ValueError
    if any(v is not None and (type(v) is not int or not 0 <= v <= 2_000_000_000_000) for v in data):
        raise ValueError
    row = Row(*data)
    if row.state not in range(len(STATES)) or row.tip not in range(len(ADVICE)):
        raise ValueError
    if row.total is not None and row.cached is not None and row.cached > row.total:
        raise ValueError
    if row.calls is not None and any(x is not None and x > row.calls for x in row[5:]):
        raise ValueError
    return row


def stamp(path, limit=16*1024*1024):
    if os.name == "nt" and str(path).startswith("\\\\"):
        raise ValueError
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_size > limit
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError
    return info.st_ino, info.st_size, info.st_mtime_ns


def analyze(path):
    stamp(path)
    node = shutil.which("node.exe" if os.name == "nt" else "node")
    if not node or not Path(node).is_absolute() or Path(node).resolve().parent == Path.cwd():
        raise ValueError
    env = {k: v for k, v in os.environ.items() if k not in ("NODE_OPTIONS", "NODE_PATH")}
    proc = subprocess.run([node, CLI, "--doctor", path.absolute()], check=True,
                          capture_output=True, stdin=subprocess.DEVNULL, env=env, timeout=10,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    data = json.loads(proc.stdout)
    values = data["values"]
    return checked(Row(STATES.index(data["status"]), tuple(ADVICE).index(data["recommendation"]),
                       values["total"], values["cached"], values["calls"], values["repeats"],
                       data["repeatedPolls"], (data["outputStats"] or {}).get("over16KiB"),
                       data["failedCommands"]))


def example():
    events = [{"type": "thread.started", "thread_id": "demo"}, {"type": "turn.started"}]
    for i in range(3):
        events.append({"type": "item.completed", "item": {
            "id": str(i), "type": "command_execution", "command": "git status --short",
            "aggregated_output": " M example.txt", "exit_code": 0, "status": "completed"}})
    events.append({"type": "turn.completed", "usage": {
        "input_tokens": 1200, "cached_input_tokens": 800, "output_tokens": 90}})
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "demo.jsonl"
        path.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
        return analyze(path)


def save(path, rows):
    if not 0 < len(rows) <= MAX_ROWS:
        raise ValueError
    raw = json.dumps([1, [checked(row) for row in rows]], separators=(",", ":"))
    with path.open("x", encoding="ascii") as stream:
        stream.write(raw)


def load(path):
    stamp(path, 32768)
    with path.open("rb") as stream:
        raw = stream.read(32769)
    if len(raw) > 32768:
        raise ValueError
    doc = json.loads(raw.decode("utf-8"))
    if (type(doc) is not list or len(doc) != 2 or type(doc[0]) is not int or doc[0] != 1
            or type(doc[1]) is not list or not 0 < len(doc[1]) <= MAX_ROWS):
        raise ValueError
    return [checked(row) for row in doc[1]]


def new_failure(previous, current):
    return ((current.state == 2 and previous.state != 2)
            or (current.failures or 0) > (previous.failures or 0))


ERRORS = (OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.SubprocessError)
TEXT = {
    "hint": ("Выберите экспорт codex exec --json до 16 МиБ. Данные остаются на устройстве.",
             "Choose one codex exec --json export up to 16 MiB. Data stays on this device."),
    "open": ("Открыть JSONL", "Open JSONL"), "demo": ("Пример", "Try demo"),
    "watch": ("Следить за файлом", "Watch file"), "stop": ("Остановить", "Stop watching"),
    "clear": ("Очистить", "Clear"), "load": ("Открыть историю", "Load history"),
    "save": ("Сохранить копию", "Save a copy"), "history": ("История в памяти", "History in memory"),
    "note": ("«Завершён» означает конец запуска. Проверьте ответ отдельно. Прочерк означает, что замера нет.",
             "Complete means the run ended. Verify the answer separately. A dash means no measurement."),
    "states": (("Завершён", "Неполный", "Сбой"), ("Complete", "Partial", "Failed")),
    "metrics": (("Токены", "Из кеша", "Вызовы", "Повт. чтения", "Повт. статуса", ">16 КиБ", "Сбои команд"),
                ("Tokens", "Cached", "Calls", "Repeat reads", "Repeat polls", ">16 KiB", "Cmd failures")),
    "check": ("Выберите файл или посмотрите пример без запуска модели.",
              "Open an export or try the example without calling a model."),
    "error": ("Проверьте файл и наличие Node.js 20+ в PATH. Копии сохраняются только в новые файлы.",
              "Check the file and Node.js 20+ on PATH. Use a new filename when saving."),
    "saved": ("Копия сохранена. Только числа и пропуски.", "Copy saved. Only numbers and missing values."),
    "alert": ("Обнаружен новый сбой", "New failure detected"),
    "active": ("Наблюдение включено", "Watching one file"),
    "current": ("Сейчас", "Current"),
    "status": ("Запуск", "Run"),
}


class Window:
    def __init__(self, root, lang):
        from tkinter import ttk
        self.root, self.en = root, lang == "en"
        self.path = self.timer = self.last = self.row = self.baseline = None
        self.rows, self.notice, self.demo = [], "", False
        root.title("Codex Fit Desktop")
        root.minsize(720, 440)
        root.protocol("WM_DELETE_WINDOW", self.close)
        body = ttk.Frame(root, padding=18)
        body.pack(fill="both", expand=True)
        self.controls = {}
        for group in ("top", "actions", "panel", "history"):
            frame = ttk.Frame(body, padding=(0, 6))
            frame.pack(fill="x")
            if group == "top":
                ttk.Label(frame, text="Codex Fit   /   Doctor", font=("Segoe UI", 18, "bold"),
                          background="#10243d", foreground="#e1fff6", padding=(14, 7)).pack(side="left")
                self.lang = ttk.Button(frame, command=self.toggle)
                self.lang.pack(side="right")
                self.hint = ttk.Label(body)
                self.hint.pack(anchor="w")
            elif group == "actions":
                for key, action in (("open", self.choose), ("demo", self.show_demo),
                                    ("watch", self.watch), ("clear", self.clear)):
                    self.button(frame, key, action)
            elif group == "panel":
                self.heading = ttk.Label(frame, font=("Segoe UI", 11, "bold"))
                self.heading.pack(anchor="w")
                self.advice = ttk.Label(frame, padding=(0, 8), wraplength=680)
                self.advice.pack(anchor="w")
                frame.bind("<Configure>", lambda e: self.advice.configure(wraplength=max(200, e.width - 8)))
                self.note = ttk.Label(frame, wraplength=680)
                self.note.pack(anchor="w")
                frame.bind("<Configure>", lambda e: self.note.configure(wraplength=max(200, e.width - 8)), add="+")
            else:
                self.history = ttk.Label(frame)
                self.history.pack(side="left")
                self.button(frame, "save", self.save_history, "right")
                self.button(frame, "load", self.load_history, "right")
        columns = Row._fields[2:]
        self.table = ttk.Treeview(body, columns=columns, height=8, selectmode="browse")
        from tkinter import font
        measure = font.nametofont("TkHeadingFont").measure
        size = max(148, measure("Try demo · Complete") + 32, measure("Пример · Завершён") + 32)
        self.table.column("#0", width=size, minwidth=size)
        for key, ru, en in zip(columns, *TEXT["metrics"]):
            size = max(98, measure(ru) + 24, measure(en) + 24)
            self.table.column(key, width=size, minwidth=size, anchor="center")
        horizontal = ttk.Scrollbar(body, orient="horizontal", command=self.table.xview)
        horizontal.pack(side="bottom", fill="x")
        scroll = ttk.Scrollbar(body, command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scroll.set, xscrollcommand=horizontal.set)
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.select)
        self.draw()

    def button(self, frame, key, command, side="left"):
        from tkinter import ttk
        b = ttk.Button(frame, command=command, padding=(10, 5))
        b.pack(side=side, padx=3)
        self.controls[key] = b

    def text(self, key):
        return TEXT[key][self.en]

    def toggle(self):
        self.en = not self.en
        self.draw()

    def draw(self):
        self.lang.configure(text="Русский" if self.en else "English")
        self.hint.configure(text=self.text("hint"))
        self.note.configure(text=self.text("note"))
        for key, b in self.controls.items():
            b.configure(text=self.text("stop" if key == "watch" and self.timer else key))
        self.controls["watch"].configure(state="normal" if self.path else "disabled")
        self.controls["save"].configure(state="normal" if self.rows else "disabled")
        self.history.configure(text=f"{self.text('history')}  ·  {len(self.rows)}/{MAX_ROWS}")
        self.table.heading("#0", text=self.text("status"))
        for key, name in zip(Row._fields[2:], self.text("metrics")):
            self.table.heading(key, text=name)
        self.table.delete(*self.table.get_children())
        data = [self.row] if self.preview() else []
        for i, row in enumerate(data + self.rows[::-1]):
            ident = (self.text("demo" if self.demo else "current") if data and i == 0
                     else str(len(self.rows) + len(data) - i))
            title = ident + " · " + self.text("states")[row.state]
            self.table.insert("", "end", iid=str(i), text=title,
                              values=["—" if n is None else f"{n:,}".replace(",", " ") for n in row[2:]])
        self.details(self.row)

    def preview(self):
        return self.demo or (self.row is not None and self.row.state == 1)

    def details(self, row):
        title = self.text(self.notice) if self.notice else ""
        if row:
            title = " · ".join(filter(None, (title, self.text("states")[row.state])))
        if self.timer:
            title = self.text("active") + (" · " + title if title else "")
        self.heading.configure(text=title or "Doctor")
        self.advice.configure(text=tuple(ADVICE.values())[row.tip][self.en] if row else self.text("check"))

    def select(self, event):
        selected = self.table.selection()
        if selected:
            i = int(selected[0])
            self.details(self.row if self.preview() and not i else self.rows[-1-i+int(self.preview())])

    def reset(self):
        if self.timer:
            self.root.after_cancel(self.timer)
        self.path = self.timer = self.row = self.last = self.baseline = None
        self.notice, self.demo = "", False

    def clear(self):
        self.reset()
        self.rows.clear()
        self.draw()

    def close(self):
        self.reset()
        self.root.destroy()

    def show_demo(self):
        self.reset()
        try:
            self.row, self.demo = example(), True
        except ERRORS:
            self.notice = "error"
        self.draw()

    def choose(self):
        from tkinter import filedialog
        name = filedialog.askopenfilename(filetypes=[("Codex JSONL", "*.jsonl")])
        if name:
            self.reset()
            self.path = Path(name)
            self.read()

    def read(self):
        try:
            now = stamp(self.path)
            if now == self.last:
                return
            row = analyze(self.path)
            if self.baseline and new_failure(self.baseline, row):
                self.notice = "alert"
                self.root.bell()
            else:
                self.notice = ""
            self.last, self.row = now, row
            # A turn in progress hides its counters. Retain the last measurement
            # for alerts only, never for display or history.
            if self.baseline and row.failures is None:
                self.baseline = self.baseline._replace(state=row.state) if row.state != 1 else self.baseline
            else:
                self.baseline = row
            if row.state != 1:
                self.rows.append(row)
                del self.rows[:-MAX_ROWS]
        except ERRORS:
            self.reset()
            self.notice = "error"
        self.draw()

    def watch(self):
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None
        else:
            self.timer = self.root.after(5000, self.poll)
        self.draw()

    def poll(self):
        self.timer = self.root.after(5000, self.poll)
        self.read()

    def save_history(self):
        from tkinter import filedialog
        name = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if name:
            try:
                save(Path(name), self.rows)
                self.notice = "saved"
            except ERRORS:
                self.notice = "error"
            self.draw()

    def load_history(self):
        from tkinter import filedialog
        name = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if name:
            try:
                rows = load(Path(name))
                self.reset()
                self.rows, self.row = rows, rows[-1]
            except ERRORS:
                self.notice = "error"
            self.draw()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--lang", choices=["ru", "en"], default="ru")
    parser.add_argument("--smoke", action="store_true", help="Test a synthetic run in a hidden Tk window")
    args = parser.parse_args()
    try:
        import tkinter as tk
    except ImportError:
        print('{"error":"tk"}')
        return 2
    try:
        root = tk.Tk()
        if args.smoke:
            root.withdraw()
        window = Window(root, args.lang)
        if args.smoke:
            window.show_demo()
            for _ in range(2):
                root.update_idletasks()
                if (window.row is None or window.row.total != 1290 or window.row.polls != 2
                        or window.advice.cget("text") != ADVICE["wait"][window.en]
                        or len(window.table.get_children()) != 1 or window.rows):
                    raise ValueError
                window.toggle()
            window.close()
            print('{"smoke":"passed","languages":2,"demo":true}')
        else:
            root.mainloop()
    except (tk.TclError, *ERRORS):
        print('{"error":"display_or_doctor"}')
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
