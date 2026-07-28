#!/usr/bin/env python3
"""Maintenance ledger CLI — JSONL-backed, zero-dependency point tracker.

Storage: maintenance-ledger-YYYY-MM-DD.jsonl at repo root.
One JSON object per line. Lines starting with # are comments.
Points are never deleted — status transitions in place.
"""

import argparse
import json
import os
import fcntl
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from contextlib import contextmanager

VALID_TYPES = {"bug", "tst", "ftm", "dod"}
VALID_STATUSES = {"pending", "in_progress", "resolved", "blocked", "failed"}


def ledger_path() -> Path:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return Path("maintenance-ledger-" + today + ".jsonl")


@contextmanager
def locked_ledger(path: Path):
    """Exclusive-locked read→mutate→write for JSONL ledger.

    Holds fcntl.LOCK_EX across the full cycle so concurrent processes
    never clobber each other's writes.
    """
    if not path.exists():
        path.write_text(f"# maintenance-ledger {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n")

    points: list[dict] = []
    f = open(path, "r+")
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        f.seek(0)
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            points.append(json.loads(line))

        yield points

        # Write back on successful exit
        f.seek(0)
        f.truncate()
        f.write(f"# maintenance-ledger {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n")
        for p in points:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
        f.flush()
    finally:
        f.close()  # releases lock


def read_points(path: Path) -> list[dict]:
    if not path.exists():
        return []
    points = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            points.append(json.loads(line))
    return points



def next_id(points: list[dict]) -> int:
    if not points:
        return 1
    return max(p["id"] for p in points) + 1


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def cmd_init(_args) -> None:
    path = ledger_path()
    if path.exists():
        print(f"Ledger already exists: {path}")
        return
    with locked_ledger(path) as points:
        pass
    print(f"Created: {path}")


def cmd_add(args) -> None:
    path = ledger_path()
    with locked_ledger(path) as points:
        pt = {
            "id": next_id(points),
            "title": args.title,
            "point_type": args.type,
            "status": "pending",
            "summary": args.summary,
            "refs": args.refs or [],
            "evidence": args.evidence or "",
            "expected": args.expected or "",
            "next": args.next or "",
            "reason": "",
            "created_at": now_iso(),
            "updated_at": now_iso(),
        }
        points.append(pt)
        print(pt["id"])


def cmd_batch(args) -> None:
    path = ledger_path()

    if args.file:
        with open(args.file) as f:
            batch = json.load(f)
    else:
        batch = json.load(sys.stdin)

    with locked_ledger(path) as points:
        nid = next_id(points)
        added = 0

        for item in batch:
            # Accept both FINDING-block format and raw point format
            title = item.get("title", item.get("id", ""))
            ptype = item.get("point_type", item.get("finding_type", "bug"))
            summary = item.get("summary", item.get("bug", item.get("what", "")))
            refs = item.get("refs", [])
            if not refs and item.get("file"):
                refs = [item["file"]]

            pt = {
                "id": nid,
                "title": title,
                "point_type": ptype,
                "status": "pending",
                "summary": summary[:120],
                "refs": refs,
                "evidence": item.get("evidence", item.get("impact", "")),
                "expected": item.get("expected", ""),
                "next": item.get("next", item.get("fix_strategy", "")),
                "reason": "",
                "created_at": now_iso(),
                "updated_at": now_iso(),
            }
            points.append(pt)
            nid += 1
            added += 1

        print(f"Added {added} points. Next ID: {nid}")


def cmd_list(args) -> None:
    path = ledger_path()
    if not path.exists():
        print("No ledger found.")
        return

    points = read_points(path)

    if args.status:
        statuses = set(s.strip() for s in args.status.split(","))
        points = [p for p in points if p.get("status") in statuses]
    if args.type:
        types = set(t.strip() for t in args.type.split(","))
        points = [p for p in points if p.get("point_type") in types]

    fmt = args.format or "tsv"
    if fmt == "json":
        print(json.dumps(points, indent=2, ensure_ascii=False))
    elif fmt == "tsv":
        print("ID\tSTATUS\tTYPE\tTITLE\tSUMMARY\tREFS")
        for p in points:
            refs = ";".join(p.get("refs", []))
            print(f"{p['id']}\t{p.get('status','')}\t{p.get('point_type','')}\t"
                  f"{p.get('title','')}\t{p.get('summary','')}\t{refs}")


def cmd_show(args) -> None:
    path = ledger_path()
    points = read_points(path)
    for p in points:
        if p["id"] == args.id:
            print(json.dumps(p, indent=2, ensure_ascii=False))
            return
    sys.exit(f"Point {args.id} not found.")


