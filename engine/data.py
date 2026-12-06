"""
Long-history monthly returns for the scoreboard.

An *exposure key* names something a method can hold. Each key resolves, at a
decision date, to a *chain* of tickers; the key's return in a month is the
first ticker in the chain that has a return that month.

- A core asset class (``"us_equity"``, ``"gold"``, ...): the ETF near-copy
  chain the fund-universe pipeline chose for that class in its list as of the
  decision date, extended back with a long-history stand-in fund (``STANDINS``).
- ``"cash"``: SGOV, then BIL, then the 13-week T-bill yield.
- An ETF symbol from the pipeline's extended or granular lists: its near-copy
  chain only. No stand-in, so it becomes usable once it has enough history.
- ``"ref:<TICKER>"``: a holding in one of the tool's saved portfolios, with the
  fallback chain the review used (``REFERENCE_CHAINS``).

Stand-ins are investable funds (mostly Vanguard index mutual funds) or, for
gold, the COMEX futures price. How closely each one tracks the ETFs it
extends is measured by ``splice_evidence``.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from universe import sources as usrc
from universe.categories import CORE_ORDER

ENGINE_DIR = Path(__file__).resolve().parent
CACHE = ENGINE_DIR / ".cache"
HISTORY = ENGINE_DIR.parent / "universe" / "output" / "history.json"

CASH = "cash"
CASH_CHAIN = ("SGOV", "BIL", "^IRX")
REF = "ref:"

# Core asset class -> long-history stand-ins, newest first. Each extends the
# class back before its ETFs existed.
STANDINS: dict[str, tuple[str, ...]] = {
    "us_equity": ("VFINX",),                  # Vanguard 500 Index, 1980-
    "intl_equity": ("VGTSX",),                # Vanguard Total Intl Stock Index, 1996-
    "em_equity": ("VEIEX",),                  # Vanguard Emerging Mkts Stock Index, 1994-
    "us_bond_core": ("VBMFX",),               # Vanguard Total Bond Market Index, 1986-
    "us_treasury_intermediate": ("VFITX",),   # Vanguard Intermediate-Term Treasury, 1991-
    "us_treasury_long": ("VUSTX",),           # Vanguard Long-Term Treasury, 1986-
    "us_treasury_short": ("VFISX",),          # Vanguard Short-Term Treasury, 1991-
    "tips": ("VIPSX",),                       # Vanguard Inflation-Protected Securities, 2000-
    "ig_credit": ("VFICX",),                  # Vanguard Intermediate-Term Investment-Grade, 1993-
    "hy_credit": ("VWEHX",),                  # Vanguard High-Yield Corporate, 1980-
    "real_estate": ("VGSIX",),                # Vanguard REIT Index, 1996-
    "commodities": ("PCRIX",),                # PIMCO CommodityRealReturn (active), 2002-
    "gold": ("GC=F",),                        # COMEX gold futures, continuous contract, 2000-
    "managed_futures": ("RYMFX",),            # Rydex/Guggenheim Managed Futures, 2007-
}
assert set(STANDINS) == set(CORE_ORDER)

# The tool's saved portfolios name tickers directly. These are the fallback
# chains the review used (review/evidence/lib.py), with stand-ins appended.
REFERENCE_CHAINS: dict[str, tuple[str, ...]] = {
    "VTI": ("VTI", "VTSMX", "VFINX"), "VOO": ("VOO", "SPY", "VFINX"), "SPY": ("SPY", "VFINX"),
    "VTV": ("VTV", "VFINX"), "USMV": ("USMV", "VIG", "VFINX"), "SCHD": ("SCHD", "VIG", "VFINX"),
    "IJR": ("IJR",), "VNQ": ("VNQ", "VGSIX"),
    "VEA": ("VEA", "EFA", "VGTSX"), "IEFA": ("IEFA", "EFA", "VGTSX"),
    "VWO": ("VWO", "EEM", "VEIEX"), "IEMG": ("IEMG", "EEM", "VEIEX"),
    "GLD": ("GLD", "GC=F"), "IAU": ("IAU", "GLD", "GC=F"),
    "DBMF": ("DBMF", "RYMFX"), "KMLM": ("KMLM", "RYMFX"),
    "DBC": ("DBC", "PCRIX"), "PDBC": ("PDBC", "DBC", "PCRIX"),
    "IEF": ("IEF", "VFITX"), "TLT": ("TLT", "VUSTX"), "IEI": ("IEI", "IEF", "VFITX"),
    "VGIT": ("VGIT", "IEF", "VFITX"), "AGG": ("AGG", "VBMFX"), "BND": ("BND", "AGG", "VBMFX"),
    "VCIT": ("VCIT", "LQD", "VFICX"), "HYG": ("HYG", "VWEHX"),
    "SCHP": ("SCHP", "TIP", "VIPSX"), "VTIP": ("VTIP", "TIP", "VIPSX"),
    "TIPX": ("TIPX", "TIP", "VIPSX"), "SGOV": CASH_CHAIN,
}
EXTRA_TICKERS = ("VTSMX",)          # used only by REFERENCE_CHAINS
OPTION_TOKENS = ("PUT", "CALL", "COLLAR", "SPREAD", "OVERLAY")


def standin_tickers() -> list[str]:
    s = {t for chain in STANDINS.values() for t in chain}
    return sorted(s | set(EXTRA_TICKERS) | {"^IRX"})


def _dedupe(chain) -> tuple[str, ...]:
    return tuple(dict.fromkeys(chain))


# ---------------------------------------------------------------------------
# Download and cache
# ---------------------------------------------------------------------------
def fetch_standins(cache_dir: Path = CACHE, refresh: bool = False) -> pd.DataFrame:
    """Daily adjusted closes for the stand-ins (one Yahoo request), cached."""
    path = cache_dir / "standins.npz"
    if path.exists() and not refresh:
        return usrc.load_frame(path)
    import yfinance as yf
    usrc._quiet_yfinance()
    tickers = standin_tickers()
    raw = usrc._retry(lambda: yf.download(
        tickers, period="max", auto_adjust=False, actions=False, progress=False,
        threads=True, group_by="column", multi_level_index=True, timeout=30),
        what="stand-in prices", base_sleep=20)
    adj = raw["Adj Close"].reindex(columns=tickers)
    missing = [t for t in tickers if adj[t].notna().sum() == 0]
    if missing:
        raise RuntimeError(f"Yahoo returned no prices for stand-ins {missing}")
    cache_dir.mkdir(parents=True, exist_ok=True)
    usrc.save_frame(path, adj)
    (cache_dir / "standins.json").write_text(json.dumps(
        {"fetched_at": dt.datetime.now().isoformat(timespec="seconds"), "tickers": tickers}))
    return adj


def to_monthly(adj: pd.DataFrame) -> pd.DataFrame:
    """Month-end total returns. ``^IRX`` (13-week T-bill discount yield, %) becomes
    the return of holding T-bills for the month bought at the previous month-end."""
    px = adj.drop(columns=["^IRX"], errors="ignore").resample("ME").last().astype("float64")
    out = px / px.shift(1) - 1.0
    if "^IRX" in adj.columns:
        d = adj["^IRX"].resample("ME").last().astype("float64") / 100.0
        bond_equivalent = 365.0 * d / (360.0 - 91.0 * d)
        out["^IRX"] = (bond_equivalent / 12.0).shift(1)
    return out


def last_complete_month(last_day: pd.Timestamp) -> pd.Timestamp:
    nxt = pd.Timestamp(last_day) + pd.offsets.BDay(1)
    return (nxt.to_period("M") - 1).end_time.normalize()


# ---------------------------------------------------------------------------
# The panel
# ---------------------------------------------------------------------------
@dataclass
class Data:
    """Monthly returns of every raw ticker plus the pipeline's point-in-time lists."""
    monthly: pd.DataFrame
    lists: list[dict]
    end: pd.Timestamp
    info: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.lists = sorted(self.lists, key=lambda r: r["as_of"])
        self._dates = [pd.Timestamp(r["as_of"]) for r in self.lists]
        self._series: dict[tuple[str, ...], pd.Series] = {}
        cells = np.ascontiguousarray(self.monthly.to_numpy(dtype="float64"))
        h = hashlib.sha256(cells.tobytes())
        h.update("|".join(map(str, self.monthly.columns)).encode())
        h.update("|".join(str(d.date()) for d in self.monthly.index).encode())
        self.snapshot = h.hexdigest()[:12]

    # -- loading ---------------------------------------------------------
    @classmethod
    def load(cls, universe_cache: Path = usrc.DEFAULT_CACHE, cache_dir: Path = CACHE,
             history: Path = HISTORY) -> "Data":
        etf, _ = usrc.load_prices(universe_cache)
        si = fetch_standins(cache_dir)
        si = si.drop(columns=[c for c in si.columns if c in etf.columns])
        end = last_complete_month(min(etf.index.max(), si.index.max()))
        monthly = pd.concat([to_monthly(etf), to_monthly(si)], axis=1).loc[:end]
        if not Path(history).exists():
            raise FileNotFoundError(f"{history} missing: run `uv run python -m universe history` first")
        lists = json.loads(Path(history).read_text())
        meta = {}
        meta_path = cache_dir / "standins.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text())
        return cls(monthly=monthly, lists=lists, end=end, info={
            "etf_prices_through": str(etf.index.max().date()),
            "standins_through": str(si.index.max().date()),
            "standins_fetched_at": meta.get("fetched_at"),
            "lists": [r["as_of"] for r in lists],
        })

    # -- series ------------------------------------------------------------
    def series(self, chain) -> pd.Series:
        """Monthly returns of a chain: first ticker with a return, month by month."""
        chain = _dedupe(chain)
        if chain not in self._series:
            cols = [c for c in chain if c in self.monthly.columns]
            if cols:
                s = self.monthly[cols].bfill(axis=1).iloc[:, 0].copy()
            else:
                s = pd.Series(np.nan, index=self.monthly.index)
            s.name = chain[0] if chain else None
            self._series[chain] = s
        return self._series[chain]

    def provenance(self, chain) -> list[tuple[str, pd.Timestamp, pd.Timestamp]]:
        """Which ticker supplied which months: [(ticker, first, last), ...], newest first."""
        cols = [c for c in _dedupe(chain) if c in self.monthly.columns]
        if not cols:
            return []
        have = self.monthly[cols].notna()
        who = have.idxmax(axis=1).where(have.any(axis=1)).dropna()
        runs = (who != who.shift()).cumsum()
        out = [(g.iloc[0], g.index[0], g.index[-1]) for _, g in who.groupby(runs)]
        return sorted(out, key=lambda x: x[1], reverse=True)

    # -- point-in-time lists ---------------------------------------------
    def list_at(self, as_of) -> dict | None:
        """The pipeline's list as built at the latest date on or before ``as_of``."""
        as_of = pd.Timestamp(as_of)
        best = None
        for d, row in zip(self._dates, self.lists):
            if d <= as_of:
                best = row
        return best

    def _class_rep(self, row: dict, cls: str) -> str | None:
        for rep, c in zip(row["core"], row["core_classes"]):
            if c == cls:
                return rep
        return None

    def _row_for(self, as_of, has) -> dict | None:
        """Latest list on or before ``as_of`` where ``has(row)``; else the earliest one."""
        as_of = pd.Timestamp(as_of)
        before = [r for d, r in zip(self._dates, self.lists) if d <= as_of and has(r)]
        if before:
            return before[-1]
        after = [r for r in self.lists if has(r)]
        return after[0] if after else None

    def resolve(self, key: str, as_of) -> tuple[str, ...]:
        """The ticker chain behind an exposure key at a decision date."""
        if key == CASH:
            return CASH_CHAIN
        if key in STANDINS:
            row = self._row_for(as_of, lambda r: self._class_rep(r, key) is not None)
            chain = tuple(row["chains"][self._class_rep(row, key)]) if row else ()
            return _dedupe(chain + STANDINS[key])
        if key.startswith(REF):
            t = key[len(REF):].upper()
            if any(tok in t for tok in OPTION_TOKENS):
                return CASH_CHAIN          # option overlays: modelled as cash, no hedge credit
            return REFERENCE_CHAINS.get(t, (t,))
        row = self._row_for(as_of, lambda r: key in r["chains"])
        return tuple(row["chains"][key]) if row else (key,)

    def menu(self, as_of, levels=("core",), exclude=()) -> list[str] | None:
        """Exposure keys on the pipeline's list at ``as_of`` (cash excluded): core
        entries by asset class, extended/granular entries by ETF symbol."""
        row = self.list_at(as_of)
        if row is None:
            return None
        keys: list[str] = []
        for level in levels:
            if level == "core":
                keys += [c for c in row["core_classes"] if c != CASH]
            else:
                keys += list(row["lists"].get(level, []))
        return [k for k in _dedupe(keys) if k not in set(exclude)]


