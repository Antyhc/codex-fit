"""Summarize Codex Fit 1.8 counter files. Offline, no model access, no output files."""
import argparse
import json
from pathlib import Path
import runpy

stats = runpy.run_path(str(Path(__file__).with_name("ab_report.py")))
TASKS = ("logs", "search", "precommit")
METRICS = ("total", "uncached", "duration_ms", "calls")


def groups(rows, labels):
    if not isinstance(rows, list) or not rows or len(rows) > 240:
        raise ValueError("Expected 1 to 240 runs")
    result = {}
    for row in rows:
        arm = row["arm"]
        task = row["task"]
        if arm not in tuple(labels) or task not in TASKS or sorted(row["order"]) != sorted(labels):
            raise ValueError("Unexpected arm, task or order")
        for key in ("changed", "forbidden", "answer_ok", "shell_ok", "git_evidence", "helper_ok"):
            if type(row[key]) is not bool:
                raise ValueError("Invalid run flags")
        # Validate counters and re-check quality using the same rules as the two-arm report.
        checked = stats["group_runs"]([{**row, "arm": "A", "order": "AB", "gate": "evidence"}])
        run = next(iter(checked.values()))["A"]
        run["helper_ok"] = row["helper_ok"]
        if (arm == "A" and run["activation"] == "seen") or (arm != "D" and run["helper_ok"]):
            raise ValueError("Unexpected skill or helper in control")
        group = result.setdefault((task, row["trial"]), {})
        if arm in group or len(group) >= len(labels) or row["order"][len(group)] != arm:
            raise ValueError("Duplicate or out-of-order run")
        if any(other["order"] != row["order"] for other in group.values()):
            raise ValueError("Conflicting order")
        run["order"] = row["order"]
        group[arm] = run
    return result


def passed(run):
    return run["quality"] == "pass" and run["status"] == "ok"


def compare(blocks, comparison):
    a, b = comparison
    complete = []
    for block in blocks:
        if not (a in block and b in block and passed(block[a]) and passed(block[b])):
            continue
        if any(block[a][k] != block[b][k] for k in stats["CONDITIONS"]):
            continue
        pair = tuple(stats["measurements"](block[k]) for k in comparison)
        if all(r["total"] is not None for r in pair):
            complete.append(pair)
    metrics = {k: stats["metric"](complete, k) for k in METRICS}
    output = {"pairs": len(complete), "attempted": len(blocks), "lower": metrics["total"]["lower"]["B"]}
    for key in METRICS:
        values = metrics[key]["median" if key == "duration_ms" else "sum"]
        output[key] = [values["A"], values["B"]] if values else None
    return output


def report(rows, descriptions=False):
    labels = "BC" if descriptions else "ABCD"
    trials = groups(rows, labels)
    arms = {}
    for arm in labels:
        runs = [t[arm] for t in trials.values() if arm in t]
        tokens = [stats["measurements"](r)["total"] for r in runs]
        arms[arm] = dict(runs=len(runs), passed=sum(map(passed, runs)),
                         reads=sum(r["activation"] == "seen" for r in runs),
                         helpers=sum(r["helper_ok"] for r in runs),
                         tokens=sum(tokens) if None not in tokens else None)
    pairs = {}
    for ab in (["BC"] if descriptions else ["AD", "AB", "BC", "BD", "CD"]):
        pairs[ab] = {"all": compare(trials.values(), ab)}
        for task in TASKS:
            pairs[ab][task] = compare([v for (k, _), v in trials.items() if k == task], ab)
        for order in (ab, ab[::-1]):
            subset = [v for v in trials.values()
                      if "".join(c for c in next(iter(v.values()))["order"] if c in ab) == order]
            pairs[ab][order] = compare(subset, ab)
    return {"arms": arms, "pairs": pairs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("rows", type=Path)
    parser.add_argument("--descriptions", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.rows.read_text(encoding="utf-8-sig"))
        print(json.dumps(report(data, args.descriptions), indent=2))
    except (ValueError, KeyError, TypeError, OSError):
        parser.error("Check the run data, order and --descriptions option.")
