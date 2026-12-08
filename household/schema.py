"""The household input file: settings, accounts, holdings and purchases.

One JSON file describes every account.  ``load()`` reads it, fills in the
defaults and checks it.  Mistakes that would make the numbers wrong (purchases
that don't add up to the share count, dates in the future, an unknown account
type) stop the run with every problem listed at once; anything the check can
work around becomes a warning in the report.

Keys that start with "_" are comments and are ignored.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

ACCOUNT_TYPES = ("taxable", "traditional", "roth", "hsa")
TYPE_ALIASES = {
    "brokerage": "taxable", "individual": "taxable", "joint": "taxable", "trust": "taxable",
    "ira": "traditional", "rollover": "traditional", "rollover_ira": "traditional",
    "traditional_ira": "traditional", "401k": "traditional", "401(k)": "traditional",
    "403b": "traditional", "403(b)": "traditional", "457": "traditional", "sep": "traditional",
    "sep_ira": "traditional", "simple_ira": "traditional",
    "roth_ira": "roth", "roth_401k": "roth", "roth 401(k)": "roth", "roth_401(k)": "roth",
}
TAX_FREE_TYPES = ("traditional", "roth", "hsa")       # no tax on trades or income inside
# Employer plans offer a fixed list of funds; an IRA can buy almost any fund.
EMPLOYER_TYPES = {"401k", "401(k)", "403b", "403(b)", "457", "tsp", "roth_401k",
                  "roth 401(k)", "roth_401(k)"}
_EMPLOYER_NAME = re.compile(r"\b(401|403)\s*\(?[kb]\)?|\b457\b|\btsp\b|thrift savings", re.I)
# A type or a name that says IRA or rollover ("Rollover from old 401k") is an IRA,
# even when the name mentions an employer plan.
IRA_TYPES = {"ira", "rollover", "rollover_ira", "traditional_ira", "roth_ira", "sep",
             "sep_ira", "simple_ira"}
_IRA_NAME = re.compile(r"\bira\b|\brollover\b", re.I)
CASH_SYMBOLS = frozenset({"CASH", "$CASH", "USD"})
# Share counts may differ from the purchase total by rounding in a broker export.
SHARE_TOLERANCE = 0.001
# settings.near_term_limit written "none": the accounts have no loss limit of their own
NO_LIMIT = 1.0

DEFAULT_EXPECTED_RETURNS = {"stocks": 0.07, "bonds": 0.045, "cash": 0.04,
                            "real_estate": 0.06, "commodities": 0.04, "other": 0.05}


class InputError(ValueError):
    """The input file can't be used as it is; ``problems`` lists every reason."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("; ".join(problems))


@dataclass
class Settings:
    limit: float = 0.10                 # loss limit for one calendar year; `plan` needs it set
    federal_income: float = 0.24        # interest, short-term gains, non-qualified dividends
    federal_gains: float = 0.15         # long-term gains, qualified dividends
    state: float = 0.05                 # all income except US Treasury interest
    surtax: bool = False                # 3.8% net investment income tax
    withdrawal_tax: float | None = None  # traditional accounts; None -> income + state
    inflation: float = 0.025
    horizon_years: int = 5              # what-if's simulation horizon
    expected_returns: dict[str, float] = field(
        default_factory=lambda: dict(DEFAULT_EXPECTED_RETURNS))
    company_warning: float = 0.10       # warn when one company is over this share of your money
    company_cap: float | None = None    # planner: no company above this share of your money
    unrealised_gains_tax: bool = False  # deduct tax on taxable gains from "your money"
    international_qualified: float = 0.70  # share of foreign dividends that are qualified
    international_share: float | None = None  # planner: part of your stocks kept in
                                              # international stocks (+-5 points); None: today's
    near_term_accounts: list[str] | None = None  # planner: accounts whose money you may need
                                                 # soon; None: every taxable account; []: none
    near_term_limit: float | None = None    # planner: the most those accounts may lose together
                                            # in a calendar year; None: the same as limit;
                                            # NO_LIMIT ("none" in the file): no limit of their own

    def __post_init__(self):
        if self.withdrawal_tax is None:
            self.withdrawal_tax = self.federal_income + self.state


