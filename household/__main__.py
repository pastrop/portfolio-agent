"""Command line for the household tool.

    python -m household template [PATH]
    python -m household import lots.csv --account Brokerage [--into PATH]
    python -m household check PATH [--out DIR] [--limit 0.15] [--no-whatif] [--refresh]
    python -m household plan PATH [--out DIR] [--limit 0.15] [--tax-budget 5000]
                                  [--no-whatif] [--refresh]

Your own household file and every report go to git-ignored places: by default
``household/private/``, and ``household_check.{md,json}`` or
``household_plan.{md,json}`` next to the input file.
"""
from __future__ import annotations

import argparse
import os
import sys

from . import importer, schema

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "private",
                            "household.json")


def _check(args) -> int:
    from .check import run_check
    from .market import YahooMarket
    from .render import pct, write

    try:
        hh = schema.load(args.path)
    except (schema.InputError, OSError) as exc:
        problems = getattr(exc, "problems", [str(exc)])
        print("The household file can't be used yet:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    if args.limit is not None:
        hh.settings.limit = args.limit
        hh.limit_given = True
    n = sum(len(a.holdings) for a in hh.accounts)
    print(f"Checking {len(hh.accounts)} accounts, {n} holdings. Yahoo data is cached in "
          f"household/.cache; what-if's daily-data checks take a few seconds more"
          + ("" if not args.no_whatif else " (skipped)") + " ...")
    try:
        res = run_check(hh, YahooMarket(refresh=args.refresh), with_whatif=not args.no_whatif)
    except schema.InputError as exc:
        for p in exc.problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    out_dir = args.out or os.path.dirname(os.path.abspath(args.path))
    md, js = write(res, out_dir)
    t, st = res["totals"], res["stress"]
    print(f"\nYour money ${t['your_money']:,.0f} of ${t['broker']:,.0f} at the brokers")
    for y in st["years"]:
        mark = "" if not y["judged"] else ("  within" if y["within"] else "  OUTSIDE the limit")
        print(f"  {y['year']}: {pct(y['your_money'], True)} (coverage {pct(y['coverage'], digits=0)})"
              f"{mark}")
    if res["companies"]["rows"]:
        c = res["companies"]["rows"][0]
        print(f"Largest company: {c['company']} {pct(c['share'])} of your money")
    print(f"Yearly tax on dividends and interest: ${res['tax']['total']:,.0f}")
    print(f"Warnings: {len(res['warnings'])}")
    print(f"\nWrote {md}\n      {js}")
    return 0


def _plan(args) -> int:
    from . import plan_report
    from .market import YahooMarket
    from .planner import PlanError, make_plan
    from .render import money, pct, write

    try:
        hh = schema.load(args.path)
    except (schema.InputError, OSError) as exc:
        problems = getattr(exc, "problems", [str(exc)])
        print("The household file can't be used yet:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    if args.limit is not None:
        hh.settings.limit = args.limit
        hh.limit_given = True
    print("Planning trades across all accounts. Yahoo data is cached in household/.cache"
          + ("" if args.no_whatif else "; what-if's daily-data checks take a few seconds more")
          + " ...")
    try:
        res = make_plan(hh, YahooMarket(refresh=args.refresh), tax_budget=args.tax_budget,
                        with_whatif=not args.no_whatif)
    except (schema.InputError, PlanError) as exc:
        for p in getattr(exc, "problems", [str(exc)]):
            print(f"  - {p}", file=sys.stderr)
        return 1
    out_dir = args.out or os.path.dirname(os.path.abspath(args.path))
    md, js = write(res, out_dir, "household_plan", plan_report.markdown(res))
    b, a = res["before"], res["after"]
    print(f"\n{len(plan_report.real_trades(res['trades']))} trades. Tax due now "
          f"{money(res['tax_now'])}; yearly tax "
          f"{money(b['yearly_tax'])} -> {money(a['yearly_tax'])}.")
    for yb, ya in zip(b["years"], a["years"]):
        print(f"  {ya['year']}: {pct(yb['your_money'], True)} -> {pct(ya['your_money'], True)}")
    print(f"Your money in stocks {pct(b['mix']['stocks']['your_share'])} -> "
          f"{pct(a['mix']['stocks']['your_share'])}"
          + ("" if res["reachable"] else "; the limit can't be reached with these rules"))
    print(f"\nWrote {md}\n      {js}")
    return 0


def _template(args) -> int:
    try:
        path = schema.write_template(args.path)
    except FileExistsError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"Wrote {path}. Fill in your accounts, then run:\n"
          f"  uv run python -m household check {path}")
    return 0


def _import(args) -> int:
    try:
        lots, notes = importer.read_lots(args.csv, cost_per_share=args.cost_per_share)
    except (schema.InputError, OSError) as exc:
        print(f"Can't read {args.csv}: {exc}", file=sys.stderr)
        return 1
    if not lots:
        print("No purchases found in the file.", file=sys.stderr)
        for n in notes:
            print(f"  note: {n}", file=sys.stderr)
        return 1
    summary = importer.merge_into(args.into, args.account, lots, account_type=args.type)
    verb = "Created" if summary["created_account"] else "Updated"
    print(f"{verb} account '{args.account}' in {args.into}:")
    for sym, d in summary["symbols"].items():
        k = d["purchases"]
        line = (f"  {sym}: {k} purchase{'' if k == 1 else 's'}, {d['shares']:,.4f} shares, "
                f"cost ${d['cost']:,.2f}")
        before = d.get("shares_before")
        if before is not None and abs(before - d["shares"]) > schema.SHARE_TOLERANCE:
            line += f" (was {before:,.4f} shares"
            line += "; check that the CSV lists every purchase)" if d["shares"] < before else ")"
        print(line)
    for n in notes:
        print(f"  note: {n}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m household",
                                 description="Check all your accounts together.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="measure the household (no trades)")
    c.add_argument("path", nargs="?", default=DEFAULT_PATH)
    c.add_argument("--out", help="folder for the report (default: next to the input file)")
    c.add_argument("--limit", type=float, help="loss limit, e.g. 0.15 for 15%%")
    c.add_argument("--no-whatif", action="store_true", help="skip what-if's daily-data checks")
    c.add_argument("--refresh", action="store_true", help="ignore the Yahoo cache")
    pl = sub.add_parser("plan", help="suggest trades that keep the household within the "
                                     "loss limit at the least tax")
    pl.add_argument("path", nargs="?", default=DEFAULT_PATH)
    pl.add_argument("--out", help="folder for the report (default: next to the input file)")
    pl.add_argument("--limit", type=float, help="loss limit, e.g. 0.15 for 15%%")
    pl.add_argument("--tax-budget", type=float,
                    help="most tax due now, in dollars; the report also shows $0 and no limit")
    pl.add_argument("--no-whatif", action="store_true", help="skip what-if's daily-data checks")
    pl.add_argument("--refresh", action="store_true", help="ignore the Yahoo cache")
    t = sub.add_parser("template", help="write an example household file to fill in")
    t.add_argument("path", nargs="?", default=DEFAULT_PATH)
    i = sub.add_parser("import", help="read purchases from a broker's cost-basis CSV")
    i.add_argument("csv")
    i.add_argument("--account", required=True)
    i.add_argument("--type", default="taxable", choices=schema.ACCOUNT_TYPES)
    i.add_argument("--into", default=DEFAULT_PATH)
    i.add_argument("--cost-per-share", action="store_true",
                   help="the cost column is per share, not the total")
    args = ap.parse_args(argv)
    return {"check": _check, "plan": _plan, "template": _template,
            "import": _import}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
