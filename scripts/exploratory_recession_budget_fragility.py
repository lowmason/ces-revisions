"""Exploratory: fragility of recession x lean budget in exploratory_other_interactions.py.

Prints the detrended budget during each recession, the fit with each recession left out, the
fit without both early-1980s recessions, and the fit from FY1984 on. Run from the repository
root. See specs/findings/exploratory-interactions.md. Not pre-registered and not tested.
"""

import runpy
import sys

sys.argv = ["x"]
import contextlib
import io

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ns = runpy.run_path("scripts/exploratory_other_interactions.py")
rows, run, NBER, LESS_10, pl = (
    ns["rows"],
    ns["run"],
    ns["NBER"],
    ns["LESS_10"],
    ns["pl"],
)
from datetime import date

# budget deviation during each recession
for peak, trough in NBER[:-1]:
    lo = date(*peak, 1)
    hi = date(*trough, 1)
    sub = rows.filter(
        pl.col("reference_month") > lo,
        pl.col("reference_month") <= hi,
        pl.col("seasonal_status") == "NSA",
        pl.col("transition") == "F_S",
    )
    print(
        f"{peak}-{trough}: months={sub.height} budget_dev mean={sub['budget_dev'].mean():+.3f}"
    )
for drop in [None] + list(range(5)):
    out = []
    for st, tr in [("NSA", "F_S"), ("NSA", "F_T"), ("SA", "F_S"), ("SA", "F_T")]:
        g = rows.filter(
            pl.col("seasonal_status") == st, pl.col("transition") == tr
        ).sort("reference_month")
        if drop is not None:
            peak, trough = NBER[drop]
            g = g.filter(
                ~(
                    (pl.col("reference_month") > date(*peak, 1))
                    & (pl.col("reference_month") <= date(*trough, 1))
                )
            )
        r, q, *_ = run(g, "B")
        b, s = r["rec_x_budget"]
        lo_, hi_ = sorted(((b - q * s) * LESS_10, (b + q * s) * LESS_10))
        out.append(f"{st} {tr} {b * LESS_10:+.4f} [{lo_:+.4f},{hi_:+.4f}]")
    print("drop", "none" if drop is None else NBER[drop][0], " | ".join(out))
print("--- drop both early-1980s recessions (keep 1990, 2001, 2008) ---")
out = []
for st, tr in [("NSA", "F_S"), ("NSA", "F_T"), ("SA", "F_S"), ("SA", "F_T")]:
    g = rows.filter(pl.col("seasonal_status") == st, pl.col("transition") == tr).sort(
        "reference_month"
    )
    for k in (0, 1):
        peak, trough = NBER[k]
        g = g.filter(
            ~(
                (pl.col("reference_month") > date(*peak, 1))
                & (pl.col("reference_month") <= date(*trough, 1))
            )
        )
    r, q, *_ = run(g, "B")
    b, s = r["rec_x_budget"]
    lo_, hi_ = sorted(((b - q * s) * LESS_10, (b + q * s) * LESS_10))
    out.append(f"{st} {tr} {b * LESS_10:+.4f} [{lo_:+.4f},{hi_:+.4f}]")
print(" | ".join(out))
print("--- FY1984 on only (after the early-1980s cuts) ---")
out = []
for st, tr in [("NSA", "F_S"), ("NSA", "F_T"), ("SA", "F_S"), ("SA", "F_T")]:
    g = rows.filter(
        pl.col("seasonal_status") == st,
        pl.col("transition") == tr,
        pl.col("fiscal_year") >= 1984,
    ).sort("reference_month")
    r, q, *_ = run(g, "B")
    b, s = r["rec_x_budget"]
    lo_, hi_ = sorted(((b - q * s) * LESS_10, (b + q * s) * LESS_10))
    out.append(f"{st} {tr} {b * LESS_10:+.4f} [{lo_:+.4f},{hi_:+.4f}]")
print(" | ".join(out))