@dataclass
class Lot:
    date: _dt.date
    shares: float
    cost: float                         # total dollars paid for these shares


@dataclass
class Holding:
    symbol: str
    shares: float | None = None
    value: float | None = None          # instead of shares, e.g. cash or a fund with no ticker
    price: float | None = None          # overrides today's Yahoo price
    lots: list[Lot] = field(default_factory=list)
    proxy: str | None = None            # a public fund that stands in for this one
    yield_: float | None = None         # overrides Yahoo's yield
    cap_gain_payout: float | None = None
    state_tax_free: bool | None = None  # overrides the Treasury detection


@dataclass
class Account:
    name: str
    type: str
    holdings: list[Holding] = field(default_factory=list)
    menu: list[str] = field(default_factory=list)
    contributions: list[dict[str, Any]] = field(default_factory=list)
    reinvest_dividends: list[str] = field(default_factory=list)
    recent_buys: list[dict[str, Any]] = field(default_factory=list)
    employer_plan: bool = False         # a 401(k), 403(b), 457 or TSP: buys only from a menu

    @property
    def taxable(self) -> bool:
        return self.type == "taxable"


@dataclass
class Household:
    settings: Settings
    accounts: list[Account]
    keep: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)   # found while reading the file
    source: str | None = None
    limit_given: bool = False           # the file (or --limit) set the loss limit


# --------------------------------------------------------------------------
# reading
# --------------------------------------------------------------------------
_SETTING_KEYS = {f for f in Settings.__dataclass_fields__}
_HOLDING_KEYS = {"symbol", "shares", "value", "price", "lots", "proxy", "yield",
                 "cap_gain_payout", "state_tax_free"}
_ACCOUNT_KEYS = {"name", "type", "holdings", "menu", "contributions",
                 "reinvest_dividends", "recent_buys"}


def _clean(d: dict) -> dict:
    return {k: v for k, v in d.items() if not str(k).startswith("_")}


def _number(v, what: str, problems: list[str], *, minimum: float | None = 0.0):
    if v is None:
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        problems.append(f"{what}: '{v}' is not a number")
        return None
    if minimum is not None and x < minimum:
        problems.append(f"{what}: {x:g} is below {minimum:g}")
        return None
    return x


def _date(v, what: str, problems: list[str], today: _dt.date):
    try:
        d = _dt.date.fromisoformat(str(v))
    except ValueError:
        problems.append(f"{what}: date '{v}' is not YYYY-MM-DD")
        return None
    if d > today:
        problems.append(f"{what}: date {d} is in the future")
        return None
    return d


def account_type(raw: str) -> str | None:
    t = str(raw or "").strip().lower()
    t = TYPE_ALIASES.get(t, TYPE_ALIASES.get(t.replace(" ", "_"), t))
    return t if t in ACCOUNT_TYPES else None


def employer_plan(raw_type: str, name: str) -> bool:
    """A 401(k), 403(b), 457 or TSP: from its type, or from its name when the type
    doesn't say (traditional, roth).  An IRA type, or a name that also says IRA or
    rollover, is an IRA, which can buy almost any fund."""
    t = str(raw_type or "").strip().lower()
    if t in EMPLOYER_TYPES or t.replace(" ", "_") in EMPLOYER_TYPES:
        return True
    if t in IRA_TYPES or t.replace(" ", "_") in IRA_TYPES:
        return False
    name = name or ""
    return bool(_EMPLOYER_NAME.search(name)) and not _IRA_NAME.search(name)


