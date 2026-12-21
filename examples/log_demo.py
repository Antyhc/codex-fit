"""Deterministic fixture. No files, account, model or network required."""
from collections import Counter
import json
import sys


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def dataset():
    for i in range(1, 10001):
        code = {1: "E_IO", 5000: "E_IO", 10000: "E_Карта"}.get(i, "OK")
        yield compact({"id": i, "code": code, "ms": i % 47})


def summarize(lines):
    ids, counts = [], Counter()
    for line in lines:
        item = json.loads(line)
        if item["code"] != "OK":
            ids.append(item["id"])
            counts[item["code"]] += 1
    return {"counts": dict(counts), "ids": ids}


def run():
    data = "\n".join(dataset()) + "\n"
    report = summarize(data.splitlines())
    if report != {"counts": {"E_IO": 2, "E_Карта": 1}, "ids": [1, 5000, 10000]}:
        raise ValueError("Unexpected result")
    return {"input_utf8": len(data.encode()), "output_utf8": len(compact(report).encode()),
            "result": report}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(compact(run()))
