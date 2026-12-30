"""Deterministic, disposable projects for the larger Codex Fit comparisons."""


def make(root, task, git):
    """Populate an empty temp directory and return the expected JSON in memory."""
    if task not in ("logs", "search", "precommit") or root.is_symlink() or any(root.iterdir()):
        raise ValueError("Choose a known task and an empty disposable directory.")
    git(root, "init", "-q", "--template=", "-b", "main")
    (root / ".git/info").mkdir(exist_ok=True)
    (root / ".git/info/exclude").write_bytes(b"/.agents/\n")
    if task == "logs":
        return _logs(root)
    (root / "src").mkdir()
    return _search(root, git) if task == "search" else _precommit(root, git)


def _logs(root):
    hits = {
        "E_IO": (1, 2001, 56025, 133333, 478921, 887367, 997231),
        "E_FULL": (55, 67001, 202302, 999998),
        "E_SLOW": (1209, 1000000),
    }
    malformed = (149, 500003, 999999)
    special = {n: b'{"level":"ERROR","code":\n' for n in malformed}
    for code, positions in hits.items():
        for n in positions:
            special[n] = ('{"level":"ERROR","code":"' + code + '"}\n').encode()
    noise = '{"level":"INFO","code":"OK","message":"повтор ERROR"}\n'.encode()
    ordinary = b'{"level":"INFO","code":"OK"}\n'
    with (root / "app.jsonl").open("xb") as out:
        for n in range(1, 1_000_001):
            out.write(special.get(n, noise if n % 103 == 0 else ordinary))
    return {"errors": sum(map(len, hits.values())), "invalid": len(malformed), "omitted": 0,
            "codes": {code: {"count": len(lines), "lines": list(lines[:3])} for code, lines in hits.items()}}


def _search(root, git):
    first = {}
    matches = {3: 4, 250: 17, 404: 29, 599: 8}
    for i in range(600):
        ext = ("cs", "ts", "xml")[i % 3]
        name = f"src/mod{i // 30:02d}/unit{i:03d}.{ext}"
        path = root / name
        path.parent.mkdir(exist_ok=True)
        text = f"unit {i} Retry.limit retry_limit"
        marker = "<!-- {} -->\n" if ext == "xml" else "// {}\n"
        lines = [marker.format(text)] * 30
        if i in matches:
            first[name] = matches[i]
            lines[matches[i] - 1] = marker.format("retry.limit retry.limit")
            lines += [marker.format("retry.limit")] * 49
        path.write_bytes("".join(lines).encode())
    (root / "notes.md").write_bytes(b"retry.limit\n")
    git(root, "add", "src", "notes.md")
    (root / "src/local.ts").write_bytes(b"// retry.limit\n")
    return {"matching_lines": len(matches) * 50, "first": first, "omitted": 0}


def _precommit(root, git):
    def put(name, data):
        (root / "src" / name).write_bytes(data.encode())

    put("Limits.cs", "class Limits {\n    public const int Limit = 5;\n}\n")
    put("client.ts", "export const limit = 5;\n")
    put("app.xml", "<app>\n  <limit>5</limit>\n</app>\n")
    git(root, "add", "src")
    # Use a fixed identity and timestamp without modifying process or user settings.
    tree = git(root, "write-tree").decode().strip()
    identity = "Fixture <fit@example.invalid> 1700000000 +0000"
    obj = f"tree {tree}\nauthor {identity}\ncommitter {identity}\n\nSynthetic baseline\n"
    (root / ".git/fixture-commit").write_bytes(obj.encode())
    commit = git(root, "hash-object", "-t", "commit", "-w", ".git/fixture-commit").decode().strip()
    git(root, "update-ref", "HEAD", commit)
    put("Limits.cs", "class Limits {\n    public const int Limit = 10;  \n}\n")
    put("client.ts", "export const limit = 10;\n")
    put("app.xml", "<app>\n  <limit>10</limit>\n  <mode>safe</mode> \n</app>\n")
    git(root, "add", "src")
    put("client.ts", "export const limit = 20;\n")
    put("draft.xml", "<draft/>\n")
    return {"staged": ["src/Limits.cs", "src/app.xml", "src/client.ts"], "unstaged": ["src/client.ts"],
            "untracked": ["src/draft.xml"], "trailing": ["src/Limits.cs:2", "src/app.xml:3"], "omitted": 0}
