"""Summarize anonymous paired trials and export them for Codex Fit. No model calls."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median

CONDITIONS = ("version", "model", "effort", "conditions")
TOKENS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
METRICS = ("total", "input", "cached", "uncached", "output", "duration_ms", "calls")
CHOICES = {
    "arm": ("A", "B"), "order": ("AB", "BA"), "status": ("ok", "failed", "partial"),
    "quality": ("pass", "fail", "unknown"), "activation": ("seen", "not_seen", "unknown"),
}


def counter(value):
    if value is not None and (type(value) is not int or not 0 <= value <= 10**12):
        raise ValueError("Invalid run counter")
    return value


def validate_checks(row, run):
    """Reject contradictory pass labels, preserving older rows without these checks."""
    for k in ("forbidden", "changed", "shell_ok", "git_evidence", "answer_ok"):
        if k in row:
            if type(row[k]) is not bool:
                raise ValueError("Invalid run check")
            run[k] = row[k]
    mode, gate = row.get("mode"), row.get("gate", "strict")
    if mode is not None and (not isinstance(mode, str) or not mode.isidentifier() or len(mode) > 32):
        raise ValueError("Invalid activation mode")
    if gate not in ("strict", "evidence"):
        raise ValueError("Invalid verification gate")
    run["mode"], run["gate"] = mode, gate
    alternate = gate == "evidence" and run["task"] == "precommit" and run.get("git_evidence")
    if mode in ("prepared", "prompt_hook"):
        # A investigates the fixture. B must answer from the supplied data alone.
        calls = counter(row.get("calls"))
        alternate = run["arm"] == "B" and calls == 0 and run.get("shell_ok") is False
        investigated = run["arm"] == "A" and calls and run.get("shell_ok") is True
        if run["quality"] == "pass" and not (
                (alternate or investigated) and row.get("source_ok") is True
                and run["activation"] == "not_seen" and run.get("answer_ok") is True
                and run.get("changed") is False and run.get("forbidden") is False):
            run["quality"] = "fail"
    if mode == "automatic" and run["quality"] == "pass" and not (
            row.get("source_ok") is True and run.get("shell_ok") is True and row.get("calls") == 1
            and run.get("answer_ok") is True and run.get("changed") is False
            and run.get("forbidden") is False and run["activation"] == "not_seen"):
        run["quality"] = "fail"
    if run["quality"] == "pass" and (
            run.get("forbidden") or run.get("changed") or run.get("answer_ok") is False
            or (run.get("shell_ok") is False and not alternate)):
        run["quality"] = "fail"


def group_runs(rows):
    """Match the website's limits and explicitly select fields, including inside usage."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
        raise ValueError("Expected 1–500 pairs")
    groups = {}
    for row in rows:
        if not isinstance(row, dict) or any(row.get(k) not in choices for k, choices in CHOICES.items()):
            raise ValueError("Invalid run labels")
        run = {k: row[k] for k in CHOICES}
        for k in ("task", *CONDITIONS):
            value = row.get(k)
            if not isinstance(value, str) or not value.strip() or len(value) > 120 or value != value.strip():
                raise ValueError("Expected short task and condition labels")
            run[k] = value
        validate_checks(row, run)
        for k in ("trial", "duration_ms", "calls"):
            run[k] = counter(row.get(k))
        if not run["trial"]:
            raise ValueError("Trial numbers start at 1")
        usage = row.get("usage")
        if usage is not None and not isinstance(usage, dict):
            raise ValueError("Invalid usage")
        counts = {k: counter((usage or {}).get(k)) for k in TOKENS}
        for part, whole in (("cached_input_tokens", "input_tokens"), ("reasoning_output_tokens", "output_tokens")):
            if None not in (counts[part], counts[whole]) and counts[part] > counts[whole]:
                raise ValueError("Usage breakdown exceeds the corresponding count")
        run["usage"] = counts if usage is not None else None
        # Both rows describe the same expectation for the candidate arm.
        run["expected"] = "off" if run["mode"] in ("selection", "prepared", "prompt_hook", "automatic") else "on"
        if run["mode"] == "selection" and run["calls"] == 0 and run.get("forbidden") is False:
            run["activation"] = "not_seen"
        pair = groups.setdefault((run["task"], run["trial"]), {})
        if run["arm"] in pair or any(r["order"] != run["order"] for r in pair.values()):
            raise ValueError("Duplicate arm or conflicting order in a pair")
        pair[run["arm"]] = run
    if len(groups) > 500:
        raise ValueError("Expected 1–500 pairs")
    return groups


