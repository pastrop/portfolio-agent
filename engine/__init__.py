"""
Deterministic portfolio engine, Phase A: honest measurement.

- ``data``        long-history monthly returns: the fund-universe pipeline's ETF
                  chains, extended back with long-history stand-in funds
- ``view``        what a method may see at a decision date (peeking is an error)
- ``loss``        explicit loss definitions; every window checked, none dropped
- ``methods``     baselines, the naive optimizer, the tool's saved portfolios
- ``walkforward`` re-runs a method at each past decision date, out of sample
- ``scoreboard``  scores every method against the baselines, logs every variant

No LLM anywhere. Same data snapshot + same spec = identical results.
"""
