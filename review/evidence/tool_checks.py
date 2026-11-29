"""Reproduce two findings with the project's OWN deterministic code (no LLM, no API key).
Run from anywhere:  python review/evidence/tool_checks.py
  1. loss_floor silently drops 2008 (coverage < 90%) and reports the book as compliant.
  2. risk.py's sample collapses to 2019+ because DBMF has no long-history proxy."""
import contextlib, io, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
import loss_floor, risk  # noqa: E402  (no api.py import -> no key needed)

d = json.load(open(os.path.join(ROOT, "harness_output_aug14_2026.json")))
alloc, desc = d["final_proposal"]["allocations"], d["final_proposal"]["descriptions"]
lf = loss_floor.run_loss_floor_check(alloc, max_loss=0.15, descriptions=desc)
for p in lf["per_year"]:
    print(f"{p['year']}: {p['gross_annual_return']:+.1%} coverage {p['coverage_weight']:.0%} counted={p['ok']}")
print(f"verdict: organic_pass={lf['organic_pass']} worst counted={lf['worst_gross_annual_loss']:+.1%} ({lf['worst_year']})\n")
for label in ("as shipped", "DBMF->RYMFX proxy"):
    if label != "as shipped":
        risk.RISK_PROXY_MAP["DBMF"] = "RYMFX"
    with contextlib.redirect_stdout(io.StringIO()):
        rp = risk.run_risk_profile(alloc, horizon_years=10)
    h1, h10 = rp.horizons[0], rp.horizons[-1]
    print(f"{label}: sample {rp.sample_start}..{rp.sample_end} incl_2008={rp.includes_2008} | "
          f"1y 1-in-20 {h1.bad_5th:+.0%}, 1-in-100 {h1.severe_1st:+.0%} | 10y median {h10.median:+.0%}")
