"""Recalculate the two Codex Fit 2.1 experiments. No model or project execution."""
import json
from pathlib import Path
import re
from statistics import median

DATA = Path(__file__).resolve().parents[1] / "docs/examples/ab/development.json"


def compare(rows):
    by_pair = {}
    for row in rows:
        mode = row["series"]
        task = row["task"]
        arm = row["arm"]
        if mode not in ("plan", "failures") or task not in ("logs", "index", "json", "search"):
            raise ValueError("Invalid series or task")
        if arm not in ("A", "B") or row["order"] not in ("AB", "BA") or row["trial"] not in (1, 2):
            raise ValueError("Invalid pairing")
        pair = by_pair.setdefault((mode, task, row["trial"]), {})
        if arm in pair:
            raise ValueError("Duplicate arm")
        pair[arm] = row
        for key in ("snapshot", "prompt"):
            if not re.fullmatch("[0-9a-f]{64}", row[key]):
                raise ValueError("Missing environment or task fingerprint")
        for key in ("input", "cached", "output", "calls", "ms", "tests", "hidden", "check_calls"):
            if type(row[key]) is not int or row[key] < 0:
                raise ValueError("Expected non-negative counters")
        if not row["input"] or row["cached"] > row["input"] or row["check_calls"] > row["calls"]:
            raise ValueError("Inconsistent counters")
        if type(row["pass"]) is not bool:
            raise ValueError("Missing quality check")
    results = {}
    for (mode, task, _), pair in by_pair.items():
        if set(pair) != {"A", "B"} or any(pair["A"][key] != pair["B"][key]
                                           for key in ("snapshot", "prompt", "order", "model", "effort", "cli")):
            raise ValueError("Mismatched or missing arm")
        for name in (task, "all"):
            results.setdefault((mode, name), []).append(pair)
    return {f"{series}/{name}": summarize(pairs) for (series, name), pairs in results.items()}


def summarize(pairs):
    def total(row):
        return row["input"] + row["output"]

    def arm_stats(arm):
        rows = [pair[arm] for pair in pairs]
        return dict(total=sum(map(total, rows)), uncached=sum(r["input"] - r["cached"] for r in rows),
                    output=sum(r["output"] for r in rows), calls=sum(r["calls"] for r in rows),
                    used_check=sum(r["check_calls"] > 0 for r in rows), passed=sum(r["pass"] for r in rows),
                    hidden=sum(r["hidden"] for r in rows), median_ms=median(r["ms"] for r in rows))
    a, b = arm_stats("A"), arm_stats("B")
    return dict(pairs=len(pairs), A=a, B=b, change_pct=round(100 * (b["total"] / a["total"] - 1), 2),
                fewer=sum(total(p["B"]) < total(p["A"]) for p in pairs),
                both_passed=sum(p["A"]["pass"] and p["B"]["pass"] for p in pairs))


if __name__ == "__main__":
    print(json.dumps(compare(json.loads(DATA.read_bytes())), indent=2))
