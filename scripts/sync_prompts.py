"""Keep the README prompts, catalogs, manual recipes and offline page in sync."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy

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


# The picker needs only a short plan. The standalone REPORT files remain
# available separately for manual use and never supply the picker's text.
BRIEF = {
    "ru": """Только отчёт. Без запуска процедур, правок, установок, сети и секретов.
## 1. Подтверди область и проверь, что уже есть.
## 2. Предложи нужные навыки без дублей.
## 3. Дай короткий план с проверкой. Остановись.""",
    "en": """Report only. No recipe execution, writes, installs, network or secrets.
## 1. Confirm scope and check what exists.
## 2. Recommend useful skills without duplicates.
## 3. Give a short plan with a check. Stop there.""",
}

# Share the installer's names and frontmatter rules, also under python -I.
INSTALLER = runpy.run_path(str(ROOT / "scripts" / "recipes.py"))
RECIPES = tuple(INSTALLER["NAMES"])

# The offline picker still ships 2.1. Only the two revised pairs need archived text.
CATALOG_ONLY = {"task", "handoff", "parallel", "tune", "audit", "replay"}
PICKER_SNAPSHOTS = {"coverage", "review"}


CATALOGS = {"ru": "README.ru.md", "en": "README.md"}


def welcome_prompt(lang):
    """The first visible code block in each README is the copy button's source."""
    file = CATALOGS[lang]
    intro = (ROOT / file).read_text(encoding="utf-8").split("<details>", 1)[0]
    blocks = re.findall(r"^```text\n(.+?)\n```$", intro, re.M | re.S)
    if len(blocks) != 1 or intro.count("```") != 2:
        raise ValueError(f"{file}: expected one copyable text block before the first disclosure.")
    prompt = blocks[0]
    url = f"https://github.com/Antyhc/codex-fit/blob/main/recipes/{file}"
    if (len(prompt) > 600 or prompt != prompt.strip() or url not in prompt.splitlines()
            or re.findall(r"https?://\S+", prompt) != [url]):
        raise ValueError(f"{file}: expected a short profile prompt with just its own catalog URL.")
    return prompt


