"""
Data access for the fund-universe pipeline (Yahoo Finance via yfinance).

Three sources, each cached on disk so a rebuild doesn't refetch:

  * catalogue  every US-listed ETF from Yahoo's ETF screener: one row per
               fund with net assets, expense ratio, average volume and first
               trade date.  ~25 requests for ~6,000 funds.
  * metadata   per-fund Morningstar category, legal type, family and
               description (``Ticker.info``), fetched only for funds that
               pass the cheap catalogue prefilter.  One request per fund.
  * prices     daily adjusted close and dollar volume, full history, in
               batches of ``chunk`` tickers.

Known data limits (documented, not fixed here):
  * The catalogue lists funds trading today, so funds that closed before
    today are missing from past as-of dates (survivorship).
  * Category, expense ratio and net assets are today's values.  Liquidity
    and history are measured point-in-time from prices instead.
  * Yahoo reports fund-level net assets: Vanguard ETFs include their
    mutual-fund share classes.
"""

from __future__ import annotations

import datetime as dt
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable, Iterable, TypeVar

import numpy as np
import pandas as pd

DEFAULT_CACHE = Path(__file__).resolve().parent / ".cache"

INFO_FIELDS = (
    "quoteType", "legalType", "category", "fundFamily", "totalAssets",
    "netExpenseRatio", "fundInceptionDate", "longName", "longBusinessSummary",
)

T = TypeVar("T")
log = logging.getLogger(__name__)


def _quiet_yfinance() -> None:
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)


def _retry(fn: Callable[[], T], *, what: str, tries: int = 5,
           base_sleep: float = 3.0) -> T:
    """Call ``fn`` with backoff; rate-limit errors back off much harder."""
    last: Exception | None = None
    for k in range(tries):
        try:
            return fn()
        except Exception as exc:          # yfinance raises a zoo of types
            last = exc
            text = f"{type(exc).__name__} {exc}"
            rate_limited = "RateLimit" in text or "429" in text or "Too Many" in text
            time.sleep(base_sleep * (3 ** k if rate_limited else 1))
    raise RuntimeError(f"{what}: gave up after {tries} tries: "
                       f"{type(last).__name__}: {last}")


# ---------------------------------------------------------------------------
# Catalogue
# ---------------------------------------------------------------------------
def _catalogue_row(q: dict) -> dict:
    ms = q.get("firstTradeDateMilliseconds")
    return {
        "symbol": q.get("symbol"),
        "name": q.get("longName") or q.get("shortName"),
        "exchange": q.get("exchange"),
        "quote_type": q.get("quoteType"),
        "currency": q.get("currency"),
        "net_assets": q.get("netAssets"),
        "expense_ratio_pct": q.get("netExpenseRatio"),
        "avg_volume_3m": q.get("averageDailyVolume3Month"),
        "price": q.get("regularMarketPrice"),
        "first_trade": (dt.datetime.fromtimestamp(ms / 1000, dt.UTC).date().isoformat()
                        if ms else None),
    }


def fetch_catalogue(cache_dir: Path = DEFAULT_CACHE, refresh: bool = False,
                    page: int = 250) -> pd.DataFrame:
    """Every US-region ETF on Yahoo's screener, largest first."""
    path = Path(cache_dir) / "catalogue.csv"
    if path.exists() and not refresh:
        return pd.read_csv(path, keep_default_na=False, na_values=[""])
    _quiet_yfinance()
    import yfinance as yf
    from yfinance import ETFQuery

    query = ETFQuery("eq", ["region", "us"])
    rows: list[dict] = []
    offset, total = 0, None
    while total is None or offset < total:
        res = _retry(lambda: yf.screen(query, size=page, offset=offset,
                                       sortField="fundnetassets", sortAsc=False),
                     what=f"screener offset {offset}")
        total = int(res.get("total") or 0)
        quotes = res.get("quotes") or []
        if not quotes:
            break
        rows.extend(_catalogue_row(q) for q in quotes)
        offset += len(quotes)
    df = pd.DataFrame(rows).dropna(subset=["symbol"]).drop_duplicates("symbol")
    df["fetched_at"] = dt.date.today().isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    log.info("catalogue: %d funds (screener total %s)", len(df), total)
    return df