def parse(data: dict, *, today: _dt.date | None = None, source: str | None = None) -> Household:
    """Build a Household from the parsed JSON; raise InputError listing every problem."""
    today = today or _dt.date.today()
    problems: list[str] = []
    warnings: list[str] = []
    data = _clean(data or {})

    raw_s = _clean(data.get("settings") or {})
    for k in sorted(set(raw_s) - _SETTING_KEYS):
        warnings.append(f"settings: unknown key '{k}' ignored")
    s_kwargs: dict[str, Any] = {}
    for k in _SETTING_KEYS & set(raw_s):
        v = raw_s[k]
        if v is None:
            # null: the default, except that the company cap can be switched off
            # (international_share's default is null: keep today's share)
            if k in ("international_share", "company_cap"):
                s_kwargs[k] = None
            continue
        if k in ("surtax", "unrealised_gains_tax"):
            s_kwargs[k] = bool(v)
        elif k == "near_term_accounts":
            if isinstance(v, list):
                s_kwargs[k] = [str(x).strip() for x in v]
            else:
                problems.append("settings.near_term_accounts: give a list of account names, "
                                "such as [\"Brokerage\"], or [] for none")
        elif k == "near_term_limit" and str(v).strip().lower() == "none":
            s_kwargs[k] = NO_LIMIT
        elif k == "expected_returns":
            er = dict(DEFAULT_EXPECTED_RETURNS)
            for kk, vv in _clean(v or {}).items():
                x = _number(vv, f"settings.expected_returns.{kk}", problems, minimum=-1)
                if x is not None:
                    er[kk] = x
            s_kwargs[k] = er
        elif k == "horizon_years":
            x = _number(v, f"settings.{k}", problems, minimum=1)
            if x is not None:
                s_kwargs[k] = int(x)
        else:
            x = _number(v, f"settings.{k}", problems)
            if x is not None:
                # 1 is a whole share for international_share, but for a limit it
                # looks like 1%, and near_term_limit 1 would mean no limit at all
                top = 1.0 if k == "international_share" else 1.0 - 1e-12
                if x > top:
                    problems.append(f"settings.{k}: {x:g} looks like a percent; "
                                    f"write 15% as 0.15"
                                    + (', or "none" for no limit of their own'
                                       if k == "near_term_limit" else ""))
                s_kwargs[k] = x
    settings = Settings(**s_kwargs)

    accounts: list[Account] = []
    names: set[str] = set()
    raw_accounts = data.get("accounts") or []
    if not raw_accounts:
        problems.append("no accounts in the file")
    for i, ra in enumerate(raw_accounts):
        ra = _clean(ra or {})
        name = str(ra.get("name") or "").strip() or f"Account {i + 1}"
        where = f"account '{name}'"
        for k in sorted(set(ra) - _ACCOUNT_KEYS):
            warnings.append(f"{where}: unknown key '{k}' ignored")
        if name in names:
            problems.append(f"{where}: two accounts have this name")
        names.add(name)
        atype = account_type(ra.get("type"))
        if atype is None:
            problems.append(f"{where}: type '{ra.get('type')}' is not one of "
                            f"{', '.join(ACCOUNT_TYPES)}")
            atype = "taxable"
        acct = Account(
            name=name, type=atype, employer_plan=employer_plan(ra.get("type"), name),
            menu=[str(x).strip().upper() for x in ra.get("menu") or []],
            reinvest_dividends=[str(x).strip().upper() for x in ra.get("reinvest_dividends") or []],
        )
        seen: set[str] = set()
        for rh in ra.get("holdings") or []:
            h = _holding(_clean(rh or {}), where, acct, problems, warnings, today)
            if h is None:
                continue
            if h.symbol in seen:
                problems.append(f"{where}: {h.symbol} is listed twice; "
                                f"put all its purchases under one holding")
            seen.add(h.symbol)
            acct.holdings.append(h)
        for rc in ra.get("contributions") or []:
            rc = _clean(rc or {})
            sym = str(rc.get("symbol") or "").strip().upper()
            amt = _number(rc.get("amount"), f"{where} contribution", problems)
            if not sym or amt is None:
                problems.append(f"{where}: each contribution needs a symbol and an amount")
                continue
            every = str(rc.get("every") or "month").lower()
            if every not in ("month", "year", "paycheck", "week", "quarter"):
                warnings.append(f"{where}: contribution frequency '{every}' read as monthly")
                every = "month"
            acct.contributions.append({"symbol": sym, "amount": amt, "every": every})
            if acct.menu and sym not in acct.menu:
                warnings.append(f"{where}: contribution goes to {sym}, which is not on the menu")
        for rb in ra.get("recent_buys") or []:
            rb = _clean(rb or {})
            sym = str(rb.get("symbol") or "").strip().upper()
            d = _date(rb.get("date"), f"{where} recent buy of {sym}", problems, today)
            sh = _number(rb.get("shares"), f"{where} recent buy of {sym}", problems)
            if sym and d is not None:
                acct.recent_buys.append({"symbol": sym, "date": d, "shares": sh})
        accounts.append(acct)

    for n in settings.near_term_accounts or []:
        if n not in names:
            problems.append(f"settings.near_term_accounts: no account named '{n}'")

    keep: list[dict[str, Any]] = []
    for rk in data.get("keep") or []:
        rk = _clean(rk or {})
        acct_name, sym = str(rk.get("account") or ""), str(rk.get("symbol") or "").upper()
        amt = _number(rk.get("at_least", 0), f"keep {acct_name}/{sym}", problems)
        acct = next((a for a in accounts if a.name == acct_name), None)
        if acct is None:
            problems.append(f"keep: no account named '{acct_name}'")
            continue
        if not any(h.symbol == sym for h in acct.holdings):
            warnings.append(f"keep: {sym} is not held in '{acct_name}'")
        keep.append({"account": acct_name, "symbol": sym, "at_least": amt or 0.0})

    if problems:
        raise InputError(problems)
    return Household(settings=settings, accounts=accounts, keep=keep,
                     warnings=warnings, source=source, limit_given="limit" in s_kwargs)


