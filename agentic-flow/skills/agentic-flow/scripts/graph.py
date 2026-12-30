#!/usr/bin/env python3
"""Optional code graph for a project (references/code-graph.md).

  graph.py check   <dir>              is an index worth it here? changes nothing
  graph.py init    <dir>              build the index in .codegraph/, out of git
  graph.py measure <dir> [--cases N]  compare callers found by the index and by text

Needs `codegraph` on the PATH for init and measure. Exit: 0 ok, 1 not worth it
or under the limit, 2 cannot run.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CODE = {".c", ".cc", ".cpp", ".cs", ".dart", ".go", ".h", ".hpp", ".java", ".js", ".jsx", ".kt", ".lua", ".luau",
        ".mjs", ".php", ".py", ".rb", ".rs", ".scala", ".svelte", ".swift", ".ts", ".tsx", ".vue"}
SKIP = {"node_modules", "vendor", "dist", "build", "target", "__pycache__", "venv"}
# The text side counts comments and namesakes too, so the real share is higher than the one printed.
WORTH, LIMIT = 300, 60.0
DEFINE = re.compile(r"\b(?:function|func|fn|def|fun)\s+(?:\([^)]*\)\s*)?(?:\w+[.:])*([A-Za-z_]\w{5,})\s*[(<]")


def sources(root: Path) -> list[Path]:
    """Source files known to git, or found on disk when there is no git."""
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True)
    if out.returncode == 0 and out.stdout:
        found = [root / n for n in out.stdout.decode("utf-8", "replace").split("\0") if n]
    else:
        found = [p for p in root.rglob("*") if p.is_file()]
    return [p for p in found if p.suffix.lower() in CODE and p.is_file()
            and not any(part in SKIP or part.startswith(".") for part in p.relative_to(root).parts[:-1])]


def tool() -> str | None:
    return shutil.which("codegraph")


def check(root: Path) -> int:
    count = len(sources(root))
    print(f"source files: {count}")
    print(f"codegraph: {'found' if tool() else 'not installed (ask the Owner)'}")
    print(f"index: {'yes' if (root / '.codegraph').is_dir() else 'no'}")
    print("worth it: yes" if count >= WORTH else f"worth it: no, plain search is enough under about {WORTH} files")
    return 0 if count >= WORTH else 1


def init(root: Path) -> int:
    if (root / ".codegraph").is_dir():
        command = [tool(), "sync", str(root)]
    else:
        command = [tool(), "init", "--local-only", "-y", str(root)]
    done = subprocess.run(command, stdin=subprocess.DEVNULL)
    if done.returncode == 0:
        size = sum(p.stat().st_size for p in (root / ".codegraph").rglob("*") if p.is_file())
        print(f"index: {size / 1e6:.0f} MB. Now run: graph.py measure {root}")
    return 2 if done.returncode else 0


def callers(root: Path, name: str) -> set[str] | None:
    out = subprocess.run([tool(), "callers", name, "--json", "-l", "200"], cwd=root, capture_output=True,
                         text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    try:
        data = json.loads(out.stdout)
    except ValueError:
        return None if out.returncode else set()
    files: set[str] = set()

    def walk(node: object, inside: bool) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if inside and key in ("file", "filePath", "path") and isinstance(value, str):
                    files.add(value.replace("\\", "/"))
                else:
                    walk(value, inside or key == "callers")
        elif isinstance(node, list):
            for value in node:
                walk(value, inside)

    walk(data, False)
    return files


def measure(root: Path, cases: int) -> int:
    if not (root / ".codegraph").is_dir():
        print("error: no index here; run init first", file=sys.stderr)
        return 2
    text = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8", errors="replace") for p in sources(root)}
    home: dict[str, set[str]] = {}
    times: dict[str, int] = {}
    for path, body in text.items():
        for name in DEFINE.findall(body):
            home.setdefault(name, set()).add(path)
            times[name] = times.get(name, 0) + 1
    single = {n for n, count in times.items() if count == 1}
    used: dict[str, set[str]] = {}
    for path, body in text.items():
        for name in set(re.findall(r"\b([A-Za-z_]\w{5,})\s*\(", body)) & single:
            if path not in home[name]:
                used.setdefault(name, set()).add(path)
    names = sorted(used)
    random.Random(7).shuffle(names)
    names = names[:cases]
    if not names:
        print("error: no function with one definition and a call in another file", file=sys.stderr)
        return 2
    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda n: callers(root, n), names))
    pairs = [(n, used[n], a) for n, a in zip(names, answers) if a is not None]
    if not pairs:
        print("error: codegraph did not answer; see `codegraph status`", file=sys.stderr)
        return 2
    total = sum(len(real) for _, real, _ in pairs)
    hit = sum(len(real & got) for _, real, got in pairs)
    share = 100 * hit / total
    print(f"functions: {len(pairs)}   calling files by text: {total}   found by the index: {hit} = {share:.0f} %")
    for name, real, got in [p for p in pairs if p[1] - p[2]][:5]:
        print(f"  missed {name}: {sorted(real - got)[0]}")
    print("The text side also counts comments and namesakes: read some of the missed ones.")
    print("use it for callers: " + ("yes, and still confirm by text before deleting or renaming" if share >= LIMIT
                                    else f"no, under {LIMIT:.0f} %"))
    return 0 if share >= LIMIT else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("check", "init", "measure"))
    parser.add_argument("dir")
    parser.add_argument("--cases", type=int, default=120)
    args = parser.parse_args()
    root = Path(args.dir).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    if args.action == "check":
        return check(root)
    if not tool():
        print("error: codegraph is not on the PATH; installing it is the Owner's decision", file=sys.stderr)
        return 2
    return init(root) if args.action == "init" else measure(root, args.cases)


if __name__ == "__main__":
    sys.exit(main())
