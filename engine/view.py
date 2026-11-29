"""What a method may see at a decision date: data up to that date, nothing after."""

from __future__ import annotations

import pandas as pd

from engine.data import Data


class LookAheadError(RuntimeError):
    """A method asked for data after its decision date."""


class NotReady(RuntimeError):
    """A method can't decide yet: too little history, or no list at that date."""


class View:
    """Read-only window on ``Data`` as of one decision date (a month-end).

    Every accessor truncates at ``as_of``; asking for a later date raises
    ``LookAheadError``. Methods receive only this object, so peeking is a
    crash, not a silent advantage."""

    def __init__(self, data: Data, as_of) -> None:
        self._data = data
        self.as_of = pd.Timestamp(as_of)

    def _guard(self, when) -> None:
        if when is not None and pd.Timestamp(when) > self.as_of:
            raise LookAheadError(f"asked for {pd.Timestamp(when).date()} at decision date "
                                 f"{self.as_of.date()}")

    def returns(self, keys, months: int | None = None, end=None) -> pd.DataFrame:
        """Monthly returns of exposure keys up to ``as_of`` (or an earlier ``end``)."""
        self._guard(end)
        stop = pd.Timestamp(end) if end is not None else self.as_of
        cols = {k: self._data.series(self._data.resolve(k, self.as_of)).loc[:stop] for k in keys}
        df = pd.DataFrame(cols, columns=list(keys))
        return df.iloc[-months:] if months else df

    def menu(self, levels=("core",), exclude=()) -> list[str]:
        keys = self._data.menu(self.as_of, levels, exclude)
        if keys is None:
            raise NotReady(f"no fund-universe list on or before {self.as_of.date()}")
        return keys
