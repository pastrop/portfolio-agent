"""
Command line:

    python -m engine fetch      # download long-history stand-ins (one Yahoo request)
    python -m engine board      # run the scoreboard -> engine/output/board.{md,json}
    python -m engine menu       # chance of breaking each limit -> engine/output/menu.{md,json}

Needs the fund-universe cache and lists first:
``python -m universe fetch`` and ``python -m universe history``.
No API key; no LLM calls.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from engine import menu, report, scoreboard
from engine.data import CACHE, Data, fetch_standins, spikes

OUT = Path(__file__).resolve().parent / "output"


def cmd_fetch(a: argparse.Namespace) -> None:
    adj = fetch_standins(CACHE, refresh=a.refresh)
    for t in adj.columns:
        s = adj[t].dropna()
        print(f"{t:6s} {s.index[0]:%Y-%m-%d} -> {s.index[-1]:%Y-%m-%d}")


def cmd_board(a: argparse.Namespace) -> None:
    t0 = time.time()
    data = Data.load()
    spec_list = scoreboard.specs(tuple(a.limits))
    log = None if a.no_log else a.out / "trials.jsonl"
    res = scoreboard.run(data, spec_list, log_path=log,
                         progress=(lambda s: print(s, file=sys.stderr)) if a.verbose else None)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "board.json").write_text(json.dumps(res, indent=1, default=str, allow_nan=False))
    counts = scoreboard.trial_counts(a.out / "trials.jsonl")
    nonequity = [t for t in fetch_standins(CACHE).columns
                 if t not in ("VFINX", "VTSMX", "VGTSX", "VEIEX", "VGSIX", "^IRX")]
    md = report.render(res, data, counts, spikes(fetch_standins(CACHE)[nonequity].loc["1985":]))
    (a.out / "board.md").write_text(md)
    print(f"wrote {a.out}/board.md and board.json in {time.time() - t0:.0f}s"
          + ("" if a.no_log else f"; appended to {log}"))


def cmd_menu(a: argparse.Namespace) -> None:
    t0 = time.time()
    data = Data.load()
    res = menu.build(data, limits=tuple(a.limits), as_of=a.as_of, start=a.start)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "menu.json").write_text(json.dumps(scoreboard.jsonable(res), indent=1, default=str,
                                                allow_nan=False))
    (a.out / "menu.md").write_text(menu.render(res))
    print(f"wrote {a.out}/menu.md and menu.json in {time.time() - t0:.0f}s")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m engine", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download long-history stand-ins")
    f.add_argument("--refresh", action="store_true")
    b = sub.add_parser("board", help="run the walk-forward scoreboard")
    b.add_argument("--limits", type=float, nargs="+", default=list(scoreboard.LIMITS))
    b.add_argument("--out", type=Path, default=OUT)
    b.add_argument("--no-log", action="store_true", help="don't append to the trial log")
    b.add_argument("--verbose", action="store_true")
    m = sub.add_parser("menu", help="chance of breaking each limit, per rule and setting")
    m.add_argument("--limits", type=float, nargs="+", default=list(scoreboard.LIMITS))
    m.add_argument("--as-of", default=None, help="month-end to use data up to (default: latest)")
    m.add_argument("--start", default=None, help="first month of history to resample")
    m.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args(argv)
    {"fetch": cmd_fetch, "board": cmd_board, "menu": cmd_menu}[a.cmd](a)


if __name__ == "__main__":
    main()
