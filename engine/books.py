"""
The old tool's saved outputs (from review/evidence/books.py): weights, the cap
each was built for, and the return and max drawdown the tool claimed.

On the scoreboard they are *reference rows*: chosen in 2026 by an LLM that
already knew how 2008-2025 went, so their backtest is hindsight, not a track
record. Option legs (``*_PUT_SPREAD`` etc.) are modelled as cash.
"""

from __future__ import annotations

from engine.methods import Reference

_BOOKS = [
    # name, made, cap, claimed return, claimed max drawdown, weights
    ("Jun 3", "2026-06-03", .05, .061, .045,
     {"VOO": .09, "VEA": .04, "VWO": .03, "VNQ": .02, "GLD": .13, "DBMF": .13, "DBC": .02,
      "SCHP": .07, "AGG": .04, "IEI": .10, "SGOV": .33}),
    ("Jun 6", "2026-06-06", .05, None, None,
     {"VTI": .20, "USMV": .08, "VEA": .08, "VWO": .05, "IJR": .04, "VNQ": .04, "GLD": .06,
      "PDBC": .03, "HYG": .05, "SCHP": .10, "VCIT": .07, "IEF": .08, "SGOV": .10,
      "SPY_PUT_SPREAD": .02}),
    ("Jun 7", "2026-06-07", .05, None, None,
     {"VTI": .18, "USMV": .10, "VEA": .08, "VWO": .04, "VGIT": .20, "TIPX": .10, "SGOV": .13,
      "GLD": .07, "DBMF": .07, "PDBC": .03}),
    ("Jun 9", "2026-06-09", .05, .05, .046,
     {"SPY": .14, "USMV": .06, "IEFA": .03, "IEMG": .01, "IAU": .08, "DBMF": .12, "IEI": .20,
      "VTIP": .18, "SGOV": .18}),
    ("Jun 13", "2026-06-13", .05, .057, .047,
     {"VTI": .20, "SCHD": .10, "VEA": .08, "VWO": .05, "VGIT": .10, "SCHP": .18, "PDBC": .05,
      "GLD": .07, "SGOV": .17}),
    ("Aug 14 final", "2026-08-14", .15, .068, .142,
     {"VTI": .18, "VTV": .09, "VEA": .15, "VWO": .09, "GLD": .11, "DBMF": .12, "PDBC": .08,
      "IEF": .07, "SCHP": .06, "SGOV": .04, "SPX_PUT_SPREAD": .007, "QQQ_PUT_SPREAD": .003}),
    ("Aug 14 refined (rejected)", "2026-08-14", .15, .054, .142,
     {"SPY": .12, "VTI": .10, "VTV": .09, "VEA": .08, "VWO": .04, "GLD": .13, "DBMF": .08,
      "KMLM": .06, "PDBC": .04, "IEF": .09, "TLT": .06, "SCHP": .06, "SGOV": .04,
      "SPY_PUT_SPREAD_COLLAR": .007, "EFA_PUT_SPREAD": .003}),
]

BOOKS: list[Reference] = [
    Reference(name=f"Saved output {name}", made=made, cap=cap, claimed_return=ret,
              claimed_max_dd=dd, holdings=tuple(sorted(w.items())))
    for name, made, cap, ret, dd, w in _BOOKS
]


def books_for(cap: float) -> list[Reference]:
    return [b for b in BOOKS if abs(b.cap - cap) < 1e-9]
