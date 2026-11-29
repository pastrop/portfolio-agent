"""The goal, as the engine reads it. Phase C's spec agent will fill this in from
the user's words; for now the scoreboard runs a fixed set of specs."""

from __future__ import annotations

from dataclasses import dataclass

from engine.loss import CALENDAR, DEFINITIONS, ROLLING


@dataclass(frozen=True)
class Spec:
    loss_limit: float                     # 0.05 = lose at most 5% in a year
    loss_definition: str = CALENDAR       # or ROLLING: any 12 months
    breach_tolerance: float = 0.05        # share of windows allowed to breach (1 in 20)
    cost_bps: float = 5.0                 # trading cost per unit of turnover, one-way

    def __post_init__(self) -> None:
        if not 0 < self.loss_limit < 1:
            raise ValueError("loss_limit is a fraction, e.g. 0.05 for 5%")
        if self.loss_definition not in DEFINITIONS:
            raise ValueError(f"loss_definition must be one of {DEFINITIONS}")

    @property
    def label(self) -> str:
        how = "calendar year" if self.loss_definition == CALENDAR else "any 12 months"
        return f"lose at most {self.loss_limit:.0%} ({how})"

    @property
    def key(self) -> str:
        d = "cal" if self.loss_definition == CALENDAR else "r12"
        return f"{round(self.loss_limit * 100)}pct-{d}"


__all__ = ["Spec", "CALENDAR", "ROLLING"]