def cmd_update(args) -> None:
    path = ledger_path()
    with locked_ledger(path) as points:
        for p in points:
            if p["id"] == args.id:
                if args.status:
                    if args.status not in VALID_STATUSES:
                        sys.exit(f"Invalid status: {args.status}. Valid: {', '.join(sorted(VALID_STATUSES))}")
                    p["status"] = args.status
                if args.reason is not None:
                    p["reason"] = args.reason
                if args.title is not None:
                    p["title"] = args.title
                if args.summary is not None:
                    p["summary"] = args.summary
                if args.refs is not None:
                    p["refs"] = args.refs
                p["updated_at"] = now_iso()
                print(f"Updated point {args.id}")
                return
        sys.exit(f"Point {args.id} not found.")


def cmd_dedup(args) -> None:
    path = ledger_path()
    points = read_points(path)

    matches = []
    for p in points:
        # Title substring match
        if args.title and args.title.lower() in p.get("title", "").lower():
            matches.append(p["id"])
            continue
        # Exact ref match
        if args.ref:
            for r in args.ref:
                if r in p.get("refs", []):
                    matches.append(p["id"])
                    break

    if matches:
        print(" ".join(str(m) for m in matches))
    else:
        print("")  # no matches — empty stdout signals "append it"


def cmd_stats(args) -> None:
    path = ledger_path()
    if not path.exists():
        print("No ledger found.")
        return

    points = read_points(path)
    by_status = {}
    by_type = {}
    for p in points:
        s = p.get("status", "?")
        t = p.get("point_type", "?")
        by_status[s] = by_status.get(s, 0) + 1
        by_type[t] = by_type.get(t, 0) + 1

    print("By status:")
    for s in sorted(VALID_STATUSES):
        if s in by_status:
            print(f"  {s}: {by_status[s]}")
    print("By type:")
    for t in sorted(VALID_TYPES):
        if t in by_type:
            print(f"  {t}: {by_type[t]}")
    print(f"Total: {len(points)}")


def cmd_export(args) -> None:
    path = ledger_path()
    if not path.exists():
        print("[]" if args.format == "json" else "")
        return

    points = read_points(path)
    fmt = args.format or "jsonl"
    if fmt == "json":
        print(json.dumps(points, indent=2, ensure_ascii=False))
    elif fmt == "jsonl":
        for p in points:
            print(json.dumps(p, ensure_ascii=False))
    elif fmt == "tsv":
        print("ID\tSTATUS\tTYPE\tTITLE\tSUMMARY\tREFS\tEVIDENCE\tEXPECTED\tNEXT\tREASON")
        for p in points:
            refs = ";".join(p.get("refs", []))
            print(f"{p['id']}\t{p.get('status','')}\t{p.get('point_type','')}\t"
                  f"{p.get('title','')}\t{p.get('summary','')}\t{refs}\t"
                  f"{p.get('evidence','')}\t{p.get('expected','')}\t"
                  f"{p.get('next','')}\t{p.get('reason','')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Maintenance ledger CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="Create today's ledger if missing")

    p = sub.add_parser("add", help="Append a single point")
    p.add_argument("-t", "--type", required=True, choices=sorted(VALID_TYPES))
    p.add_argument("--title", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("-r", "--refs", action="append", default=[], help="file:line (repeatable)")
    p.add_argument("-e", "--evidence")
    p.add_argument("-x", "--expected")
    p.add_argument("-n", "--next")

    p = sub.add_parser("batch", help="Append multiple points from JSON (stdin or --file)")
    p.add_argument("-f", "--file", help="JSON file of finding objects")

    p = sub.add_parser("list", help="List points with optional filters")
    p.add_argument("--status", help="Filter by status (comma-separated)")
    p.add_argument("--type", help="Filter by type (comma-separated)")
    p.add_argument("--format", choices=["tsv", "json"])

    p = sub.add_parser("show", help="Show full detail of one point")
    p.add_argument("id", type=int)

    p = sub.add_parser("update", help="Update point status or fields")
    p.add_argument("id", type=int)
    p.add_argument("--status", choices=sorted(VALID_STATUSES))
    p.add_argument("--reason")
    p.add_argument("--title")
    p.add_argument("--summary")
    p.add_argument("--refs", nargs="*")

    p = sub.add_parser("dedup", help="Check for duplicates; prints matching IDs or empty")
    p.add_argument("--title")
    p.add_argument("--ref", action="append", default=[])

    sub.add_parser("stats", help="Count points by status and type")

    p = sub.add_parser("export", help="Export all points")
    p.add_argument("--format", choices=["json", "jsonl", "tsv"])

    args = parser.parse_args()
    {
        "init": cmd_init,
        "add": cmd_add,
        "batch": cmd_batch,
        "list": cmd_list,
        "show": cmd_show,
        "update": cmd_update,
        "dedup": cmd_dedup,
        "stats": cmd_stats,
        "export": cmd_export,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