def _holding(rh: dict, where: str, acct: Account, problems: list[str],
             warnings: list[str], today: _dt.date) -> Holding | None:
    sym = str(rh.get("symbol") or "").strip().upper()
    if not sym:
        problems.append(f"{where}: a holding has no symbol")
        return None
    what = f"{where} {sym}"
    for k in sorted(set(rh) - _HOLDING_KEYS):
        warnings.append(f"{what}: unknown key '{k}' ignored")
    h = Holding(
        symbol=sym,
        shares=_number(rh.get("shares"), f"{what} shares", problems),
        value=_number(rh.get("value"), f"{what} value", problems),
        price=_number(rh.get("price"), f"{what} price", problems),
        proxy=(str(rh["proxy"]).strip().upper() if rh.get("proxy") else None),
        yield_=_number(rh.get("yield"), f"{what} yield", problems),
        cap_gain_payout=_number(rh.get("cap_gain_payout"), f"{what} cap_gain_payout", problems),
        state_tax_free=(bool(rh["state_tax_free"]) if "state_tax_free" in rh else None),
    )
    for x, k in ((h.yield_, "yield"), (h.cap_gain_payout, "cap_gain_payout")):
        if x is not None and x >= 1:
            problems.append(f"{what} {k}: {x:g} looks like a percent; write 4.1% as 0.041")
    for i, rl in enumerate(rh.get("lots") or []):
        rl = _clean(rl or {})
        lw = f"{what} purchase {i + 1}"
        if any(rl.get(k) is None for k in ("date", "shares", "cost")):
            problems.append(f"{lw}: needs date, shares and cost")
            continue
        d = _date(rl["date"], lw, problems, today)
        sh = _number(rl["shares"], f"{lw} shares", problems)
        cost = _number(rl["cost"], f"{lw} cost", problems)
        if sh is not None and sh <= 0:
            problems.append(f"{lw}: shares must be above 0")
            continue
        if d is not None and sh is not None and cost is not None:
            h.lots.append(Lot(date=d, shares=sh, cost=cost))
    if h.lots:
        total = sum(l.shares for l in h.lots)
        if h.shares is None:
            h.shares = total
        elif abs(total - h.shares) > SHARE_TOLERANCE * max(1.0, h.shares):
            problems.append(f"{what}: purchases add up to {total:,.4f} shares, "
                            f"the holding says {h.shares:,.4f}")
        if not acct.taxable:
            warnings.append(f"{what}: purchases are only used in taxable accounts; ignored here")
            h.lots = []
    if h.shares is None and h.value is None and sym not in CASH_SYMBOLS:
        problems.append(f"{what}: give shares, purchases, or a value")
    if sym in CASH_SYMBOLS and h.value is None:
        if h.shares is not None:
            h.value = h.shares
        else:
            problems.append(f"{what}: give the cash amount as value")
    return h


