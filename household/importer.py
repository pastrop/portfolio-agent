"""Import purchases (lots) from a broker's cost-basis CSV into the household file.

Brokers name their columns differently, so each needed column is found by a
list of common names: symbol, date acquired, shares and total cost (or cost per
share).  Lines before the header row and total lines are skipped.  Dollar
signs, commas and parentheses are stripped.  Dates can be YYYY-MM-DD or
MM/DD/YYYY.

For each symbol in the CSV the holding's purchases are replaced, and its share
count is set to their total.  Other holdings in the account are left alone.
"""
from __future__ import annotations

import csv
import datetime as _dt
import json
import os
import re
from collections import defaultdict
from typing import Any

from . import schema

COLUMNS = {
    "symbol": ("symbol", "ticker", "security", "sym", "security symbol"),
    "date": ("date acquired", "acquired", "date", "open date", "purchase date",
             "trade date", "acquisition date", "date opened"),
    "shares": ("shares", "quantity", "qty", "units", "share quantity", "quantity/shares"),
    "cost": ("cost basis", "total cost", "cost", "cost basis total", "basis",
             "cost basis ($)", "total cost basis", "adjusted cost basis"),
    "cost_per_share": ("cost per share", "unit cost", "purchase price",
                       "price paid", "cost/share", "average cost"),
}
_TOTAL = re.compile(r"(?i)^(total|account total|grand total|subtotal)\b")


def _norm(h: str) -> str:
    return re.sub(r"\s+", " ", str(h or "").strip().lower())


def _find(header: list[str]) -> dict[str, int]:
    """Column index for each field; exact names first, then 'starts with'."""
    normed = [_norm(h) for h in header]
    found: dict[str, int] = {}
    for field, names in COLUMNS.items():
        for n in names:
            if n in normed:
                found[field] = normed.index(n)
                break
        else:
            for i, h in enumerate(normed):
                if any(h.startswith(n) for n in names):
                    found[field] = i
                    break
    if "cost" in found and found["cost"] == found.get("cost_per_share"):
        del found["cost"]                   # "Cost Per Share" is not the total
    return found


def _num(s: str) -> float | None:
    s = str(s or "").strip()
    if not s or s in ("-", "--", "n/a", "N/A"):
        return None
    neg = s.startswith("(") and s.endswith(")")
    s = re.sub(r"[,$()\s]", "", s)
    try:
        x = float(s)
    except ValueError:
        return None
    return -x if neg else x


def _date(s: str) -> _dt.date | None:
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%d-%b-%Y", "%b %d, %Y"):
        try:
            return _dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def read_lots(path: str, *, cost_per_share: bool = False) -> tuple[dict[str, list[dict]], list[str]]:
    """Return ({symbol: [lot dicts]}, notes)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    notes: list[str] = []
    header_at, cols = None, {}
    for i, row in enumerate(rows):
        c = _find(row)
        if "symbol" in c and "shares" in c and "date" in c:
            header_at, cols = i, c
            break
    if header_at is None:
        raise schema.InputError([f"{os.path.basename(path)}: no header row with symbol, "
                                 f"date and shares columns"])
    if "cost" not in cols and "cost_per_share" not in cols:
        raise schema.InputError([f"{os.path.basename(path)}: no cost column"])
    use_per_share = cost_per_share or "cost" not in cols
    lots: dict[str, list[dict]] = defaultdict(list)
    for n, row in enumerate(rows[header_at + 1:], start=header_at + 2):
        if not any(str(x).strip() for x in row):
            continue
        get = lambda k: row[cols[k]] if k in cols and cols[k] < len(row) else ""
        sym = str(get("symbol")).strip().upper()
        if not sym or _TOTAL.match(sym) or _TOTAL.match(str(row[0]).strip()):
            continue
        sym = sym.split()[0]
        d, sh = _date(get("date")), _num(get("shares"))
        cost = _num(get("cost_per_share" if use_per_share else "cost"))
        if d is None or sh is None or cost is None or sh <= 0:
            notes.append(f"line {n}: skipped ({sym}: date '{get('date')}', "
                         f"shares '{get('shares')}')")
            continue
        total = cost * sh if use_per_share else cost
        lots[sym].append({"date": d.isoformat(), "shares": round(sh, 6), "cost": round(total, 2)})
    return dict(lots), notes


def merge_into(household_path: str, account: str, lots: dict[str, list[dict]],
               account_type: str = "taxable") -> dict[str, Any]:
    """Write the lots into the household file (created if missing); return a summary."""
    if os.path.exists(household_path):
        with open(household_path) as f:
            data = json.load(f)
    else:
        data = {"settings": {}, "accounts": []}
    accounts = data.setdefault("accounts", [])
    acct = next((a for a in accounts if a.get("name") == account), None)
    created = acct is None
    if created:
        acct = {"name": account, "type": account_type, "holdings": []}
        accounts.append(acct)
    holdings = acct.setdefault("holdings", [])
    summary = {"account": account, "created_account": created, "symbols": {}}
    for sym, ls in sorted(lots.items()):
        h = next((x for x in holdings if str(x.get("symbol", "")).upper() == sym), None)
        if h is None:
            h = {"symbol": sym}
            holdings.append(h)
        h["lots"] = sorted(ls, key=lambda l: l["date"])
        h["shares"] = round(sum(l["shares"] for l in ls), 6)
        summary["symbols"][sym] = {"purchases": len(ls), "shares": h["shares"],
                                   "cost": round(sum(l["cost"] for l in ls), 2)}
    os.makedirs(os.path.dirname(os.path.abspath(household_path)), exist_ok=True)
    with open(household_path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    return summary
