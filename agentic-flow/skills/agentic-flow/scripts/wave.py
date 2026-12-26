#!/usr/bin/env python3
"""Say which `ready` tasks of an agentic-flow queue can start together now.

Usage: wave.py <project-dir> [--slots studio=2,phone=1] [--max N] [--docs-dir <flow root>]
       wave.py --selftest

Areas are comma-separated in the queue. "area (read)" is a reader: readers do not
collide with each other. An area named in --slots may be held by that many tasks.
Queue order is priority. Read only: it changes no file.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_docs import Report, find_flow_root, parse_queue  # noqa: E402


def areas_of(cell: str) -> dict[str, bool]:
    """area -> True when the task writes it."""
    out: dict[str, bool] = {}
    for part in cell.split(","):
        part = part.strip().lower()
        if part in ("", "-"):
            continue
        m = re.fullmatch(r"(.*?)\s*\((?:read|leitura)\)", part)
        name = m.group(1) if m else part
        out[name] = out.get(name, False) or not m
    return out


def ids(cell: str) -> list[str]:
    return re.findall(r"\d{3,}", cell)


def state(cell: str) -> str:
    """The state without a note after it: "verify (joined)" -> "verify"."""
    m = re.match(r"[\s*`]*([a-z][a-z-]*)", cell.lower())
    return m.group(1) if m else ""


def plan(rows: list[dict[str, str]], slots: dict[str, int], limit: int | None):
    rows = [{**r, "status": state(r["status"])} for r in rows]
    status = {r["id"]: r["status"] for r in rows}
    held: dict[str, list[tuple[str, bool]]] = {}

    def hold(row):
        for area, writes in areas_of(row["areas"]).items():
            held.setdefault(area, []).append((row["id"], writes))

    running = [r for r in rows if r["status"] == "in-progress"]
    for r in running:
        hold(r)
    start, wait = [], []
    for r in rows:
        if r["status"] != "ready":
            continue
        why = [f"needs {n} ({status.get(n, 'not in the queue')})" for n in ids(r["needs"]) if status.get(n) != "done"]
        mine = areas_of(r["areas"])
        if not mine:
            why.append("no area declared")
        for area, writes in mine.items():
            others = held.get(area, [])
            if area in slots:
                if len(others) >= slots[area]:
                    why.append(f"{area} full ({', '.join(i for i, _ in others)})")
            else:
                clash = [i for i, w in others if w or writes]
                if clash:
                    why.append(f"{area} held by {', '.join(clash)}")
        if not why and limit is not None and len(running) + len(start) >= limit:
            why.append(f"limit of {limit} reached")
        if why:
            wait.append((r, why))
        else:
            start.append(r)
            hold(r)
    return running, start, wait


def parse_slots(text: str) -> dict[str, int]:
    out = {}
    for part in filter(None, (p.strip() for p in text.split(","))):
        name, sep, n = part.partition("=")
        if not sep or not n.strip().isdigit():
            raise SystemExit(f"--slots: expected name=number, got '{part}'")
        out[name.strip().lower()] = int(n)
    return out


def selftest() -> int:
    def row(i, needs, areas, status):
        return dict(id=i, title="t", needs=needs, areas=areas, status=status, builder="-")

    rows = [
        row("001", "-", "a", "done"), row("002", "-", "a", "in-progress (sonnet)"),
        row("003", "001", "a, b", "ready"), row("004", "001", "b", "ready"),
        row("005", "002", "c", "ready"), row("006", "-", "d (read)", "ready"),
        row("007", "-", "d (read)", "ready"), row("008", "-", "d", "ready"),
        row("009", "-", "studio, e", "ready"), row("010", "-", "studio, f", "ready"),
        row("011", "-", "studio, g", "ready"), row("012", "-", "-", "ready"),
        row("013", "-", "h", "draft"),
    ]
    _, start, wait = plan(rows, {"studio": 2}, None)
    got, held = [r["id"] for r in start], [r["id"] for r, _ in wait]
    _, few, _ = plan(rows, {"studio": 2}, 3)
    checks = {
        "starts": got == ["004", "006", "007", "009", "010"],
        "waits": held == ["003", "005", "008", "011", "012"],
        "limit counts the running ones": [r["id"] for r in few] == ["004", "006"],
    }
    for name, ok in checks.items():
        print("ok  " if ok else "FAIL", name)
    return 0 if all(checks.values()) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?")
    ap.add_argument("--slots", default="")
    ap.add_argument("--max", type=int)
    ap.add_argument("--docs-dir")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.project:
        ap.error("project directory missing")
    project = Path(a.project)
    flow = find_flow_root(project, a.docs_dir)
    queue = project / flow / "flow" / "QUEUE.md"
    if not queue.is_file():
        raise SystemExit(f"no queue at {queue}")
    rep = Report()
    running, start, wait = plan(parse_queue(queue, rep, flow), parse_slots(a.slots), a.max)
    for e in rep.errors:
        print("queue error:", e)
    print(f"running {len(running)} | can start now {len(start)} | waiting {len(wait)}")
    for r in start:
        print(f"  START {r['id']} {r['title'][:70]} [{r['areas']}]")
    for r, why in wait:
        print(f"  wait  {r['id']} {r['title'][:50]}: {'; '.join(why)}")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