def read_recipes(*, picker=False):
    """Only distribute complete, paired instruction files with predictable skill names."""
    result = {}
    seen = set()
    known = {key + ext for key in RECIPES for ext in (".md", ".en.md")}
    extra = {p.name for p in (ROOT / "recipes").glob("*.md")} - known - set(CATALOGS.values())
    if extra:
        raise ValueError(f"Unregistered recipes: {sorted(extra)}")
    for key in RECIPES:
        if picker and key in CATALOG_ONLY:
            continue
        folder = ROOT / "recipes"
        if picker and key in PICKER_SNAPSHOTS:
            folder /= "picker-2.1"
        pair = {}
        for lang, suffix in (("ru", ""), ("en", ".en")):
            path = folder / (key + suffix + ".md")
            raw = path.read_bytes().decode("utf-8")
            name, _ = INSTALLER["metadata"](key, raw)
            labels = (("Когда", "Пропустить", "Как", "В чат", "Проверка", "Плохо", "Хорошо") if lang == "ru"
                      else ("When", "Skip", "How", "Return", "Check", "Bad", "Good"))
            if (len(raw.splitlines()) > 25 or not raw.endswith("\n") or "\r" in raw
                    or "```" in raw or any(raw.count(f"**{label}**") != 1 for label in labels)
                    or any(not re.search(rf"^\*\*{label}\*\* — \S", raw, re.M) for label in labels[-2:])):
                raise ValueError(f"{path.name}: incomplete recipe, unsafe markup or more than 25 lines.")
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
    for name, file in (("base", "START.md"), ("englishBase", "START.en.md")):
        guide = (ROOT / file).read_text(encoding="utf-8")
        heading = re.match(r"# Codex Fit (v[0-9]+\.[0-9]+\.[0-9]+) ", guide)
        if not heading or (version is not None and version != heading.group(1)):
            raise ValueError(f"{file}: expected matching Codex Fit vX.Y.Z in both headings.")
        version = heading.group(1)
        report = report_only(guide, file)
        if reports is not None:
            reports[ROOT / file.replace("START", "REPORT")] = report
        text = embed(text, name, guide)
    text = embed(text, "welcomePrompt", {lang: welcome_prompt(lang) for lang in CATALOGS})
    if reports is not None:
        for lang, file in CATALOGS.items():
            reports[ROOT / "recipes" / file] = INSTALLER["catalog"](lang)
            for profile in INSTALLER["PROFILES"]:
                path = ROOT / "recipes" / "profiles" / file.replace("README", profile)
                # Reject links and junctions before writing generated content.
                INSTALLER["exists"](path, directory=False)
                reports[path] = INSTALLER["catalog"](lang, profile)
    text = embed(text, "recipeBrief", BRIEF)
    skills = read_recipes()
    if reports is not None:
        # Keep a single discoverable name for third-party installers.
        # The bilingual Markdown in recipes/ is the editable source.
        folders = {pair["name"] for pair in skills.values()}
        root = ROOT / "skills"
        if root.is_symlink():
            raise ValueError("The distribution root cannot be a link.")
        if root.exists():
            for folder in root.iterdir():
                if folder.is_symlink() or folder.name not in folders or not folder.is_dir():
                    raise ValueError(f"Unexpected distribution path: {folder.name}")
                for item in folder.iterdir():
                    if item.is_symlink() or item.name != "SKILL.md" or not item.is_file() or item.stat().st_nlink != 1:
                        raise ValueError(f"Unexpected file in {folder.name}. Ship only SKILL.md.")
        for pair in skills.values():
            reports[root / pair["name"] / "SKILL.md"] = pair["en"]
    picker = read_recipes(picker=True)
    for prefix in ("pick-", "allow-", "allowWrap-", "name-", "allowName-"):
        ids = re.findall(rf'id="{prefix}([a-z0-9-]+)"', text)
        if sorted(ids) != sorted(picker):
            raise ValueError(f"Recipe controls do not match the offline picker: {prefix}")
    groups = re.findall(r'<details class="skillGroup" id="group-([\w-]+)"[^>]*>(.*?)</details>', text, re.S)
    if len(set(key for key, _ in groups)) != len(groups) or any(
            'id="pick-' not in body or not re.search(r'<summary><span data-en="[^"]+">[^<]+</span>', body)
            for _, body in groups):
        raise ValueError("Each recipe group needs a unique ID, both labels and at least one recipe.")
    cards = [key for _, body in groups for key in re.findall(r'id="pick-([\w-]+)"', body)]
    if sorted(cards) != sorted(picker):
        raise ValueError("Every recipe belongs to exactly one manual picker group.")
    text = embed(text, "recipeFiles", picker)
    # Only the published, anonymous experiment is bundled. No local traces.
    experiment = {}
    report = runpy.run_path(str(ROOT / "scripts/ab_report.py"))
    for name in ("auto", "named", "recheck", "selection"):
        rows = json.loads((ROOT / f"examples/ab/{name}.json").read_text(encoding="utf-8"))
        pairs = report["group_runs"](rows)
        if any(set(pair) != {"A", "B"} for pair in pairs.values()):
            raise ValueError("The published experiment contains an unfinished pair.")
        totals = report["report"](pairs)["all"]
        experiment[name] = {
            "valid": totals["valid_pairs"], "tokens": totals["metrics"]["total"]["sum"],
            **{arm: {"format": "codex-fit/1", "runs": [pair[arm] for pair in pairs.values()]} for arm in "AB"}
        }
    text = embed(text, "measuredRuns", experiment)
    build = runpy.run_path(str(ROOT / "scripts/large_report.py"))["report"]
    data = {}
    for key, filename in (("standard", "large"), ("visible", "descriptions")):
        rows = json.loads((ROOT / f"examples/ab/{filename}.json").read_text(encoding="utf-8"))
        data[key] = build(rows, key == "visible")
        pairs = data[key]["pairs"]["BC"]
        if (any(arm["runs"] != 6 for arm in data[key]["arms"].values())
                or any(pairs[t]["attempted"] != 2 for t in ("logs", "search", "precommit"))):
            raise ValueError(f"Incomplete published series in {filename}.")
    text = embed(text, "largeRuns", data)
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
    stale = [p for p, content in outputs.items() if not p.exists() or p.read_bytes() != content.encode("utf-8")]
    if not stale:
        print("README prompts, catalogs, reports, recipes, SKILL.md files and offline scripts match.")
    elif args.check:
        names = ", ".join(p.relative_to(ROOT).as_posix() for p in stale)
        raise SystemExit(f"Out of sync: {names}. Run scripts/sync_prompts.py.")
    else:
        for path in stale:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(outputs[path], encoding="utf-8", newline="\n")
            print(f"Updated {path.name}.")


if __name__ == "__main__":
    main()