# ---------------------------------------------------------------------------
# Evidence for the splices
# ---------------------------------------------------------------------------
def splice_evidence(data: Data, key: str, as_of=None) -> list[dict]:
    """For each place a key's history switches to an older ticker: how closely the
    two moved together while both existed (monthly returns)."""
    as_of = as_of or data.end
    chain = data.resolve(key, as_of)
    segs = data.provenance(chain)
    out = []
    for (newer, start, _), (older, ostart, _) in zip(segs, segs[1:]):
        both = data.monthly[[newer, older]].dropna()
        both = both.loc[start:]
        row = {"key": key, "newer": newer, "older": older, "switch": str(start.date())[:7],
               "older_from": str(ostart.date())[:7], "overlap_months": len(both)}
        if len(both) >= 12:
            diff = both[newer] - both[older]
            row.update(corr=float(both.corr().iloc[0, 1]),
                       tracking_error=float(diff.std() * np.sqrt(12)),
                       return_gap=float(diff.mean() * 12))
        out.append(row)
    return out


def spikes(adj: pd.DataFrame, threshold: float = 0.04) -> list[dict]:
    """One-day moves beyond ``threshold`` that the next day reverses (bad prints).
    They largely cancel within a month, so monthly returns are barely affected."""
    out = []
    for t in adj.columns:
        r = adj[t].dropna().pct_change().dropna()
        nxt = r.shift(-1)
        hit = r[(r.abs() > threshold) & (np.sign(nxt) == -np.sign(r)) & (nxt.abs() > 0.6 * r.abs())]
        for d, v in hit.items():
            out.append({"ticker": t, "date": str(d.date()), "move": float(v), "next_day": float(nxt[d])})
    return out