# ---------------------------------------------------------------------------
# Category membership in bulk (screener, one query per category)
# ---------------------------------------------------------------------------
def fetch_categories(categories: Iterable[str], cache_dir: Path = DEFAULT_CACHE,
                     refresh: bool = False, page: int = 250,
                     pause: float = 1.5) -> pd.DataFrame:
    """symbol -> Morningstar category, by asking the screener for each
    category's members.  ~1 request per category instead of 1 per fund.

    Only categories we ask for are found; funds in other categories come
    back missing and fall through to ``fetch_metadata``.
    """
    path = Path(cache_dir) / "categories.csv"
    if path.exists() and not refresh:
        return pd.read_csv(path)
    _quiet_yfinance()
    import yfinance as yf
    from yfinance import ETFQuery

    class _AnyCategory(ETFQuery):
        # yfinance validates against a category list that predates
        # Morningstar's renames (e.g. "Managed Futures" -> "Systematic Trend").
        @property
        def valid_values(self):
            return {}

    rows: list[dict] = []
    counts: dict[str, int] = {}
    for cat in dict.fromkeys(categories):
        query = _AnyCategory("and", [_AnyCategory("eq", ["region", "us"]),
                                     _AnyCategory("eq", ["categoryname", cat])])
        offset, total = 0, None
        while total is None or offset < total:
            res = _retry(lambda: yf.screen(query, size=page, offset=offset,
                                           sortField="fundnetassets", sortAsc=False),
                         what=f"category {cat!r} offset {offset}", base_sleep=20)
            total = int(res.get("total") or 0)
            quotes = res.get("quotes") or []
            rows.extend({"symbol": q.get("symbol"), "category": cat} for q in quotes)
            offset += len(quotes)
            time.sleep(pause)
            if not quotes:
                break
        counts[cat] = total or 0
    df = pd.DataFrame(rows, columns=["symbol", "category"]).dropna()
    dupes = df[df.duplicated("symbol", keep=False)]
    if len(dupes):
        log.warning("%d funds listed under two categories; keeping the first", len(dupes))
    df = df.drop_duplicates("symbol")
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    pd.Series(counts, name="funds").to_csv(Path(cache_dir) / "category_counts.csv")
    return df


# ---------------------------------------------------------------------------
# Per-fund metadata (fallback; rate-limited by Yahoo, so go slowly)
# ---------------------------------------------------------------------------
def _info_path(cache_dir: Path, symbol: str) -> Path:
    return Path(cache_dir) / "info" / f"{symbol.replace('/', '_')}.json"


def fetch_metadata(symbols: Iterable[str], cache_dir: Path = DEFAULT_CACHE,
                   workers: int = 1, refresh: bool = False,
                   pause: float = 1.0) -> pd.DataFrame:
    """Morningstar category etc. per fund; cached one JSON file per symbol.

    Yahoo rate-limits this endpoint hard (4 parallel workers tripped it), so
    the default is one worker with a pause between calls.  Failures are
    returned as rows with ``error`` set and are NOT cached, so a rerun
    retries them.
    """
    _quiet_yfinance()
    import yfinance as yf

    (Path(cache_dir) / "info").mkdir(parents=True, exist_ok=True)

    def one(sym: str) -> dict:
        path = _info_path(cache_dir, sym)
        if path.exists() and not refresh:
            return json.loads(path.read_text())
        info = _retry(lambda: yf.Ticker(sym).info, what=f"info {sym}", tries=4,
                      base_sleep=20)
        time.sleep(pause)
        rec = {k: info.get(k) for k in INFO_FIELDS}
        if rec.get("longBusinessSummary"):
            rec["longBusinessSummary"] = rec["longBusinessSummary"][:1500]
        rec["symbol"] = sym
        rec["fetched_at"] = dt.date.today().isoformat()
        path.write_text(json.dumps(rec))
        return rec

    out: list[dict] = []
    syms = list(dict.fromkeys(symbols))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(one, s): s for s in syms}
        for fut in as_completed(futures):
            try:
                out.append(fut.result())
            except Exception as exc:
                out.append({"symbol": futures[fut], "error": str(exc)[:300]})
    df = pd.DataFrame(out)
    if df.empty:
        return pd.DataFrame(columns=["symbol", *INFO_FIELDS]).set_index("symbol")
    return df.set_index("symbol").reindex(syms)