def measurements(run):
    usage = run["usage"] or {}
    incoming, cached, outgoing = (usage.get(k) for k in TOKENS[:3])
    return dict(total=None if None in (incoming, outgoing) else incoming + outgoing,
                uncached=None if None in (incoming, cached) else incoming - cached,
                input=incoming, cached=cached, output=outgoing,
                duration_ms=run["duration_ms"], calls=run["calls"])


def metric(pairs, key):
    """Keep unknown aggregates null. Count directions only for observed pairs."""
    values = [(a[key], b[key]) for a, b in pairs if None not in (a[key], b[key])]

    def compare(fn):
        if not values or len(values) != len(pairs):
            return None
        a, b = map(fn, zip(*values))
        return {"A": a, "B": b, "change_pct": round(100 * (b - a) / a, 3) if a else None}

    return {"pairs": len(values), "sum": compare(sum), "median": compare(median),
            "lower": {"A": sum(a < b for a, b in values), "B": sum(b < a for a, b in values),
                      "ties": sum(a == b for a, b in values)}}


def section(pairs):
    def passed(r):
        return r["quality"] == "pass" and r["status"] == "ok"

    runs = {}
    for arm in "AB":
        actual = [pair[arm] for pair in pairs if arm in pair]
        runs[arm] = {"attempted": len(actual), "passed": sum(map(passed, actual)),
                     "activation": {k: sum(r["activation"] == k for r in actual) for k in CHOICES["activation"]}}
    # Keep inactive B runs. Excluding them would change the question being measured.
    valid = [(measurements(p["A"]), measurements(p["B"])) for p in pairs
             if len(p) == 2 and all(map(passed, p.values()))
             and p["A"]["activation"] != "seen"
             and all(p["A"][k] == p["B"][k] for k in (*CONDITIONS, "mode", "gate"))]
    return {"runs": runs, "pairs": len(pairs), "valid_pairs": len(valid),
            "contaminated": runs["A"]["activation"]["seen"],
            "metrics": {k: metric(valid, k) for k in METRICS}}


def report(groups):
    pairs = list(groups.values())
    return {"all": section(pairs),
            "tasks": {task: section([p for (name, _), p in groups.items() if name == task])
                      for task in sorted({name for name, _ in groups})},
            "orders": {order: section([p for p in pairs if next(iter(p.values()))["order"] == order])
                       for order in ("AB", "BA")}}


def summarize(rows):
    return report(group_runs(rows))


def export(rows, directory):
    groups = group_runs(rows)
    summary = report(groups)
    directory = Path(directory)
    directory.mkdir()
    files = {"summary": summary}
    for arm in "AB":
        runs = [pair.get(arm, {"task": name, "trial": trial, "status": "missing", "expected": "on"})
                for (name, trial), pair in groups.items()]
        # The web comparator compares only "conditions", not custom mode/gate fields.
        for run in runs:
            if run["status"] != "missing" and (run["mode"] is not None or run["gate"] != "strict"):
                labels = [run["conditions"], run["mode"], run["gate"]]
                run["conditions"] = hashlib.sha256(json.dumps(labels).encode()).hexdigest()
        files[arm] = {"format": "codex-fit/1", "runs": runs}
    for stem, data in files.items():
        with (directory / (stem + ".json")).open("x", encoding="utf-8", newline="\n") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write("\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows", type=Path, help="JSON array of anonymous trials")
    parser.add_argument("directory", type=Path, help="New folder for A.json, B.json and summary.json")
    args = parser.parse_args()
    try:
        result = export(json.loads(args.rows.read_text(encoding="utf-8-sig")), args.directory)
    except (OSError, ValueError):
        parser.error("Check the run data and choose a new output directory.")
    print(json.dumps(result["all"], indent=2))