def load(path: str, *, today: _dt.date | None = None) -> Household:
    with open(path) as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as exc:
            raise InputError([f"{os.path.basename(path)} is not valid JSON: {exc}"]) from exc
    return parse(data, today=today, source=path)


# --------------------------------------------------------------------------
# template
# --------------------------------------------------------------------------
TEMPLATE: dict[str, Any] = {
    "_comment": [
        "Household file for `uv run python -m household check`. Keys starting with _ are comments.",
        "Rates are fractions: 15% is 0.15. Delete any setting to use its default.",
        "Account types: taxable, traditional (IRA, 401(k), 403(b)), roth, hsa.",
        "Taxable accounts: list each purchase (lot) with date, shares and total cost.",
        "Mutual funds on average cost: enter one purchase at the average cost.",
        "Import purchases from a broker CSV: uv run python -m household import lots.csv --account Brokerage",
        "A fund with no public ticker: give its value (or shares and price) and a similar public fund as proxy.",
        "Uninvested cash: symbol CASH with a value.",
        "settings.limit: the most your money may lose in one calendar year, such as 2008 or "
        "2022 (0.10 is 10%). You choose it: `plan` shows what each limit means and asks for "
        "yours (Enter keeps this one), and `check` uses 10% until you set it.",
        "settings.international_share: the part of your stocks the planner keeps in "
        "international stocks, give or take 5 points; null keeps today's share.",
        "settings.near_term_limit: the most the accounts whose money you may need soon may "
        "lose together in a calendar year (null: the same as limit; \"none\": no limit of "
        "their own). `plan` shows what each choice means and asks. Those accounts are "
        "settings.near_term_accounts (null: every taxable account; []: none).",
        "A 401(k), 403(b) or 457 with no menu only buys funds it already holds: list its "
        "funds under menu.",
    ],
    "settings": {
        "limit": None,
        "federal_income": 0.24, "federal_gains": 0.15, "state": 0.05, "surtax": False,
        "withdrawal_tax": 0.29, "inflation": 0.025,
        "expected_returns": dict(DEFAULT_EXPECTED_RETURNS),
        "company_warning": 0.10, "international_share": None,
        "near_term_accounts": None, "near_term_limit": None,
    },
    "accounts": [
        {"name": "Brokerage", "type": "taxable",
         "holdings": [
             {"symbol": "VTI", "lots": [{"date": "2019-03-01", "shares": 100, "cost": 14800}]},
             {"symbol": "VUSXX", "shares": 20000},
             {"symbol": "CASH", "value": 1500}],
         "reinvest_dividends": ["VTI"],
         "recent_buys": []},
        {"name": "401(k)", "type": "traditional",
         "holdings": [
             {"symbol": "VFIAX", "shares": 300},
             {"symbol": "STABLE VALUE", "value": 25000, "proxy": "SHV",
              "_comment": "no public ticker: SHV stands in for its history and yield"}],
         "menu": ["VFIAX", "VBTLX", "VTIAX", "STABLE VALUE"],
         "contributions": [{"symbol": "VFIAX", "amount": 1000, "every": "month"}]},
        {"name": "Roth IRA", "type": "roth", "holdings": [{"symbol": "QQQ", "shares": 50}]},
    ],
    "keep": [{"account": "Brokerage", "symbol": "VUSXX", "at_least": 20000}],
}


def write_template(path: str) -> str:
    if os.path.exists(path):
        raise FileExistsError(f"{path} already exists; not overwriting it")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(TEMPLATE, f, indent=2)
        f.write("\n")
    return path
