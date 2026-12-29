"""Sync procedure files, short plans, advanced guides and local scripts into one offline page."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "Codex-Fit.html"


def report_only(guide, file):
    """Reject ambiguous boundaries before publishing any part of a guide."""
    preamble, *sections = re.split(r"(?m)^(?=[ \t]*##(?!#))", guide)
    if (len(sections) != 6 or
            any(not re.match(rf"## {i}\. \S[^\n]*\n\s*\S", section)
                for i, section in enumerate(sections[:5], 1)) or
            not sections[5].startswith(("## Откат по просьбе пользователя\n", "## Rollback on request\n"))):
        raise ValueError(f"{file}: expected steps 1–5 in order, then rollback.")

    # Only the initial three bullets are modes. Keep all scope choices in step 1.
    intro, _, choices = preamble.partition("\n- **")
    modes = ("- **" + choices).rstrip().splitlines()
    labels = (("Только отчёт", "Без установок", "С установками") if file == "START.md"
              else ("Report only", "No installs", "Allow installs"))
    if len(modes) != 3 or any(not line.startswith(f"- **{label}.** ") for line, label in zip(modes, labels)):
        raise ValueError(f"{file}: expected report, settings and installation modes before step 1.")
    report = intro + "\n" + modes[0] + "\n\n" + "".join(sections[:3]).rstrip() + "\n"
    if "changes.md" in report or "SHA256SUMS" in report:
        raise ValueError(f"{file}: change records belong after step 3.")
    # Keep validating the long report used by advanced setup. The entry point needs
    # only a boundary, a no-write contract and three short questions.
    heading, _, confirmation, *_ = intro.splitlines()
    heading = heading.split(" · ", 1)[0]
    if file == "START.md":
        return f"""{heading} · Готовые процедуры

{confirmation}

- **Только отчёт.** Оцени процедуры, не выполняй их. Без записей, установок, сети и раскрытия секретов.

## 1. Проверь в выбранной области, что уже работает. Другие проекты не открывай.
## 2. Предложи, какие процедуры включить и какие дублируют имеющиеся. Неизвестное отметь.
## 3. Дай короткий план с причиной и способом проверки. Остановись.
"""
    return f"""{heading} · Ready-to-use recipes

{confirmation}

- **Report only.** Evaluate the recipes without running them. No writes, installs, network access or secrets.

## 1. Check what already works in the chosen scope. Stay out of other projects.
## 2. Recommend which recipes to enable, flag duplicates and mark unknowns.
## 3. Give a short plan with reasons and a way to verify it. Stop there.
"""


RECIPES = ("logs", "search", "form", "calls", "precommit")


def read_recipes():
    """Only distribute complete, paired instruction files with predictable skill names."""
    result = {}
    seen = set()
    for key in RECIPES:
        pair = {}
        for lang, suffix in (("ru", ""), ("en", ".en")):
            path = ROOT / "recipes" / (key + suffix + ".md")
            raw = path.read_text(encoding="utf-8")
            labels = (("Когда", "Как", "В чат", "Проверка") if lang == "ru"
                      else ("When", "How", "Return", "Check"))
            meta = re.match(r"---\nname: (codex-fit-[a-z0-9-]+)\ndescription: [^\n]+\n---\n\n# ([^\n]+)\n", raw)
            if (not meta or len(raw.splitlines()) > 25 or not raw.endswith("\n")
                    or "```" in raw or any(f"**{label}**" not in raw for label in labels)):
                raise ValueError(f"{path.name}: malformed recipe or longer than 25 lines.")
            name = meta.group(1)
            if name in seen or name != pair.setdefault("name", name):
                raise ValueError(f"{path.name}: duplicate or mismatched skill name.")
            pair[lang] = raw
            pair[lang + "Sha"] = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        result[key] = pair
        seen.add(pair["name"])
    return result


def embed(text, name, data):
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    payload = payload.replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    text, count = re.subn(rf"^const {name} = .*;$", lambda _: f"const {name} = {payload};",
                          text, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"Expected one embedded source for {name}, found {count}.")
    return text


def render(text, reports=None):
    version = None
    short = {}
    for name, file in (("base", "START.md"), ("englishBase", "START.en.md")):
        guide = (ROOT / file).read_text(encoding="utf-8")
        heading = re.match(r"# Codex Fit (v[0-9]+\.[0-9]+\.[0-9]+) ", guide)
        if not heading or (version is not None and version != heading.group(1)):
            raise ValueError(f"{file}: expected matching Codex Fit vX.Y.Z in both headings.")
        version = heading.group(1)
        report = report_only(guide, file)
        if reports is not None:
            reports[ROOT / file.replace("START", "REPORT")] = report
        short["ru" if name == "base" else "en"] = report
        text = embed(text, name, guide)
    text = embed(text, "recipeBrief", short)
    text = embed(text, "recipeFiles", read_recipes())
    for name in ("usage", "maintenance"):
        engine = (ROOT / f"scripts/{name}.cjs").read_text(encoding="utf-8").rstrip()
        start, end = f"// BEGIN FIT {name.upper()}", f"// END FIT {name.upper()}"
        if "</script" in engine.lower() or start in engine or end in engine:
            raise ValueError(f"Unsafe delimiter in {name}.")
        if text.count(start) != 1 or text.count(end) != 1:
            raise ValueError(f"Expected one embedded copy of {name}.")
        text, count = re.subn(rf"(?ms)^{start}\n.*?^{end}$",
                              lambda _: "\n".join((start, engine, end)), text)
        if count != 1:
            raise ValueError(f"Missing delimiters for {name}.")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on drift without writing.")
    args = parser.parse_args()
    outputs = {}
    outputs[PAGE] = render(PAGE.read_text(encoding="utf-8"), outputs)
    stale = [p for p, content in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != content]
    if not stale:
        print("Both reports, recipe files, embedded prompts and offline scripts match.")
    elif args.check:
        names = ", ".join(p.name for p in stale)
        raise SystemExit(f"Out of sync: {names}. Run scripts/sync_prompts.py.")
    else:
        for path in stale:
            path.write_text(outputs[path], encoding="utf-8", newline="\n")
            print(f"Updated {path.name}.")


if __name__ == "__main__":
    main()
