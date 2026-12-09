"""LeadRadar CLI.

  python -m leadradar demo                 # runs on sample messages, no Telegram needed
  python -m leadradar login                # one-time Telegram login (phone + code)
  python -m leadradar find-groups "בוטוקס"  # search public groups by a word
  python -m leadradar scan                 # scan the groups in config.yaml once
  python -m leadradar scan --every 3       # keep scanning every 3 hours
  python -m leadradar scan --days 14       # re-read the last 14 days (no double work)
  python -m leadradar web                  # search the web/forums now (also runs daily inside scan)
  python -m leadradar discover             # find many area groups and add them to groups.txt
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import time
from pathlib import Path

import yaml

from . import dashboard, prefilter
from .classifier import Classifier
from .store import Store

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "out" / "leads.html"


def load_env() -> None:
    for p in (HERE / ".env", ROOT / ".env"):
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def load_config() -> dict:
    path = HERE / "config.yaml"
    if not path.exists():
        path = HERE / "config.example.yaml"
        print("(משתמשת ב-config.example.yaml. העתיקי ל-config.yaml כדי להתאים)")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


GROUPS_FILE = HERE / "groups.txt"


def all_groups(cfg: dict) -> list[str]:
    """Groups from config.yaml plus leadradar/groups.txt (one per line, # comments)."""
    out, seen = [], set()
    lines = list(cfg.get("groups") or [])
    if GROUPS_FILE.exists():
        lines += [l.split("#")[0].strip() for l in GROUPS_FILE.read_text(encoding="utf-8").splitlines()]
    for g in lines:
        g = (g or "").strip()
        if g and g.lower() not in seen:
            seen.add(g.lower())
            out.append(g)
    return out


def clean_groups() -> tuple[int, int]:
    """Drop lines added by discover whose title/username doesn't contain the searched word."""
    if not GROUPS_FILE.exists():
        return 0, 0
    keep, dropped = [], 0
    for line in GROUPS_FILE.read_text(encoding="utf-8").splitlines():
        name, _, note = line.partition("#")
        if name.strip() and "search:" in note:
            title_part, _, query = note.rpartition("search:")
            hay = f"{name} {title_part}".lower().replace("ё", "е")
            stems = [w[:5] for w in query.lower().replace("ё", "е").split() if len(w) > 2]
            if stems and not any(st in hay for st in stems):
                dropped += 1
                continue
        keep.append(line)
    GROUPS_FILE.write_text("\n".join(keep) + "\n", encoding="utf-8")
    return len([l for l in keep if l.split("#")[0].strip()]), dropped


def process(msg: dict, cfg: dict, clf: Classifier, store: Store, stats: dict, retry: bool = False) -> None:
    if not store.mark_seen(msg["chat"], msg["msg_id"]) and not retry:
        stats["old"] = stats.get("old", 0) + 1  # already checked in an earlier scan
        return
    stats["seen"] += 1
    pre = prefilter.check(msg["text"], cfg, require_intent=msg.get("source") != "web")
    if not pre.passed:
        return
    stats["candidates"] += 1
    try:
        res = clf.classify(msg["text"], msg["group_title"], pre, msg.get("date", ""))
    except Exception as e:  # noqa: BLE001
        print(f"  ! שגיאת AI בהודעה {msg['msg_id']} (תנוסה שוב בסריקה הבאה): {e}")
        store.add_pending(msg)
        return
    if res.get("is_lead"):
        stats["leads"] += 1
    # rejected candidates are kept too, so the dashboard can show why they were skipped
    store.add_lead({**msg, "language": pre.language}, res)


def finish(store: Store, clf: Classifier, stats: dict) -> None:
    out = dashboard.build(store.leads(), OUT, clf.mode, stats)
    print(f"read {stats['seen']} new messages ({stats.get('old', 0)} already checked before) · "
          f"{stats['candidates']} matched keywords · {stats['leads']} new leads")
    print(f"הדשבורד: {out}")


def cmd_demo(cfg: dict) -> None:
    store = Store(ROOT / "data" / "demo.db")
    store.db.executescript("DELETE FROM seen; DELETE FROM leads;")
    clf = Classifier(cfg)
    print(f"מצב: {clf.mode}")
    stats = {"seen": 0, "candidates": 0, "leads": 0}
    for m in json.loads((HERE / "demo_messages.json").read_text(encoding="utf-8")):
        process(m, cfg, clf, store, stats)
    finish(store, clf, stats)


def run_web(cfg: dict, store: Store, clf: Classifier, stats: dict, force: bool = False) -> None:
    """Web search at most once a day (keeps the free search plan within its monthly limit)."""
    from .websearch import iter_web_results

    if not (cfg.get("web") or {}).get("enabled", True):
        return
    last = store.last_id("web:last_run")
    today = int(time.strftime("%Y%m%d"))
    if last == today and not force:
        print("  - web: already searched today")
        return
    for m in iter_web_results(cfg):
        process(m, cfg, clf, store, stats)
    if os.getenv("TAVILY_API_KEY"):
        store.set_last_id("web:last_run", today)


def cmd_web(cfg: dict) -> None:
    store = Store(ROOT / "data" / "leadradar.db")
    clf = Classifier(cfg)
    stats = {"seen": 0, "candidates": 0, "leads": 0}
    run_web(cfg, store, clf, stats, force=True)
    finish(store, clf, stats)


async def _scan(cfg: dict, days: float = 0) -> None:
    from .scanner import iter_new_messages

    store = Store(ROOT / "data" / "leadradar.db")
    clf = Classifier(cfg)
    sc = cfg.get("scan", {})
    stats = {"seen": 0, "candidates": 0, "leads": 0}
    groups = all_groups(cfg)
    hours = days * 24 if days else sc.get("hours_back", 168)
    print(f"Scanning {len(groups)} groups, mode: {clf.mode}" + (f", last {days:g} days" if days else ""))
    for m in store.pop_pending():
        process(m, cfg, clf, store, stats, retry=True)
    async for m in iter_new_messages(groups, store, hours, sc.get("max_messages_per_group", 500),
                                     ignore_cursor=bool(days)):
        process(m, cfg, clf, store, stats)
    run_web(cfg, store, clf, stats)
    finish(store, clf, stats)


def main() -> None:
    ap = argparse.ArgumentParser(prog="leadradar")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo")
    sub.add_parser("login")
    fg = sub.add_parser("find-groups")
    fg.add_argument("query")
    sc = sub.add_parser("scan")
    sc.add_argument("--every", type=float, default=0, help="hours between scans (0 = once)")
    sc.add_argument("--days", type=float, default=0, help="re-read the last N days of every group")
    sub.add_parser("discover")
    sub.add_parser("clean-groups")
    sub.add_parser("web")
    args = ap.parse_args()

    load_env()
    cfg = load_config()
    if args.cmd == "demo":
        cmd_demo(cfg)
    elif args.cmd == "login":
        from .scanner import login
        asyncio.run(login())
    elif args.cmd == "find-groups":
        from .scanner import find_groups
        asyncio.run(find_groups(args.query))
    elif args.cmd == "web":
        cmd_web(cfg)
    elif args.cmd == "clean-groups":
        kept, dropped = clean_groups()
        print(f"removed {dropped} unrelated groups, {kept} left in {GROUPS_FILE}")
    elif args.cmd == "discover":
        from .scanner import discover
        n = asyncio.run(discover(str(GROUPS_FILE)))
        print(f"{n} new groups added to {GROUPS_FILE}. Total groups now: {len(all_groups(cfg))}")
    elif args.cmd == "scan":
        while True:
            asyncio.run(_scan(cfg, args.days))
            args.days = 0
            if not args.every:
                break
            print(f"הסריקה הבאה בעוד {args.every} שעות. Ctrl+C לעצירה.")
            time.sleep(args.every * 3600)


if __name__ == "__main__":
    main()