# ---------------------------------------------------------------------------
# Prices
# ---------------------------------------------------------------------------
def _price_paths(cache_dir: Path) -> tuple[Path, Path]:
    d = Path(cache_dir) / "prices"
    return d / "adj_close.npz", d / "dollar_volume.npz"


def save_frame(path: Path, df: pd.DataFrame) -> None:
    """Wide float frame -> .npz of plain arrays (no pickle on load)."""
    np.savez(path,
             values=df.to_numpy(dtype="float32"),
             dates=df.index.to_numpy(dtype="datetime64[ns]").astype("int64"),
             symbols=np.asarray(df.columns, dtype=str))


def load_frame(path: Path) -> pd.DataFrame:
    with np.load(path, allow_pickle=False) as z:
        return pd.DataFrame(z["values"],
                            index=pd.DatetimeIndex(z["dates"].astype("datetime64[ns]")),
                            columns=[str(s) for s in z["symbols"]])


def load_prices(cache_dir: Path = DEFAULT_CACHE) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(adjusted close, dollar volume): wide frames, dates x symbols."""
    adj_path, dv_path = _price_paths(cache_dir)
    return load_frame(adj_path), load_frame(dv_path)


def fetch_prices(symbols: Iterable[str], cache_dir: Path = DEFAULT_CACHE,
                 refresh: bool = False, chunk: int = 100) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Download full daily history for ``symbols`` not already cached.

    Dollar volume = unadjusted close x volume (both split-adjusted by Yahoo,
    so the product is split-invariant).  Stored as float32 to halve the size.
    """
    _quiet_yfinance()
    import yfinance as yf

    adj_path, dv_path = _price_paths(cache_dir)
    adj_path.parent.mkdir(parents=True, exist_ok=True)
    if adj_path.exists() and dv_path.exists() and not refresh:
        adj_all, dv_all = load_prices(cache_dir)
    else:
        adj_all, dv_all = pd.DataFrame(), pd.DataFrame()

    todo = [s for s in dict.fromkeys(symbols) if s not in adj_all.columns]
    n_chunks = -(-len(todo) // chunk)
    for i in range(0, len(todo), chunk):
        batch = todo[i:i + chunk]
        raw = _retry(lambda: yf.download(batch, period="max", auto_adjust=False,
                                         actions=False, progress=False,
                                         threads=True, group_by="column",
                                         multi_level_index=True, timeout=30),
                     what=f"prices batch {i // chunk}")
        if raw is None or raw.empty:
            continue
        adj = raw["Adj Close"].astype("float32")
        dv = (raw["Close"] * raw["Volume"]).astype("float32")
        adj = adj.loc[:, adj.notna().any()]
        dv = dv.reindex(columns=adj.columns)
        adj_all = pd.concat([adj_all, adj], axis=1).sort_index()
        dv_all = pd.concat([dv_all, dv], axis=1).sort_index()
        k = i // chunk + 1
        if k % 10 == 0 or k == n_chunks:       # checkpoint; files are ~100 MB
            save_frame(adj_path, adj_all)
            save_frame(dv_path, dv_all)
        log.info("prices: %d/%d symbols", min(i + chunk, len(todo)), len(todo))
    return adj_all.sort_index(), dv_all.sort_index()
